"""One disposable Linux Bedrock server. Run from the repository root."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from zipfile import ZipFile

LOGS = Path("bds-logs")
WORLD = Path("worlds/SquiggleProbe")
LINKS = "https://net-secondary.web.minecraft-services.net/api/v1.0/download/links"
LINUX = "https://www.minecraft.net/bedrockdedicatedserver/bin-linux/"


def fetch(url, target):
    print("Downloading", url, flush=True)
    with (LOGS / "downloads.log").open("a") as log:
        print(url, file=log)
    subprocess.run(["curl", "--http1.1", "--user-agent", "SquiggleBuilds-BDS-Probe/1.0",
                    "--compressed", "--proto", "=https", "-fsSL", "--max-time", "45",
                    "-o", target, url], check=True)


def download(root):
    version = os.getenv("BDS_VERSION", "")
    if not version:
        metadata = root / "links.json"
        fetch(LINKS, metadata)
        links = json.loads(metadata.read_text())["result"]["links"]
        url = next(link["downloadUrl"] for link in links if link["downloadType"] == "serverBedrockLinux")
        version = url.removeprefix(LINUX + "bedrock-server-").removesuffix(".zip")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){3}", version):
        raise ValueError(f"Unexpected BDS version or download link: {version}")
    archive = root / "server.zip"
    fetch(f"{LINUX}bedrock-server-{version}.zip", archive)
    with ZipFile(archive) as server:
        server.extractall(root)
    (root / "bedrock_server").chmod(0o700)


def enable_beta(level):
    # Fresh BDS level.dat only. Bedrock stores uncompressed little-endian
    # NBT after an 8-byte version/length header. Match the complete default
    # experiments compound so a format change fails without editing it.
    raw = level.read_bytes()
    start = b"\x0a\x0b\x00experiments"
    flags = (b"\x01\x15\x00experiments_ever_used", b"\x01\x1e\x00saved_with_toggled_experiments")
    old = start + b"".join(flag + b"\x00" for flag in flags) + b"\x00"
    new = start + b"".join(flag + b"\x01" for flag in flags) + b"\x01\x08\x00gametest\x01\x00"
    if raw.count(old) != 1 or int.from_bytes(raw[4:8], "little") != len(raw)-8:
        raise ValueError("Unexpected level.dat format or experiment defaults")
    body = raw[8:].replace(old, new)
    level.write_bytes(raw[:4] + len(body).to_bytes(4, "little") + body)


def companion(root, mode):
    folder = root / "behavior_packs/player_probe"
    (folder / "scripts").mkdir(parents=True)
    shutil.copyfile(Path(__file__).with_name("player.js"), folder / "scripts/player.js")
    structure = os.getenv("BDS_STRUCTURE") or "atlantis"
    functions = root / "behavior_packs/squiggle/functions"
    builds = {f.stem for f in functions.glob("*.mcfunction")} - {"help"}
    if mode == "diagnostics" and structure not in builds:
        raise ValueError("Unknown structure")
    paths = (functions.parent / "scripts/volcanoPaths.js").read_text() if mode == "volcano" else "export const channels = [];"
    trials = []
    if structure == "parkour":
        import sys
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
        import parkour
        trials = [list(parkour.route(i)) for i in range(4)]
    paths += f"\nexport const trials = {json.dumps(trials)};"
    (folder / "scripts/mode.js").write_text(
        f"export const mode = {json.dumps(mode)}, structure = {json.dumps(structure)};\n" + paths)
    uuid = "eac6fa17-953e-44e1-a6cf-d1850b869af1"
    version = [1, 0, 0]
    (folder / "manifest.json").write_text(json.dumps({
        "format_version": 2,
        "header": {"name": "Player probe", "description": "Disposable BDS probe",
                   "uuid": uuid, "version": version, "min_engine_version": [1, 26, 10]},
        "modules": [{"type": "script", "language": "javascript", "entry": "scripts/player.js",
                     "uuid": "76c9ea0f-8f72-46fb-85be-e3cf62732c43", "version": version}],
        "dependencies": [{"module_name": "@minecraft/server", "version": "2.6.0"},
                         {"module_name": "@minecraft/server-gametest", "version": "1.0.0-beta"}]
    }))
    return {"pack_id": uuid, "version": version}


def install(root, mode):
    pack = root / "behavior_packs/squiggle"
    with ZipFile("downloads/SquiggleBuilds.mcpack") as archive:
        archive.extractall(pack)
    manifest = pack / "manifest.json"
    data = json.loads(manifest.read_text())
    header = data["header"]
    packs = [{"pack_id": header["uuid"], "version": header["version"]}]
    if mode != "replay":
        enable_beta(root / WORLD / "level.dat")
        packs.append(companion(root, mode))
    else:
        script = next(m for m in data["modules"] if m["type"] == "script")
        assert script["entry"] == "scripts/main.js"
        script["entry"] = "scripts/probe.js"
        shutil.copyfile(Path(__file__).with_name("probe.js"), pack / script["entry"])
        manifest.write_text(json.dumps(data))

        # Replay only the generated south-facing commands, without a player selector.
        guard = "execute if entity @s[type=player,rym=-45,ry=45] run "
        house = pack / "functions/house.mcfunction"
        commands = [s[len(guard):] for s in house.read_text().splitlines() if s.startswith(guard)]
        if not commands:
            raise ValueError("No south-facing house commands found")
        house.with_name("sq_bds_house.mcfunction").write_text("\n".join(commands) + "\n")
    (root / WORLD / "world_behavior_packs.json").write_text(json.dumps(packs))


def boot(root, stage, marker):
    console = LOGS / f"{stage}.log"
    with console.open("wb") as out:
        server = subprocess.Popen(["./bedrock_server"], cwd=root, stdin=subprocess.PIPE,
                                  stdout=out, stderr=subprocess.STDOUT,
                                  env={"HOME": str(root), "LD_LIBRARY_PATH": str(root), "PATH": os.defpath})
        try:
            deadline = time.monotonic() + (400 if os.getenv("BDS_STRUCTURE") in ("village","castle","parkour") or os.getenv("BDS_MODE") in ("volcano", "ufo","rollercoaster") else 90)
            while marker not in console.read_text(errors="replace"):
                if server.poll() is not None:
                    raise RuntimeError(f"BDS exited early ({server.returncode})")
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Missing console marker {marker}")
                time.sleep(1)
        finally:
            try:
                if server.poll() is None:
                    server.communicate(b"stop\n", timeout=30)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
                raise
            finally:
                print(console.read_text(errors="replace")[-4000:], flush=True)
    if server.returncode:
        raise RuntimeError(f"BDS shutdown returned {server.returncode}")


def report_errors(console, content):
    # BDS can mirror Content Log records to the console. Count each source
    # separately and preserve original lines for inspection.
    lines = []
    for path in [console, *sorted(content.rglob("*"))]:
        if not path.is_file() or path.suffix.lower() not in {".log", ".txt"}:
            continue
        errors = [line for line in path.read_text(errors="replace").splitlines()
                  if re.search(r"\bERROR\]", line, re.I)]
        lines.append(f"{path.name}: {len(errors)} error lines")
        lines.extend(errors)
        print(f"SQ_BDS_ERRORS {path.name} {len(errors)}")
    (console.parent / "errors.txt").write_text("\n".join(lines) + "\n")


def main():
    mode = os.getenv("BDS_MODE") or "replay"
    if mode not in ("replay", "player", "ladders", "diagnostics", "dungeon", "volcano", "ufo","rollercoaster"):
        raise ValueError("Unknown BDS probe mode")
    LOGS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        download(root)
        (root / "server.properties").write_text(
            "level-name=SquiggleProbe\nallow-cheats=true\nallow-list=true\n"
            "enable-lan-visibility=false\nempty-server-pause-seconds=0\n"
            "content-log-file-enabled=true\ncontent-log-console-output-enabled=true\n"
            "content-log-level=verbose\n"
        )
        try:
            boot(root, "world", "Server started")
            if not (root / WORLD / "level.dat").is_file():
                raise RuntimeError("Missing world after first shutdown")
            install(root, mode)
            boot(root, "probe", "SQ_BDS_FINISHED")
            log = (LOGS / "probe.log").read_text(errors="replace")
            loaded = "SQ_BDS_PLAYER_MODULE" if mode != "replay" else "SQ_BDS_MODULE_LOADED"
            result = {"rollercoaster":"SQ_BDS_PLACED rollercoaster", "ufo": "SQ_BDS_PLACED ufo", "volcano": "SQ_BDS_PLACED volcano", "dungeon": "SQ_BDS_PLACED dungeon", "ladders": "SQ_BDS_PLACED atlantis", "diagnostics": "SQ_BDS_OBSERVED"}.get(
                mode, "SQ_BDS_PLACED")
            if loaded not in log or result not in log or "SQ_BDS_FAILED" in log:
                raise RuntimeError("Incomplete BDS probe. Inspect the console and content logs.")
        finally:
            content = root / "logs"
            report_errors(LOGS / "probe.log", content)
            if content.is_dir():
                shutil.copytree(content, LOGS / "content", dirs_exist_ok=True)


if __name__ == "__main__":
    main()
