import json
import unittest
from pathlib import Path
from uuid import UUID
from zipfile import ZipFile

from build_pack import build_pack


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "squiggle-builds"
DOWNLOAD = ROOT / "downloads" / "SquiggleBuilds.mcpack"
BUILDS = {"bridge", "atlantis", "maze", "bunker", "pyramid", "skyscraper", "castle", "parkour", "dungeon", "treehouse", "rollercoaster", "ufo", "volcano", "arena", "village", "house"}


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
        self.assertEqual(script["uuid"], "c89786ae-3f37-47a2-9582-f9da3d2c4cd2")
        self.assertEqual(len(header["version"]), 3)
        self.assertTrue(all(type(n) is int and n >= 0 for n in header["version"]))
        for part in (header, module, script):
            self.assertEqual(UUID(part["uuid"]).version, 4)
            self.assertEqual(part["version"], header["version"])
        self.assertEqual(header["name"], "Squiggle Builds")
        self.assertEqual(header["description"], "Instant structures for Minecraft Bedrock.")
        self.assertEqual(header["min_engine_version"], [1, 26, 10])
        self.assertEqual(manifest["metadata"]["authors"], ["SquiggleDoctopus"])

    def test_help(self):
        with ZipFile(DOWNLOAD) as archive:
            lines = archive.read("functions/help.mcfunction").decode().splitlines()
            name = json.loads(archive.read("manifest.json"))["header"]["name"]
        messages = []
        for line in lines:
            self.assertTrue(line.startswith("tellraw @s "))
            message = json.loads(line.removeprefix("tellraw @s "))["rawtext"][0]["text"]
            self.assertNotIn("\n", message)
            self.assertLessEqual(len(message), 68)
            messages.append(message)
        self.assertEqual(messages[0], name)
        self.assertIn("overwrite", messages[1])
        self.assertIn("Back up", messages[1])
        commands = []
        for entry in messages[2:]:
            command, _, description = entry.partition(" - ")
            self.assertTrue(description.strip())
            self.assertNotRegex(description, r"\d")
            commands.append(command)
        self.assertCountEqual(commands, [f"/function {build}" for build in BUILDS])
        descriptions = dict(zip(commands, messages[2:]))
        self.assertIn("surface of deep, open water", descriptions["/function atlantis"])
        self.assertIn("bank and face across", descriptions["/function bridge"])

    def test_parkour_feedback(self):
        with ZipFile(DOWNLOAD) as archive:
            course = archive.read("functions/parkour.mcfunction")
            self.assertIn(b"scriptevent squiggle:parkour start", course)
            self.assertIn(b"minecraft:lever", course)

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
        files.extend(f"structures/squiggle/door_{side}.mcstructure" for side in ("left","right"))
        files.extend(f"structures/squiggle/pot_{p}.mcstructure" for p in ("poppy", "cornflower"))
        files.extend(f"structures/squiggle/beds_{d}.mcstructure" for d in ("north", "east", "south", "west"))
        with ZipFile(DOWNLOAD) as archive:
            files.extend(["scripts/main.js", "scripts/dungeon.js", "scripts/construction.js", "scripts/bunker.js", "scripts/maze.js", "scripts/labyrinth.js", "scripts/rollercoaster.js", "scripts/ufo.js", "scripts/volcano.js", "scripts/volcanoPaths.js"])
            self.assertCountEqual(archive.namelist(), ["manifest.json", *files])
            for script in (SOURCE / "scripts").glob("*.js"):
                self.assertEqual(archive.read("scripts/" + script.name), script.read_bytes())
            for name in BUILDS - {"dungeon", "pyramid", "bunker", "atlantis", "maze", "treehouse", "rollercoaster", "ufo", "volcano", "arena", "village", "castle", "parkour"}:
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
                             template.replace("{pack_name}", expected["header"]["name"]))
