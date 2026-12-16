"""Package the Instant Builds behaviour pack using only the standard library."""

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "instant-builds"
DOWNLOAD = ROOT / "downloads" / "InstantBuilds.mcpack"


def build_pack():
    functions = sorted((SOURCE / "functions").rglob("*.mcfunction"))
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        for path in [SOURCE / "manifest.json", *functions]:
            # ZipInfo defaults to a fixed timestamp and uncompressed storage.
            # Ignore local file permissions and platform differences as well.
            entry = ZipInfo(path.relative_to(SOURCE).as_posix())
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, path.read_bytes())
    return output.getvalue()


if __name__ == "__main__":
    DOWNLOAD.parent.mkdir(exist_ok=True)
    DOWNLOAD.write_bytes(build_pack())
    print(DOWNLOAD)
