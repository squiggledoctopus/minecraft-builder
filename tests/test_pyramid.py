"""Static checks of the packaged adventure. No Bedrock tick or physics simulation."""

import re
import unittest
from itertools import product
from zipfile import ZipFile

from test_structures import FUNCTIONS, blocks, dispatch, pyramid_lines, reachable

# The repeater points its input, rather than its output, in this direction.
SIDES = ("south", "west", "north", "east")
VECTORS = ((0, 1), (-1, 0), (0, -1), (1, 0))


class PyramidTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            cls.lines = pyramid_lines(pack)
        cls.commands = dispatch(cls.lines, 0)
        world = blocks("pyramid", source="\n".join(cls.commands))
        cls.world = {(x, y, z-36): b for (x, y, z), b in world.items()}

    def test_lower_shell_with_limited_reach(self):
        # Model a world where a fill fails if any corner is 64 blocks ahead.
        # This is a regression case, not a universal Bedrock loading radius.
        for yaw, (dx, dz) in zip((0, 90, 180, -90), VECTORS):
            for line in dispatch(self.lines, yaw):
                parts = line.split()
                if parts[0] == "say":
                    continue
                for i in ((1, 4) if parts[0] == "fill" else (1,)):
                    x, _, z = (int(t[1:] or 0) for t in parts[i:i+3])
                    self.assertLessEqual(dx*x + dz*z, 63, line)

        for x, z in product(range(-30, 31), range(-33, 28)):
            self.assertEqual(self.world[x, -1, z], "sandstone")
        for y, radius in enumerate((27, 27, 26, 26, 25, 25, 24, 24, 23, 23)):
            for i in range(-radius, radius+1):
                edges = [(-radius, y, i), (radius, y, i), (i, y, radius)]
                if abs(i) > 6:  # Leave the entrance open.
                    edges.append((i, y, -radius))
                for point in edges:
                    self.assertNotEqual(self.world[point], "air", point)

    def test_door_faces_and_summit_landing(self):
        w = self.world
        for z in (8, 10):
            # Cover piston, torch and repeater from both rooms.
            for x, y in ((0, 14), (0, 13), (1, 13), (2, 12)):
                self.assertIn(w[x, y, z], {"red_sandstone", "chiseled_red_sandstone", "gold_block"})
            for y in (11, 12):
                self.assertEqual(w[0, y, z], "air")
            for y in (11, 12, 13):
                self.assertEqual(w[3, y, z], "air")
        for x in (3, 5, 6, 7):
            for y in range(11, 17):
                self.assertNotEqual(w[x, y, 5], "air")
        for y in (14, 15):
            self.assertEqual(w[4, y, 5], "air")
            self.assertEqual(w[4, y, 6], "air")
        for x in (5, 6):
            self.assertEqual(w[x, 10, 6], "water")
            for y in (11, 12, 13):
                self.assertEqual(w[x, y, 6], "air")

    def test_journey_and_return(self):
        w = self.world.copy()
        start = (0, 0, -33)
        # Model the piston strokes, including occupied extension cells.
        w[0, 12, 9] = "red_sandstone"
        w[4, 14, 5] = "cut_sandstone"
        w[0, 12, 0] = "gold_block"
        walk = reachable(w, start)
        for pos in [(0, 6, -25), (0, 0, -14), (12, 10, 13), (3, 10, 10)]:
            self.assertIn(pos, walk, str(pos))
        self.assertNotIn((0, 10, 7), walk, "bypass into the Void")
        w[0, 12, 9] = "air"
        walk = reachable(w, start)
        for x in (-16, -12, -8, -4):
            self.assertIn((x, 10, -4), walk, str(x))
        self.assertIn((3, 10, 8), walk, "inner switch access")
        self.assertIn((4, 13, 4), walk, "summit approach")
        self.assertNotIn((-6, 29, 1), walk, "closed shutter bypass")
        self.assertIn((6, 10, 7), walk, "exit from reset pool")
        self.assertEqual(w[5, 10, 6], "water")
        self.assertTrue(all(w[5, y, 6] == "air" for y in range(11, 16)))
        w[4, 14, 5] = "air"
        walk = reachable(w, (-6, 29, 0))
        self.assertIn(start, walk, "cannot descend from summit to entrance")
        # The summit alone must not open the optional descent.
        self.assertNotIn((15, 10, 18), walk)
        w[15, 11, 17] = w[15, 12, 17] = "air"
        walk = reachable(w, start)
        self.assertIn((-13, 1, 18), walk, "cannot reach crown")
        self.assertIn(start, reachable(w, (-13, 1, 18)), "cannot leave tomb")
        for pos, material in w.items():
            if material == "sandstone_stairs":
                self.assertIn(pos, walk, str(pos))
        for x in (-7, 7):
            for z in range(-7, 8):
                for a, b in ((x, z), (z, x)):
                    self.assertIn(w[a, 30, b], {"oak_fence", "gold_block"})

    def test_tomb_seal_in_each_heading(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            lines = pack.read("functions/pyramid.mcfunction").decode().splitlines()
        rules = [line for line in lines if "tag=sq_shrine]" in line and " run fill " in line]
        self.assertEqual(len(rules), 4)
        self.assertEqual(sum(" run playsound tile.piston.in @s " in line for line in lines), 4)
        for turn, yaw in enumerate((0, 90, 180, -90)):
            dx, dz = VECTORS[turn]
            world = blocks("pyramid", source="\n".join(dispatch(self.lines, yaw)))

            def point(x, y, z):
                return (dx*(z+36)+dz*x, y, dz*(z+36)-dx*x)

            lever = point(12, 12, 14)
            self.assertEqual(world[lever], "lever")
            self.assertEqual(world[point(-14, 2, 18)], "chest")
            self.assertEqual(world[point(-14, 3, 18)], "air")
            self.assertEqual(world[point(2, 1, 18)], "polished_blackstone_pressure_plate")
            self.assertEqual(world[point(2, 0, 18)], "emerald_block")
            self.assertEqual(world[point(2, 4, 18)], "amethyst_block")

            def relative(coords):
                return tuple(a + int(b[1:]) for a, b in zip(lever, coords))

            def openings():
                result = []
                for line in rules:
                    guard, fill = line.split(" run fill ")
                    conditions = guard.split(" if block ")[1:]
                    if all(world.get(relative(c.split()[:3])) == c.split()[3].split(":")[1]
                           for c in conditions):
                        self.assertEqual(fill.split()[6:], ["minecraft:air"])
                        result.append([relative(fill.split()[:3]), relative(fill.split()[3:6])])
                return result

            # Vary each physical shutter independently, including during reset.
            for beam, stairs in product((False, True), repeat=2):
                world[point(0, 12, 0)] = "air" if beam else "gold_block"
                world[point(4, 14, 5)] = "air" if stairs else "cut_sandstone"
                seal = [point(15, y, 17) for y in (11, 12)]
                self.assertEqual(openings(), [seal] if beam and stairs else [])
            for cell in seal:
                world[cell] = "air"
            self.assertFalse(openings(), "an opened tomb must stay open")

    def test_rotated_components(self):
        for turn, yaw in enumerate((0, 90, 180, -90)):
            dx, dz = VECTORS[turn]
            for base, line in zip(self.commands, dispatch(self.lines, yaw), strict=True):
                if '["' not in base:
                    continue
                state = base.split()[-1]
                if ":sticky_piston " in base:
                    state = state.replace("=4]", f"={(4, 2, 5, 3)[turn]}]")
                elif ":lever " in base and dx:
                    state = state.replace("north_south", "east_west")
                elif ":unpowered_repeater " in base:
                    side = state.split('"')[3]
                    state = state.replace(side, SIDES[(SIDES.index(side)+turn) % 4])
                elif ":sandstone_stairs " in base:
                    n = int(state.split("=")[1][0])
                    state = state.replace(f"={n},", f"={(0, 2, 1, 3)[((0, 2, 1, 3).index(n)+turn)%4]},")
                self.assertEqual(line.split()[-1], state, line)
                if base.startswith("setblock"):
                    x, y, z = (int(t[1:] or 0) for t in base.split()[1:4])
                    actual = tuple(int(t[1:] or 0) for t in line.split()[1:4])
                    self.assertEqual(actual, (dx*z+dz*x, y, dz*z-dx*x))

    def test_water_and_beacon(self):
        w = self.world
        water = [p for p, b in w.items() if b == "water"]
        self.assertEqual(len(water), 24)
        for x, y, z in water:
            for a, b, c in [(x+dx, y, z+dz) for dx, dz in VECTORS] + [(x, y-1, z)]:
                self.assertIn(w[a, b, c], {"water", "glass", "polished_blackstone", "prismarine",
                                           "sea_lantern", "smooth_sandstone", "cut_sandstone",
                                           "waxed_cut_copper", "gold_block"}, (a, b, c))
        self.assertEqual(w[0, 10, 0], "beacon")
        for x, z in product(range(-1, 2), repeat=2):
            self.assertEqual(w[x, 9, z], "iron_block")
        self.assertEqual(w[-1, 12, 0], "gold_block")
        self.assertEqual(w[0, 12, 0], "air")
        for y in range(11, 38):
            self.assertIn(w[0, y, 0], {"glass", "yellow_stained_glass", "air"})
        self.assertIn("minecraft:beacon", self.commands[-1])

    def test_local_controls(self):
        w = self.world
        self.assertEqual(list(w.values()).count("lever"), 6)
        for x, z in [(12, 14), (-16, -3), (-12, -3), (-8, -3), (-4, -3)]:
            self.assertEqual(w[x, 12, z], "lever")
            self.assertEqual(w[x-1, 11, z], "redstone_lamp")
            self.assertEqual(w[x+1, 11, z], "noteblock")
        self.assertEqual([w[x, 10, -3] for x in (-15, -11, -7)],
                         ["gold_block", "iron_block", "packed_ice"])
        for (x, y, z), material in w.items():
            if material == "noteblock":
                self.assertEqual(w[x, y+1, z], "air")
            if material in ("lever", "unpowered_repeater", "redstone_wire", "redstone_torch",
                            "unlit_redstone_torch"):
                self.assertNotEqual(w[x, y-1, z], "air")
        self.assertEqual(w[3, 13, 9], "lever")
        self.assertEqual(w[1, 13, 9], "redstone_torch")
        self.assertEqual(w[0, 13, 9], "red_sandstone")
        for x in (-2, 0, 2):
            self.assertEqual(w[x, 14, 2], "noteblock")
            self.assertEqual(w[x, 13, 1], "redstone_lamp")

    def test_interlock(self):
        # Trace steady-state power through the actual dust runs and repeaters.
        w = self.world
        repeaters = {}
        for cmd in self.commands:
            if "minecraft:unpowered_repeater " in cmd:
                x, y, z = (int(t[1:] or 0) for t in cmd.split()[1:4])
                side, delay = re.search(r'direction"="(\w+)","repeater_delay"=(\d)', cmd).groups()
                repeaters[x, y, z-36] = (side, int(delay))
        self.assertEqual(repeaters[2, 12, 9], ("east", 0))
        for x in (-3, -1, 1):
            self.assertEqual(repeaters[x, 13, 2], ("west", 3))
        for x in (-7, -5, 3):
            self.assertEqual(repeaters[x, 12, 4 if x == 3 else 0], ("west", 0))
        for z in (1, 3):
            self.assertEqual(repeaters[-4, 12, z], ("north", 0))
        self.assertEqual(w[-6, 13, 0], "unlit_redstone_torch")
        self.assertEqual(w[-6, 13, -1], "redstone_lamp")
        self.assertEqual(w[-4, 13, 2], "unlit_redstone_torch")
        for pos in ((-2, 12, 0), (4, 12, 5), (0, 14, 9)):
            self.assertEqual(w[pos], "sticky_piston")
        self.assertIn('~14 ~45 minecraft:sticky_piston ["facing_direction"=0]', '\n'.join(self.commands))
        self.assertIn('~12 ~41 minecraft:sticky_piston ["facing_direction"=1]', '\n'.join(self.commands))
        self.assertIn('~12 ~36 minecraft:sticky_piston ["facing_direction"=4]', '\n'.join(self.commands))

        def wire(start, end, z, signal):
            for x in range(start, end+1):
                self.assertEqual(w[x, 12, z], "redstone_wire")
            return signal and end-start < 15

        for inputs in product((False, True), repeat=4):
            with self.subTest(inputs=inputs):
                torches = {}
                for x, on in zip((-16, -12, -8, -4), inputs):
                    self.assertEqual(repeaters[x, 11, -2], ("north", 0))
                    self.assertEqual(w[x, 12, -1], "redstone_torch")
                    torches[x] = not on
                inhibit = any(wire(x, -8, 0, torches[x]) for x in (-16, -12, -8))
                self.assertEqual(not inhibit, all(inputs[:3]))
                blocked = wire(-4, -3, 0, inhibit or torches[-4])
                self.assertEqual(not blocked, all(inputs))
                self.assertEqual(not wire(-4, 2, 4, blocked), all(inputs))
