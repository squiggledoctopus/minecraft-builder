import hashlib
import json
import unittest
from pathlib import Path
from uuid import UUID
from zipfile import ZipFile

from build_pack import build_pack


ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "PaulCraft.mcpack"
SOURCE = ROOT / "squiggle-builds"
DOWNLOAD = ROOT / "downloads" / "SquiggleBuilds.mcpack"
ORIGINAL = {"castle", "maze", "pyramid", "bunker", "bridge", "skyscraper"}
BUILDS = ORIGINAL | {"parkour", "dungeon", "treehouse", "arena", "village", "house"}


class PackTests(unittest.TestCase):
    def test_release_identity(self):
        with ZipFile(LEGACY) as original:
            expected = json.loads(original.read("manifest.json"))
        manifest = json.loads((SOURCE / "manifest.json").read_bytes())
        header = manifest["header"]
        module, = manifest["modules"]
        self.assertEqual(manifest["format_version"], 2)
        self.assertEqual(module["type"], "data")
        legacy_ids = {expected["header"]["uuid"], expected["modules"][0]["uuid"]}
        for part in (header, module):
            self.assertEqual(UUID(part["uuid"]).version, 4)
            self.assertNotIn(part["uuid"], legacy_ids)
            self.assertEqual(part["version"], [1, 0, 0])
        self.assertNotEqual(header["uuid"], module["uuid"])
        self.assertEqual(header["name"], "Squiggle Builds")
        self.assertEqual(header["description"], "Instant structures for Minecraft Bedrock.")
        self.assertEqual(header["min_engine_version"], expected["header"]["min_engine_version"])
        self.assertEqual(manifest["metadata"]["authors"], ["SquiggleDoctopus"])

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
                        f"say Squiggle Builds: {name} complete!".encode(),
                    )
                    self.assertEqual((SOURCE / path).read_bytes(), expected)

    def test_help(self):
        lines = (SOURCE / "functions/help.mcfunction").read_text().splitlines()
        self.assertTrue(lines[0].startswith("say Squiggle Builds 1.0.0:"))
        self.assertIn("clear area", lines[0])
        self.assertIn("test world", lines[0])
        self.assertIn("overwrite", lines[0])
        self.assertCountEqual(lines[1:], [f"say /function {name}" for name in BUILDS])

    def test_download_matches_source(self):
        self.assertEqual(DOWNLOAD.read_bytes(), build_pack(), "Run python build_pack.py")
        files = [f"functions/{name}.mcfunction" for name in BUILDS | {"help"}]
        with ZipFile(DOWNLOAD) as archive:
            self.assertCountEqual(archive.namelist(), ["manifest.json", *files])
            for name in BUILDS:
                self.assertIn(f"say Squiggle Builds: {name} complete!".encode(),
                              archive.read(f"functions/{name}.mcfunction"))
            for path in archive.namelist():
                content = archive.read(path)
                self.assertNotIn(b"internal/house", content)
                if path not in {"functions/house.mcfunction", "functions/village.mcfunction"}:
                    self.assertEqual(content, (SOURCE / path).read_bytes())
