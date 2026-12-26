import hashlib
import json
import unittest
from pathlib import Path
from uuid import UUID
from zipfile import ZipFile

from build_pack import build_pack


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "squiggle-builds"
DOWNLOAD = ROOT / "downloads" / "SquiggleBuilds.mcpack"
ORIGINAL = {"bridge"}
BUILDS = ORIGINAL | {"atlantis", "maze", "bunker", "pyramid", "skyscraper", "castle", "parkour", "dungeon", "treehouse", "arena", "village", "house"}


class PackTests(unittest.TestCase):
    def test_release_identity(self):
        manifest = json.loads((SOURCE / "manifest.json").read_bytes())
        header = manifest["header"]
        module, script = manifest["modules"]
        self.assertEqual(script["entry"], "scripts/main.js")
        self.assertEqual(script["type"], "script")
        self.assertEqual(script["language"], "javascript")
        self.assertEqual(manifest["dependencies"], [{"module_name": "@minecraft/server", "version": "2.6.0"}])
        self.assertEqual(len({part["uuid"] for part in (header, module, script)}), 3)
        self.assertEqual(manifest["format_version"], 2)
        self.assertEqual(module["type"], "data")
        self.assertEqual(header["uuid"], "4908f0b3-a83b-4525-bf85-9d944ea3fcbf")
        self.assertEqual(module["uuid"], "98f35608-cf99-4460-a8e8-199387747f27")
        for part in (header, module, script):
            self.assertEqual(UUID(part["uuid"]).version, 4)
            self.assertEqual(part["version"], [1, 0, 3])
        self.assertNotEqual(header["uuid"], module["uuid"])
        self.assertEqual(header["name"], "Squiggle Builds")
        self.assertEqual(header["description"], "Instant structures for Minecraft Bedrock.")
        self.assertEqual(header["min_engine_version"], [1, 26, 10])
        self.assertEqual(manifest["metadata"]["authors"], ["SquiggleDoctopus"])

    def test_cottage_command_version(self):
        with ZipFile(DOWNLOAD) as archive:
            header = json.loads(archive.read("manifest.json"))["header"]
            for name in ("house", "village"):
                commands = archive.read(f"functions/{name}.mcfunction")
                self.assertIn(b'["weirdo_direction"=', commands)
                self.assertIn(b'["minecraft:cardinal_direction"=', commands)
                self.assertGreaterEqual(header["min_engine_version"], [1, 20, 10])

    def test_original_build_commands(self):
        # Preserve the unchanged original bridge without shipping the development pack.
        commands = b"".join((SOURCE / "functions" / f"{name}.mcfunction").read_bytes()
                            for name in sorted(ORIGINAL))
        self.assertEqual(hashlib.sha256(commands).hexdigest(),
                         "2c232c60359b64f5512af7dbf7274df0ed7469227f2d557e9b507791dca56682")

    def test_help(self):
        with ZipFile(DOWNLOAD) as archive:
            lines = archive.read("functions/help.mcfunction").decode().splitlines()
        self.assertTrue(lines[0].startswith("say Squiggle Builds 1.0.3:"))
        self.assertIn("clear area", lines[0])
        self.assertIn("test world", lines[0])
        self.assertIn("overwrite", lines[0])
        self.assertTrue(lines[-1].startswith("say Squiggle Builds 1.0.3: Face the build site"))
        self.assertIn("house 15 wide x 17 deep, village 41 x 38", lines[-2])
        self.assertIn("Crownwater Castle: 39 x 39, clear 24 high", lines[-3])
        self.assertIn("Lost Canopy: flat dry land, 57 x 57, clear 49 high", lines[-5])
        self.assertIn("Squiggle Tower: flat 21 x 21, clear 56 high and 3 below", lines[-4])
        self.assertIn("Lost Pyramid: allow 61 wide x 61 deep, clear 38 high", lines[-6])
        self.assertIn("Last Bunker", lines[-7])
        self.assertIn("Living Labyrinth: flat, dry 81 x 81", lines[-8])
        self.assertIn("Grand Colosseum: 85 wide x 69 deep", lines[-11])
        self.assertCountEqual(lines[1:-11], [f"say /function {name}" for name in BUILDS])

    def test_parkour_feedback(self):
        with ZipFile(DOWNLOAD) as archive:
            self.assertIn(b"47 across", archive.read("functions/help.mcfunction"))
            course = archive.read("functions/parkour.mcfunction")
            self.assertIn(b"Emerald to gold, 29 jumps", course)
            self.assertNotIn(b"minecraft:lava", course)

    def test_pyramid_entry_and_tagged_return(self):
        with ZipFile(DOWNLOAD) as archive:
            lines = archive.read("functions/pyramid.mcfunction").decode().splitlines()
        tags = ["sq_pyramid_" + h for h in ("south", "west", "north", "east")]
        tags.append("sq_shrine")
        exclusions = ",".join("tag=!" + tag for tag in tags)
        self.assertEqual(lines[0], f"execute as @s[type=player,{exclusions}] run scriptevent squiggle:pyramid start")
        # First pass has no heading. A tagged return cannot request another load.
        for line in lines[1:]:
            self.assertTrue(any(line.startswith(f"execute if entity @s[type=player,tag={tag}] ")
                                for tag in tags), line)
            self.assertNotIn("scriptevent", line)
            self.assertNotIn("run function", line)

    def test_download_matches_source(self):
        self.assertEqual(DOWNLOAD.read_bytes(), build_pack(), "Run python build_pack.py")
        files = [f"functions/{name}.mcfunction" for name in BUILDS | {"help"}]
        files.extend(f"structures/squiggle/beds_{d}.mcstructure" for d in ("north", "east", "south", "west"))
        with ZipFile(DOWNLOAD) as archive:
            files.extend(["scripts/main.js", "scripts/dungeon.js", "scripts/construction.js", "scripts/bunker.js", "scripts/maze.js", "scripts/labyrinth.js"])
            self.assertCountEqual(archive.namelist(), ["manifest.json", *files])
            for script in (SOURCE / "scripts").glob("*.js"):
                self.assertEqual(archive.read("scripts/" + script.name), script.read_bytes())
            for name in BUILDS - {"dungeon", "pyramid", "bunker", "atlantis", "maze", "treehouse", "arena"}:
                self.assertIn(f"say Squiggle Builds: {name} complete!".encode(),
                              archive.read(f"functions/{name}.mcfunction"))
            for path in archive.namelist():
                content = archive.read(path)
                self.assertNotIn(b"internal/", content)
                if path.endswith(".mcfunction"):
                    self.assertLessEqual(len(content.splitlines()), 10000, path)
            expected = json.loads((SOURCE / "manifest.json").read_bytes())
            version = ".".join(map(str, expected["header"]["version"]))
            expected["header"]["name"] = f"Squiggle Builds {version}"
            self.assertEqual(json.loads(archive.read("manifest.json")), expected)
            template = (SOURCE / "functions/help.mcfunction").read_text()
            self.assertEqual(archive.read("functions/help.mcfunction").decode(),
                             template.format(pack_name=expected["header"]["name"]))
