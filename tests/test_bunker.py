"""Replay the shipped bunker variants. Redstone updates still need Bedrock."""
import re
import unittest
from zipfile import ZipFile

import bunker
from test_structures import FUNCTIONS, blocks, reachable


def plan(layout):
    if layout == "plant":
        return bunker.planting()
    if layout.startswith(("front", "rear")):
        return bunker.approach(layout.startswith("front"), int(layout[-1]))
    return bunker.generate(layout)


def model(layout):
    return blocks("bunker", source="\n".join(plan(layout)))


class LastBunker(unittest.TestCase):
    def test_packaged_rotations(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            header, *lines = pack.read("functions/bunker.mcfunction").decode().splitlines()
        self.assertTrue(header.endswith("run scriptevent squiggle:bunker start"))
        self.assertLess(len(lines)+1, 10000)
        count = 0
        layouts = ["deep", "hill", "plant"] + [f"front{i}" for i in range(7)] + [f"rear{i}" for i in range(9)]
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
                self.assertGreaterEqual(len(checks), 6 if layout in ("deep", "hill") else 1)
                for x, y, z, block in checks:
                    self.assertEqual(world[int(x), int(y), int(z)], block)
                if layout not in ("deep", "hill"):
                    if layout != "plant":
                        slope = stair if layout.startswith("front") else stair ^ 1
                        self.assertEqual(source.count(f'stone_brick_stairs ["weirdo_direction"={slope}'), int(layout[-1]))
                    continue
                self.assertEqual(source.count("structure load squiggle:beds_" + pillow), 2)
                self.assertIn(f'spruce_stairs ["weirdo_direction"={stair}', source)
                axis = "east_west" if dx else "north_south"
                self.assertEqual(source.count(f'"lever_direction"="up_{axis}"'), 3)
                if layout == "deep":
                    for slope in (stair, stair ^ 1):
                        self.assertEqual(source.count(f'stone_brick_stairs ["weirdo_direction"={slope}'), 7)
        self.assertEqual(count, len(lines))

    def test_every_write_inside_inspected_volumes(self):
        for layout in ("hill", "deep"):
            world = model(layout)
            for x, y, z in world:
                if layout == "hill":
                    self.assertTrue(abs(x) <= 18 and 3 <= z <= 41 and 0 <= y <= 8)
                elif 11 <= z <= 33:
                    self.assertTrue(abs(x) <= 12 and 0 <= y <= 8)
                else:
                    self.assertTrue(0 <= y <= 11 and (
                        (3 <= z <= 10 and abs(x) <= 2) or (34 <= z <= 41 and 7 <= x <= 9)))
                if world[x,y,z] in {"poppy", "cornflower", "dandelion"}:
                    self.assertEqual(world[x,y-1,z], "grass_block")
                if layout == "hill" and world[x,y,z] in {"grass_block", "oak_leaves"}:
                    self.assertNotEqual(world.get((x,y-1,z)), "air", (x,y,z))

    def test_hill_bridges_dips_and_both_shells_span_caves(self):
        for layout in ("deep", "hill"):
            world = model(layout)
            radius, near, far = (18, 3, 41) if layout == "hill" else (12, 11, 33)
            for x in range(-radius, radius+1):
                for z in range(near, far+1):
                    self.assertNotIn(world.get((x, 0, z)), (None, "air", "water"))
            for x in range(-12, 13):
                for z in range(11, 34):
                    self.assertEqual(world[x, 6, z], "stone_bricks")

    def test_all_adaptive_stairs_connect_to_the_rooms(self):
        base = {(x,y,z+7): v for (x,y,z), v in model("deep").items()}
        for name, count, x, near, far, end in [("front",7,0,3,9,3), ("rear",9,8,49,57,57)]:
            for rise in range(count):
                extension = model(name + str(rise))
                for a, b, c in extension:
                    self.assertTrue(abs(a-x) <= 1 and 7 <= b <= 19 and near <= c <= far)
                world = base | extension
                self.assertIn((0,0,23), reachable(world, (x,7+rise,end)))
                for y in range(8+rise,20):
                    self.assertEqual(world[x,y,end], "air")

    def test_routes_and_closed_door(self):
        for layout, height in (("hill", 0), ("deep", 7)):
            world = model(layout)
            entry, exit_pad = (0,height,3), (8,height,41)
            rooms = {(-3,0,14), (0,0,16), (7,0,16), (-7,0,16), (-8,0,28), (6,0,26)}
            self.assertTrue((rooms | {exit_pad}) <= reachable(world, entry))
            world[0,2,13] = "iron_block"
            self.assertTrue(rooms <= reachable(world, exit_pad))
            # The continuous hill base lets the walker go around outside
            # and re-enter through the escape tunnel. Isolate the door test.
            for y in range(1, 4):
                world[8,y,33] = "stone_bricks"
            outside = reachable(world, entry)
            self.assertIn((-3,0,12), outside)
            self.assertFalse(rooms & outside)

    def test_equipment_lighting_and_irrigation(self):
        for layout in ("hill", "deep"):
            world = model(layout)
            self.assertNotIn("wheat", world.values())
            self.assertNotIn("carrots", world.values())
            world.update(model("plant"))
            self.assertEqual(list(world.values()).count("bed"), 8)
            self.assertTrue({"crafting_table", "cartography_table", "chest", "barrel",
                             "furnace", "smoker", "anvil"} <= set(world.values()))
            self.assertEqual(world[0,4,13], "sticky_piston")
            self.assertEqual(world[-2,2,13], "unpowered_repeater")
            self.assertEqual(world[-1,3,13], "redstone_torch")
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
