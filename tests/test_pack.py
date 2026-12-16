import hashlib
import json
import unittest
from pathlib import Path
from uuid import UUID
from zipfile import ZipFile

from build_pack import build_pack


ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "PaulCraft.mcpack"
SOURCE = ROOT / "instant-builds"
DOWNLOAD = ROOT / "downloads" / "InstantBuilds.mcpack"
ORIGINAL = {"castle", "maze", "pyramid", "bunker", "bridge", "skyscraper"}
BUILDS = ORIGINAL | {"parkour", "dungeon", "treehouse", "arena", "underwater", "village", "house"}


class PackTests(unittest.TestCase):
    def test_manifest_updates_original_pack(self):
        with ZipFile(LEGACY) as original:
            expected = json.loads(original.read("manifest.json"))
        manifest = json.loads((SOURCE / "manifest.json").read_bytes())
        header = manifest["header"]
        module, = manifest["modules"]
        self.assertEqual(manifest["format_version"], 2)
        self.assertEqual(module["type"], "data")
        self.assertNotEqual(UUID(header["uuid"]), UUID(module["uuid"]))
        self.assertGreater(header["version"], expected["header"]["version"])
        expected["header"]["name"] = "Instant Builds"
        expected["header"]["version"] = expected["modules"][0]["version"] = [1, 3, 1]
        expected["header"]["description"] = "13 instant builds including a standalone house"
        self.assertEqual(manifest, expected)

    def test_original_build_commands(self):
        self.assertEqual(
            hashlib.sha256(LEGACY.read_bytes()).hexdigest(),
            "a1efa20cb804bf5359db4b03f76be32897624c9e4a4215f3d80142034eb839ea",
        )
        with ZipFile(LEGACY) as original:
            for name in ORIGINAL:
                with self.subTest(build=name):
                    path = f"functions/{name}.mcfunction"
                    expected = original.read(path).replace(
                        f"say PaulCraft: {name} complete!".encode(),
                        f"say Instant Builds: {name} complete!".encode(),
                    )
                    self.assertEqual((SOURCE / path).read_bytes(), expected)

    def test_help(self):
        lines = (SOURCE / "functions/help.mcfunction").read_text().splitlines()
        self.assertIn("clear area", lines[0])
        self.assertIn("test world", lines[0])
        self.assertIn("overwrite", lines[0])
        self.assertIn("water surface", lines[-1])
        self.assertIn("8 blocks deep", lines[-1])
        self.assertCountEqual(lines[1:-1], [f"say /function {name}" for name in BUILDS])

    def test_download_matches_source(self):
        self.assertEqual(DOWNLOAD.read_bytes(), build_pack(), "Run python build_pack.py")
        files = [f"functions/{name}.mcfunction" for name in BUILDS | {"help"}]
        with ZipFile(DOWNLOAD) as archive:
            self.assertCountEqual(archive.namelist(), ["manifest.json", *files])
            for path in archive.namelist():
                content = archive.read(path)
                self.assertNotIn(b"internal/house", content)
                if path not in {"functions/house.mcfunction", "functions/village.mcfunction"}:
                    self.assertEqual(content, (SOURCE / path).read_bytes())
