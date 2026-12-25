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


def install(root):
    pack = root / "behavior_packs/squiggle"
    with ZipFile("downloads/SquiggleBuilds.mcpack") as archive:
        archive.extractall(pack)
    manifest = pack / "manifest.json"
    data = json.loads(manifest.read_text())
    header = data["header"]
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
    (root / WORLD / "world_behavior_packs.json").write_text(json.dumps([
        {"pack_id": header["uuid"], "version": header["version"]}
    ]))


def boot(root, stage, marker):
    console = LOGS / f"{stage}.log"
    with console.open("wb") as out:
        server = subprocess.Popen(["./bedrock_server"], cwd=root, stdin=subprocess.PIPE,
                                  stdout=out, stderr=subprocess.STDOUT,
                                  env={"HOME": str(root), "LD_LIBRARY_PATH": str(root), "PATH": os.defpath})
        try:
            deadline = time.monotonic() + 90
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


def main():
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
            install(root)
            boot(root, "probe", "SQ_BDS_FINISHED")
            log = (LOGS / "probe.log").read_text(errors="replace")
            if "SQ_BDS_MODULE_LOADED" not in log or "SQ_BDS_PLACED" not in log or "SQ_BDS_FAILED" in log:
                raise RuntimeError("Incomplete BDS probe. Inspect the console and content logs.")
        finally:
            if (root / "logs").is_dir():
                shutil.copytree(root / "logs", LOGS / "content", dirs_exist_ok=True)


if __name__ == "__main__":
    main()
