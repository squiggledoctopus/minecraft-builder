"""Package the Squiggle Builds behaviour pack using only the standard library."""

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "squiggle-builds"
DOWNLOAD = ROOT / "downloads" / "SquiggleBuilds.mcpack"


def pack_content(path):
    # Inline the cottage commands so Bedrock cannot suggest a private function.
    if path.name not in {"house.mcfunction", "village.mcfunction"}:
        return path.read_bytes()
    cottage = SOURCE / "functions/internal/house.mcfunction"
    commands = [line for line in cottage.read_bytes().splitlines()
                if line and not line.startswith(b"#")]
    lines = []
    for line in path.read_bytes().splitlines():
        prefix, call, _ = line.partition(b"run function internal/house")
        if call:
            lines.extend(prefix + b"run " + command for command in commands)
        else:
            lines.append(line)
    return b"\n".join(lines) + b"\n"


def build_pack():
    functions = sorted((SOURCE / "functions").glob("*.mcfunction"))
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        for path in [SOURCE / "manifest.json", *functions]:
            # ZipInfo defaults to a fixed timestamp and uncompressed storage.
            # Ignore local file permissions and platform differences as well.
            entry = ZipInfo(path.relative_to(SOURCE).as_posix())
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, pack_content(path))
    return output.getvalue()


if __name__ == "__main__":
    DOWNLOAD.parent.mkdir(exist_ok=True)
    DOWNLOAD.write_bytes(build_pack())
    print(DOWNLOAD)
