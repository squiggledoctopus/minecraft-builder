"""Replay the shipped bunker variants. Redstone updates still need Bedrock."""
import re
import unittest
from zipfile import ZipFile

import bunker
from test_structures import FUNCTIONS, blocks, reachable


def plan(layout):
    if layout == "plant":
        return bunker.planting()
    if layout.startswith("entry"):
        return bunker.approach(int(layout[-1]))
    return bunker.generate()


def model(layout):
    return blocks("bunker", source="\n".join(plan(layout)))


class LastBunker(unittest.TestCase):
    def test_packaged_rotations(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            header, *lines = pack.read("functions/bunker.mcfunction").decode().splitlines()
        self.assertTrue(header.endswith("run scriptevent squiggle:bunker start"))
        self.assertLess(len(lines)+1, 10000)
        count = 0
        layouts = ["base", "plant"] + [f"entry{i}" for i in range(8)]
        for layout in layouts:
            base = model(layout)
            for heading, dx, dz, pillow, stair in [
                ("south", 0, 1, "north", 3), ("west", -1, 0, "east", 0),
                ("north", 0, -1, "south", 2), ("east", 1, 0, "west", 1)
            ]:
                tag = f"sq_bunker_{layout}_{heading}"
                self.assertIn("tag=!" + tag, header)
                guard = f"execute if entity @s[type=player,tag={tag}]"
                variant = [line for line in lines if line.startswith(guard)]
                count += len(variant)
                check = variant.pop()
                self.assertTrue(check.endswith("run tag @s remove " + tag))
                source = "\n".join(line.removeprefix(guard + " run ") for line in variant)
                world = blocks("bunker", source=source)
                self.assertEqual(len(world), len(base))
                for (x, y, z), block in base.items():
                    self.assertEqual(world[dz*x+dx*z, y, dz*z-dx*x], block)
                checks = re.findall(r"if block ~(-?\d+) ~(-?\d+) ~(-?\d+) minecraft:(\w+)", check)
                self.assertGreaterEqual(len(checks), 6 if layout == "base" else 1)
                for x, y, z, block in checks:
                    self.assertEqual(world[int(x), int(y), int(z)], block)
                if layout != "base":
                    if layout != "plant":
                        self.assertEqual(source.count(f'stone_brick_stairs ["weirdo_direction"={stair}'), int(layout[-1]))
                    continue
                self.assertEqual(source.count("structure load squiggle:beds_" + pillow), 2)
                self.assertIn(f'spruce_stairs ["weirdo_direction"={stair}', source)
                axis = "east_west" if dx else "north_south"
                self.assertEqual(source.count(f'"lever_direction"="up_{axis}"'), 2)
                facing = {"south":"east", "west":"south", "north":"west", "east":"north"}[heading]
                self.assertIn(f'"lever_direction"="{facing}"', source)
        self.assertEqual(count, len(lines))

    def test_turf_wraps_shell_and_rear_is_sealed(self):
        world = model("base")
        for y in range(7):
            for x in range(-12, 13):
                self.assertEqual(world[x,y,33], "stone_bricks")
                self.assertEqual(world[x,y,34], "grass_block")
            for z in range(11, 34):
                for x in (-13,13):
                    self.assertEqual(world[x,y,z], "grass_block")
        for x in range(-12, 13):
            for z in range(11, 34):
                self.assertEqual(world[x,6,z], "stone_bricks")
                self.assertIn(world[x,7,z], {"grass_block","moss_block"})
                self.assertNotIn(world[x,0,z], {"air","water"})

    def test_single_entrance_and_all_stair_heights(self):
        rooms = {(-3,0,14), (0,0,16), (7,0,16), (-7,0,16), (-8,0,28), (6,0,26)}
        for rise in range(8):
            world = model("base") | model(f"entry{rise}") | model("plant")
            for x,y,z in world:
                self.assertTrue(abs(x) <= 18 and 1 <= z <= 40 and 0 <= y <= 10)
            entry = (0,rise,1)
            self.assertTrue(rooms <= reachable(world, entry), rise)
            world[0,2,13] = "iron_block"
            outside = reachable(world, entry)
            self.assertIn((-3,0,12), outside)
            self.assertFalse(rooms & outside)
            self.assertTrue(rooms <= reachable(world, (-3,0,14)))

    def test_equipment_lighting_and_irrigation(self):
        world = model("base")
        self.assertNotIn("wheat", world.values())
        self.assertNotIn("carrots", world.values())
        world.update(model("plant"))
        self.assertEqual(list(world.values()).count("bed"), 8)
        self.assertTrue({"crafting_table", "cartography_table", "chest", "barrel",
                         "furnace", "smoker", "anvil"} <= set(world.values()))
        self.assertEqual(world[0,4,13], "sticky_piston")
        self.assertEqual(world[-1,2,13], "lever")
        self.assertEqual(world[-2,2,13], "gold_block")
        self.assertEqual(world[-2,1,13], "redstone_lamp")
        self.assertEqual(world[-1,4,13], "unpowered_repeater")
        self.assertEqual(world[-2,3,13], "redstone_torch")
        for z in (12,14):
            for x in (-2,-1):
                self.assertEqual(world[x,2,z], "air")
                self.assertEqual(world[x,3,z], bunker.TRIM)
        for x in range(-7, 3):
            self.assertEqual(world[x,2,29], "redstone_wire")
        self.assertEqual(list(world.values()).count("water"), 6)
        for z in range(24,30):
            self.assertEqual(world[9,1,z], "water")
            self.assertEqual(world[9,2,z], "glass")
            self.assertEqual(world[9,0,z], "smooth_stone")
            for x in (7,8,10):
                self.assertEqual(world[x,1,z], "farmland")
                self.assertEqual(world[x,2,z], "carrots" if x == 10 else "wheat")
            self.assertEqual(world[9,4,z], "sea_lantern")
        for z in (23,30):
            self.assertEqual(world[9,1,z], "spruce_planks")
