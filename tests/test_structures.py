"""Static checks for the small command subset used by the newer builds."""

import unittest
from zipfile import ZipFile
from itertools import product
from pathlib import Path

FUNCTIONS = Path(__file__).resolve().parents[1] / "instant-builds/functions"
# Inclusive X, Y, Z bounds relative to the player.
BOUNDS = {
    "parkour": ((3, 24), (-1, 5), (3, 13)),
    "dungeon": ((3, 23), (-1, 4), (3, 23)),
    "treehouse": ((3, 17), (-1, 15), (3, 20)),
    "arena": ((3, 21), (-1, 5), (3, 21)),
    "house": ((3, 9), (-1, 3), (3, 9)),
    "underwater": ((3, 15), (-1, 4), (3, 13)),
    "village": ((3, 25), (-2, 5), (3, 26)),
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
        if name in {"village", "house"} and parts[:2] == ["execute", "positioned"]:
            if parts[5] != "run":
                raise ValueError(line)
            command = " ".join(parts[6:])
            if command == "function internal/house":
                command = None
            world.update(blocks("internal/house", point(parts[2:5]), command))
            continue
        if parts[0] not in ("fill", "setblock"):
            raise ValueError(line)
        start = point(parts[1:4])
        end = point(parts[4:7]) if parts[0] == "fill" else start
        args = parts[7:] if parts[0] == "fill" else parts[4:]
        block = args[0].removeprefix("minecraft:")
        states = ['["persistent_bit"=true]'] if block == "azalea_leaves" else []
        if block == "wooden_door":
            upper = "true" if start[1] == 1 else "false"
            states = [f'["minecraft:cardinal_direction"="south","upper_block_bit"={upper},'
                      '"open_bit"=false,"door_hinge_bit"=false]']
        if args != ["minecraft:" + block, *states]:
            raise ValueError(line)
        axes = [range(a, b + 1) for a, b in zip(start, end)]
        volume = len(axes[0]) * len(axes[1]) * len(axes[2])
        if not 1 <= volume <= 32768:
            raise ValueError(line)
        for pos in product(*axes):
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

    def test_parkour_landings_and_reset_floor(self):
        world = blocks("parkour")
        route = [(5, 5), (7, 5), (10, 5), (13, 5), (16, 5), (19, 5),
                 (22, 5), (22, 8), (22, 11), (19, 11), (16, 11), (13, 11),
                 (10, 11), (7, 11), (4, 11)]
        self.assertEqual(world[5, 0, 5], "emerald_block")
        self.assertEqual(world[4, 0, 11], "gold_block")
        for x, z in route:
            self.assertNotEqual(world[x, 0, z], "air")
        for (x, z), (u, v) in zip(route, route[1:]):
            self.assertTrue(x == u or z == v)
            between = [world[i, 0, j] for i in range(min(x, u), max(x, u) + 1)
                       for j in range(min(z, v), max(z, v) + 1)]
            self.assertIn(between.count("air"), (1, 2))
        for x, z in product(range(3, 25), range(3, 14)):
            self.assertEqual(world[x, -1, z], "grass_block")
            self.assertTrue(all(world[x, y, z] == "air" for y in range(1, 6)))

    def test_access_routes(self):
        routes = {
            "dungeon": ((7, -1, 3), [(7, -1, 23), (13, -1, 14)]),
            "treehouse": ((10, 0, 3), [(10, 6, 14), (4, 6, 14)]),
            "arena": ((12, -1, 3), [(12, -1, 11), (12, 2, 19)]),
            "village": ((12, -1, 3), [(7, -1, 8), (21, -1, 8), (7, -1, 23),
                                      (21, -1, 23), (12, -1, 13), (17, -1, 14)]),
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
        self.assertEqual({pos: b for pos, b in house.items() if pos[1] >= 0}, cottage)
        self.assertIn((6, -1, 6), reachable(house, (6, -1, 3)))
        self.assertEqual(house[4, 0, 8], "crafting_table")
        self.assertEqual(house[8, 0, 8], "chest")

    def test_underwater_room(self):
        world = blocks("underwater")
        for (x, y, z), block in world.items():
            if y == -1:
                self.assertEqual(block, "smooth_stone")
            elif x == 9 and z == 3 and y in (0, 1):
                self.assertEqual(block, "wooden_door")
            elif x in (3, 15) or z in (3, 13) or y == 4:
                self.assertIn(block, {"glass", "sea_lantern"})
            else:
                self.assertEqual(block, "air")
        self.assertEqual(len(world), 13 * 6 * 11)

    def test_level_door_access(self):
        world = blocks("underwater")
        for x in (8, 10):
            self.assertEqual(world[x, 0, 3], "sea_lantern")
        # Model passage through an open door, without simulating water physics.
        for y in (0, 1):
            self.assertEqual(world[9, y, 3], "wooden_door")
            world[9, y, 3] = "air"
        self.assertIn((9, -1, 12), reachable(world, (9, -1, 3)))

    def test_packed_cottages_match_source(self):
        download = FUNCTIONS.parents[1] / "downloads/InstantBuilds.mcpack"
        with ZipFile(download) as archive:
            for name in ("house", "village"):
                source = archive.read(f"functions/{name}.mcfunction").decode()
                self.assertEqual(blocks(name, source=source), blocks(name))
