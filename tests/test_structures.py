"""Static checks for the small command subset used by the newer builds."""

import re
import unittest
from zipfile import ZipFile
from itertools import product
from pathlib import Path

FUNCTIONS = Path(__file__).resolve().parents[1] / "squiggle-builds/functions"
# Inclusive template bounds before rotation.
BOUNDS = {
    "castle": ((3, 41), (-1, 23), (3, 41)),
    "maze": ((3, 21), (-1, 2), (3, 21)),
    "pyramid": ((3, 23), (-1, 9), (3, 23)),
    "bunker": ((3, 17), (-6, 0), (3, 17)),
    "bridge": ((3, 27), (-5, 1), (3, 7)),
    "skyscraper": ((3, 15), (-1, 30), (3, 15)),
    "parkour": ((3, 35), (-2, 23), (-5, 41)),
    "dungeon": ((3, 23), (-1, 4), (3, 23)),
    "treehouse": ((3, 17), (-1, 15), (3, 20)),
    "arena": ((3, 21), (-1, 5), (3, 21)),
    "house": ((3, 17), (-1, 15), (3, 19)),
    "village": ((3, 43), (-2, 15), (3, 40)),
}


def blocks(name, origin=(0, 0, 0), source=None):
    def point(coords):
        if len(coords) != 3 or not all(v.startswith("~") for v in coords):
            raise ValueError(coords)
        return tuple(base + int(v[1:] or 0) for base, v in zip(origin, coords))

    world = {}
    if source is None:
        source = (FUNCTIONS / f"{name}.mcfunction").read_text()
    for line in source.splitlines():
        if not line or line.startswith(("#", "say ")):
            continue
        parts = line.split()
        if parts[:2] == ["execute", "positioned"]:
            if parts[5:7] != ["run", "function"] or parts[7] not in ("internal/house", "internal/tower"):
                raise ValueError(line)
            world.update(blocks(parts[7], point(parts[2:5])))
            continue
        if parts[0] not in ("fill", "setblock"):
            raise ValueError(line)
        start = point(parts[1:4])
        end = point(parts[4:7]) if parts[0] == "fill" else start
        args = parts[7:] if parts[0] == "fill" else parts[4:]
        block = args[0].removeprefix("minecraft:")
        mode = args[1:]
        if block in ("dark_oak_stairs", "spruce_stairs"):
            if len(mode) != 1 or not re.fullmatch(
                    r'\["weirdo_direction"=[0-3],"upside_down_bit"=false\]', mode[0]):
                raise ValueError(line)
            mode = []
        if block in ("chest", "furnace") and mode:
            if len(mode) != 1 or not re.fullmatch(
                    r'\["minecraft:cardinal_direction"="(north|south|east|west)"\]', mode[0]):
                raise ValueError(line)
            mode = []
        if args[0] != "minecraft:" + block or mode not in ([], ["hollow"], ["outline"]):
            raise ValueError(line)
        axes = [range(a, b + 1) for a, b in zip(start, end)]
        volume = len(axes[0]) * len(axes[1]) * len(axes[2])
        if not 1 <= volume <= 32768:
            raise ValueError(line)
        for pos in product(*axes):
            if mode and all(a < v < b for a, v, b in zip(start, pos, end)):
                if mode == ["hollow"]:
                    world[pos] = "air"
            else:
                world[pos] = block
    return world


def reachable(world, start):
    """Walk with two blocks of headroom and up to one block of elevation change."""
    floor = {(x, y, z) for (x, y, z), block in world.items()
             if block not in {"air", "water", "oak_fence", "wheat", "chest"}
             and all(world.get((x, y + h, z), "air") == "air" for h in (1, 2))}
    seen = set()
    todo = [start]
    while todo:
        x, y, z = pos = todo.pop()
        if pos in seen or pos not in floor:
            continue
        seen.add(pos)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (-1, 0, 1):
                # On a step, the lower column needs extra headroom.
                low_x, low_z = (x + dx, z + dz) if dy < 0 else (x, z)
                if dy and world.get((low_x, max(y, y + dy) + 2, low_z), "air") != "air":
                    continue
                todo.append((x + dx, y + dy, z + dz))
    return seen


class StructureTests(unittest.TestCase):
    def test_bounds_and_command_limits(self):
        for name, bounds in BOUNDS.items():
            with self.subTest(name=name):
                actual = tuple((min(axis), max(axis)) for axis in zip(*blocks(name)))
                self.assertEqual(actual, bounds)

    def test_castle_gate_and_courtyard(self):
        world = blocks("castle")
        walk = reachable(world, (22, -1, 3))
        for z in range(3, 18):
            for x in range(20, 25):
                self.assertIn((x, -1, z), walk)
                for y in range(3):
                    self.assertEqual(world[x, y, z], "air")
        self.assertEqual(world[22, 3, 5], "iron_bars")
        for x in (18, 26):
            for z in range(17, 26):
                self.assertIn((x, -1, z), walk)
        for z in range(25, 30):
            self.assertEqual(world[22, -1, z], "red_wool")
            self.assertIn((22, 0 if z == 29 else -1, z), walk)
        self.assertIn((22, 1, 30), walk)
        self.assertEqual(world[22, 1, 30], "spruce_stairs")
        self.assertEqual(world[22, 4, 31], "gold_block")
        # Close only the gateway. No second route through the outer curtain.
        for x, y in product(range(19, 26), range(6)):
            world[x, y, 5] = "stone_bricks"
        outside = reachable(world, (22, -1, 3))
        self.assertNotIn((22, -1, 14), outside)

    def test_castle_circuit(self):
        world = blocks("castle")
        walk = reachable(world, (22, -1, 3))
        for x in (12, 13, 31, 32):
            for h in range(7):
                self.assertEqual(world[x, h, 22-h], "spruce_stairs")
                self.assertIn((x, h, 22-h), walk)
                for clearance in range(1, 4):
                    self.assertEqual(world[x, h+clearance, 22-h], "air")
        for x, z in product((9, 35), repeat=2):
            for y in (-1, 6):
                self.assertIn((x, y, z), walk)
            self.assertIn((x+1, -1, z+2), walk)
            self.assertEqual(world[x+2, 0, z+2], "crafting_table")
            self.assertEqual(world[x, 9, z+(-4 if z == 9 else 4)], "glass")
        for i in range(9, 36):
            for side in (9, 35):
                self.assertIn((side, 6, i), walk)
                self.assertIn((i, 6, side), walk)
        for i in range(14, 31):
            for edge in (7, 11, 33, 37):
                self.assertNotEqual(world[i, 7, edge], "air")
                if i != 15 or edge not in (11, 33):  # Stair landings
                    self.assertNotEqual(world[edge, 7, i], "air")

    def test_castle_spires_and_basin(self):
        world = blocks("castle")
        for x, z in product((9, 35), repeat=2):
            for y, radius in enumerate((6, 5, 4, 4, 3, 2, 2, 1, 1), 13):
                for i in range(-radius, radius+1):
                    for pos in [(x+i, y, z), (x, y, z+i)]:
                        self.assertIn(world[pos], {"dark_prismarine", "warped_planks"})
                self.assertEqual(world[x+radius, y, z+radius], "air" if radius > 1 else "dark_prismarine")
            self.assertEqual(world[x, 23, z], "gold_block")
        water = {pos for pos, block in world.items() if block == "water"}
        self.assertEqual(water, set(product(range(20, 25), [0], range(19, 24))) - {(22, 0, 21)})
        for x, y, z in water:
            self.assertEqual(world[x, -1, z], "stone_bricks")
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                self.assertIn(world[x+dx, y, z+dz], {"water", "deepslate_bricks", "chiseled_stone_bricks"})

    def test_castle_stair_rotation(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            lines = pack.read("functions/castle.mcfunction").decode().splitlines()
        for yaw, up, left, right, seat in [(0, 3, 0, 1, 2), (90, 0, 2, 3, 1),
                                           (180, 2, 1, 0, 3), (-90, 1, 3, 2, 0)]:
            slopes = [int(re.search(r'weirdo_direction"=(\d)', line)[1])
                      for line in dispatch(lines, yaw) if "_stairs " in line]
            self.assertEqual(slopes, [up]*14 + [left, right]*7 + [seat])

    def test_parkour_jumps(self):
        world = blocks("parkour")
        # Inclusive landing rectangles (x, z, width along X, depth along Z, y).
        route = [
            (3, 4, 3, 3, 0), (7, 4, 2, 3, 0), (10, 4, 2, 3, 1), (13, 4, 2, 3, 1), (16, 4, 2, 3, 2),
            (19, 4, 2, 3, 3), (22, 5, 2, 2, 4), (25, 4, 3, 3, 4), (25, 8, 2, 2, 5),
            (25, 11, 2, 2, 6), (25, 14, 3, 3, 6), (21, 15, 3, 1, 7), (17, 15, 3, 1, 8),
            (14, 15, 2, 1, 9), (11, 15, 2, 1, 9), (8, 14, 2, 3, 10), (8, 18, 2, 2, 10),
            (8, 21, 2, 1, 11), (8, 23, 3, 3, 11), (12, 24, 2, 2, 12), (15, 24, 2, 2, 13),
            (18, 24, 2, 1, 14), (21, 24, 1, 1, 15), (23, 24, 1, 1, 16), (25, 24, 1, 1, 16),
            (27, 24, 1, 1, 17), (27, 26, 1, 1, 17), (27, 29, 1, 1, 17), (27, 31, 1, 1, 18),
            (25, 33, 5, 3, 18),  # Exclude the arch at the back.
        ]
        self.assertEqual(len(route) - 1, 29)
        self.assertEqual(world[3, 0, 5], "emerald_block")
        self.assertEqual(world[27, 18, 34], "gold_block")
        pads = []
        for x, z, w, d, y in route:
            pad = set(product(range(x, x + w), range(z, z + d)))
            for i, j in pad:
                self.assertNotIn(world[i, y, j], {"air", "water"})
                for h in range(1, 5):
                    self.assertEqual(world[i, y+h, j], "air")
            pads.append(pad)
        for n, (a, b) in enumerate(zip(pads, pads[1:])):
            y, top = route[n][-1], route[n+1][-1]
            self.assertIn(top-y, (0, 1))
            # Closest aligned edges, no diagonal leaps. Only level jumps can
            # span two empty blocks. Check the entire flight corridor.
            distance, x, z, u, v = min(
                (abs(x-u)+abs(z-v), x, z, u, v)
                for x, z in a for u, v in b if x == u or z == v)
            self.assertIn(distance, (2,) if top > y else (2, 3))
            for step in range(1, distance):
                i, j = x + (u-x)*step//distance, z + (v-z)*step//distance
                for h in range(y, top+5):
                    self.assertEqual(world[i, h, j], "air")
                self.assertEqual(world[i, -1, j], "water")

    def test_parkour_recovery_and_viewing(self):
        world = blocks("parkour")
        self.assertNotIn("lava", world.values())
        # Every water tile is one deep, lined and reachable from the start.
        pool = set()
        for x, z in product(range(3, 36), range(-5, 42)):
            self.assertIn(world[x, -2, z], {"dark_prismarine", "sea_lantern", "prismarine"})
            if world[x, -1, z] == "water":
                self.assertTrue(3 < x < 35 and -5 < z < 41)
                self.assertEqual(world[x, 0, z], "air")
                self.assertEqual(world[x, 1, z], "air")
                pool.add((x, z))
        seen, todo = set(), [(6, 5)]
        while todo:
            x, z = todo.pop()
            if (x, z) in seen or (x, z) not in pool:
                continue
            seen.add((x, z))
            todo.extend([(x+1, z), (x-1, z), (x, z+1), (x, z-1)])
        self.assertEqual(seen, pool)
        for base, goal in [((34, -1, 14), (26, 6, 15)), ((9, -1, 37), (9, 11, 24)),
                           ((7, -1, -3), (16, 4, -3)), ((3, -1, 3), (4, 0, 5))]:
            x, _, z = base
            self.assertTrue({(x+1, z), (x-1, z), (x, z+1), (x, z-1)} & pool)
            path = reachable(world, base)
            self.assertIn(goal, path)
            self.assertNotIn((27, 18, 34), path)
        for x, z in product(range(30, 34), range(32, 38)):
            self.assertIn((x, z), pool)
            for y in range(23):
                self.assertEqual(world[x, y, z], "air")

    def test_treehouse_canopy(self):
        world = blocks("treehouse")
        for y in range(11, 16):
            self.assertEqual(world[10, y, 14], "moss_block")

    def test_access_routes(self):
        routes = {
            "dungeon": ((7, -1, 3), [(7, -1, 23), (13, -1, 14)]),
            "treehouse": ((10, 0, 3), [(10, 6, 14), (4, 6, 14)]),
            "arena": ((12, -1, 3), [(12, -1, 11), (12, 2, 19)]),
            "village": ((23, -1, 3), [(10, -1, 11), (36, -1, 11), (10, -1, 30),
                                      (36, -1, 30), (21, -1, 11), (19, -1, 31)]),
        }
        for name, (start, destinations) in routes.items():
            with self.subTest(name=name):
                world = blocks(name)
                visited = reachable(world, start)
                for pos in destinations:
                    self.assertIn(pos, visited, f"{name} cannot reach {pos}")
        self.assertEqual(blocks("dungeon")[12, 0, 14], "chest")
        self.assertEqual(list(blocks("village").values()).count("crafting_table"), 4)

    def test_public_house_uses_offset_cottage(self):
        house = blocks("house")
        cottage = blocks("internal/house", (3, 0, 3))
        self.assertEqual(house, cottage)
        self.assertEqual(house[6, 0, 15], "crafting_table")
        self.assertEqual(house[8, 0, 15], "chest")
        self.assertEqual(house[8, 1, 15], "air")

    def test_cottage_shell_and_stairs(self):
        world = blocks("internal/house")
        walk = reachable(world, (7, -1, 0))
        for x in (10, 11):
            self.assertIn((x, -1, 7), walk)
            for i in range(4):
                self.assertEqual(world[x, i, 8+i], "spruce_stairs")
                self.assertIn((x, i, 8+i), walk)
            self.assertIn((x, 3, 12), walk)
        for x in (3, 4, 5):
            self.assertIn((x, -1, 11), walk)
        self.assertIn((5, 3, 9), walk)
        self.assertEqual(world[5, 4, 8], "red_wool")
        for z in range(4, 17):
            for x in range(15):
                y = 7 + min(x, 14-x)
                if (x, z) == (4, 13):
                    self.assertTrue(all(world[x, h, z] == "brick_block" for h in range(15)))
                    continue
                self.assertEqual(world[x, y, z], "dark_oak_planks" if x == 7 else "dark_oak_stairs")
                if 0 < x < 14:
                    self.assertNotEqual(world[x, y-1, z], "air")
        for x, z in product(range(1, 14), range(5, 16)):
            if x in (1, 13) or z in (5, 15):
                for y in range(7 + min(x, 14-x)):
                    self.assertEqual(world[x, y, z] == "air", (x, z) == (7, 5) and y < 2)

    def test_village_plots_and_paths(self):
        village = blocks("village")
        paved = {p: b for p, b in village.items() if b in ("smooth_stone", "air")}
        paths = reachable(paved, (23, -1, 3))
        walk = reachable(village, (23, -1, 3))
        occupied = set()
        for x, z in product((3, 29), (5, 24)):
            plot = blocks("internal/house", (x, 0, z))
            self.assertTrue(occupied.isdisjoint(plot))
            occupied.update(plot)
            self.assertTrue(all(village[p] == b for p, b in plot.items()))
            self.assertIn((x+7, -1, z), paths)
            self.assertIn((x+5, 3, z+9), walk)
            self.assertIn((x+5, -1, z+11), walk)
        self.assertIn((21, -1, 11), paths)
        self.assertIn((19, -1, 31), paths)
        self.assertEqual(village[23, 0, 11], "water")
        for x, z in product(range(20, 27), range(28, 35)):
            self.assertEqual(village[x, -1, z], "water" if x == 23 else "farmland")
            if x != 23:
                self.assertEqual(village[x, 0, z], "wheat")

    def test_rotated_cottage_states(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            for name, count in (("house", 1), ("village", 4)):
                lines = pack.read(f"functions/{name}.mcfunction").decode().splitlines()
                for yaw, rise, left, right, seat, hearth in [
                    (0, 2, 0, 1, 3, "north"), (90, 1, 2, 3, 0, "east"),
                    (180, 3, 1, 0, 2, "south"), (-90, 0, 3, 2, 1, "west"),
                ]:
                    chosen = dispatch(lines, yaw)
                    stairs = [int(re.search(r'weirdo_direction"=(\d)', line)[1])
                              for line in chosen if "_stairs " in line]
                    self.assertEqual(stairs, ([left, right]*7 + [rise]*4 + [seat])*count)
                    for block in ("chest", "furnace"):
                        self.assertEqual([line.split()[-1] for line in chosen if f":{block} " in line],
                                         [f'["minecraft:cardinal_direction"="{hearth}"]']*count)

    def test_facing_placements(self):
        # Expected near-edge centreline in template coordinates, independently
        # of the packager. Each heading must map every block, including air.
        entrances = dict(castle=22, maze=4, pyramid=13, bunker=5, skyscraper=9,
                         dungeon=7, treehouse=10, arena=12, village=23, house=10)
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            for name in BOUNDS:
                source = blocks(name)
                lines = pack.read(f"functions/{name}.mcfunction").decode().splitlines()
                for yaw, dx, dz in [(0, 0, 1), (90, -1, 0), (-90, 1, 0), (180, 0, -1)]:
                    with self.subTest(name=name, yaw=yaw):
                        selected = dispatch(lines, yaw)
                        self.assertEqual(len(selected), (len(lines) - 1) // 4 + 1)
                        self.assertTrue(selected[-1].startswith("say Squiggle Builds:"))
                        actual = blocks(name, source="\n".join(selected))
                        aligned = {}
                        for (x, y, z), block in actual.items():
                            ahead = dx*x + dz*z
                            right = dx*z - dz*x
                            self.assertGreaterEqual(ahead, 1 if name == "bridge" else 3)
                            if name == "bridge":
                                key = (ahead + 2, y, 5 + right)
                            elif name == "parkour":
                                key = (ahead, y, 5 + right)
                            else:
                                key = (entrances[name] - right, y, ahead)
                            aligned[key] = block
                        self.assertEqual(aligned, source)
                        if name == "bridge":
                            for step in range(1, 26):
                                self.assertEqual(actual[step*dx, -1, step*dz], "oak_planks")
                        elif name == "bunker":
                            self.assertEqual(actual[5*dx, 0, 5*dz], "scaffolding")
                        elif name in ("house", "castle", "maze", "skyscraper", "dungeon", "arena"):
                            for y in (0, 1):
                                self.assertEqual(actual[3*dx, y, 3*dz], "air")

    def test_yaw_boundaries(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            lines = pack.read("functions/bridge.mcfunction").decode().splitlines()
        for cardinal, samples in {
            0: [-45, -44.99, 44.99, 45],
            90: [45.01, 134.99, 135],
            -90: [-45.01, -134.99, -135],
            180: [-180, -135.01, 135.01, 179.99],
        }.items():
            for yaw in samples:
                self.assertEqual(dispatch(lines, yaw), dispatch(lines, cardinal), yaw)


def dispatch(lines, yaw):
    """Model inclusive yaw filters on the invoking player only."""
    active = []
    for line in lines:
        prefix, command = line.split(" run ")
        tokens = prefix.split()
        assert tokens.pop(0) == "execute" and "type=player" in prefix
        enabled = True
        while tokens:
            condition, entity, selector = tokens[:3]
            tokens = tokens[3:]
            assert condition in ("if", "unless") and entity == "entity"
            match = re.fullmatch(r"@s\[(?:type=player,?)?(?:rym=(-?\d+),ry=(-?\d+))?\]", selector)
            assert match, selector
            low, high = map(int, match.groups()) if match[1] else (-180, 180)
            enabled &= (low <= yaw <= high) == (condition == "if")
        if enabled:
            active.append(command)
    return active
