"""Static checks for the small command subset used by the newer builds."""

import re
import unittest
from zipfile import ZipFile
from itertools import product
from pathlib import Path

from bed_reader import expand_beds
import bridge
import cottage
import village
import castle
import pyramid
import treehouse
import arena

FUNCTIONS = Path(__file__).resolve().parents[1] / "squiggle-builds/functions"
# Inclusive template bounds before rotation.
# The two terrain-dependent bunker layouts have their own bounds and rotation suite.
BOUNDS = {
    "arena": ((-42,42), (-1,26), (3,71)),
    "castle": ((-30,30), (-4,44), (3,89)),
    "pyramid": ((4, 64), (-1, 37), (3, 63)),
    "bridge": ((3, 27), (-5, 9), (2, 8)),
    "skyscraper": ((3, 23), (-3, 55), (3, 23)),
    "parkour": ((3, 35), (-2, 23), (-5, 41)),
    "treehouse": ((-28, 28), (-2, 48), (3, 59)),
    "house": ((1, 33), (-3, 22), (3, 42)),
    "village": ((-43,43), (-2,39), (3,90)),
}


REDSTONE_STATES = {
    "golden_rail": r'\["rail_direction"=[0-5]\]',
    "sticky_piston": r'\["facing_direction"=[0-5]\]',
    "lever": r'\["lever_direction"="(up_north_south|up_east_west|north|south|east|west)","open_bit"=false\]',
    "unpowered_repeater": r'\["minecraft:cardinal_direction"="(north|south|east|west)","repeater_delay"=[0-3]\]',
    "redstone_torch": r'\["torch_facing_direction"="top"\]',
    "unlit_redstone_torch": r'\["torch_facing_direction"="top"\]',
}

BED_STATE = re.compile(r'\["direction"=([0-3]),"head_piece_bit"=(true|false),"occupied_bit"=false\]')


def blocks(name, origin=(0, 0, 0), source=None):
    def point(coords):
        if len(coords) != 3 or not all(v.startswith("~") for v in coords):
            raise ValueError(coords)
        return tuple(base + int(v[1:] or 0) for base, v in zip(origin, coords))

    world = {}
    if source is None:
        source = (FUNCTIONS / f"{name}.mcfunction").read_text()
        if name == "castle":
            source = "\n".join(castle.plans()["raise"][0])
        if name == "village":
            source = "\n".join(line for lines,_ in village.plans().values() for line in lines)
        if name == "house":
            source = "\n".join(cottage.generate())
        if name == "bridge":
            source = "\n".join(bridge.generate())
        if name == "arena":
            source = "\n".join(arena.plans()["raise"][0])
        if name == "treehouse":
            source = "\n".join(treehouse.plans()["grow"][0])
        if name == "pyramid":
            source = "\n".join(pyramid.generate())
    for line in (cmd for raw in source.splitlines() for cmd in expand_beds(raw)):
        if not line or line.startswith(("#", "say ")):
            continue
        parts = line.split()
        if parts[:2] == ["execute", "positioned"]:
            if parts[5:7] != ["run", "function"] or parts[7] != "internal/flight":
                raise ValueError(line)
            world.update(blocks(parts[7], point(parts[2:5])))
            continue
        if parts[:2] == ["replaceitem", "block"]:
            if world.get(point(parts[2:5])) not in ("barrel", "chest"):
                raise ValueError(line)
            continue
        if parts[0] not in ("fill", "setblock"):
            raise ValueError(line)
        start = point(parts[1:4])
        end = point(parts[4:7]) if parts[0] == "fill" else start
        args = parts[7:] if parts[0] == "fill" else parts[4:]
        block = args[0].removeprefix("minecraft:")
        mode = args[1:]
        if block == "rail" and mode and re.fullmatch(r'\["rail_direction"=[0-9]\]', mode[0]):
            mode = []
        if block in REDSTONE_STATES:
            if len(mode) != 1 or not re.fullmatch(REDSTONE_STATES[block], mode[0]):
                raise ValueError(line)
            mode = []
        if block == "spruce_slab" and mode == ['["minecraft:vertical_half"="top"]']:
            mode = []
        if block == "farmland" and mode == ['["moisturized_amount"=7]']:
            mode = []
        if block == "bed":
            if parts[0] != "setblock" or len(mode) != 1 or not BED_STATE.fullmatch(mode[0]):
                raise ValueError(line)
            mode = []
        if block in ("azalea_leaves", "azalea_leaves_flowered", "oak_leaves"):
            if mode != ['["persistent_bit"=true,"update_bit"=false]']:
                raise ValueError(line)
            mode = []
        if (block == "oak_log" and mode in (['["pillar_axis"="x"]'], ['["pillar_axis"="z"]'])
                or block == "lantern" and mode == ['["hanging"=true]']
                or block == "cave_vines_head_with_berries" and mode == ['["growing_plant_age"=25]']):
            mode = []
        if block in ("wall_sign", "barrel", "ladder") and (mode or block == "wall_sign"):
            if len(mode) != 1 or not re.fullmatch(r'\["facing_direction"=[2-5]\]', mode[0]):
                raise ValueError(line)
            mode = []
        if block in ("dark_prismarine_stairs", "dark_oak_stairs", "spruce_stairs", "sandstone_stairs", "stone_brick_stairs"):
            if len(mode) != 1 or not re.fullmatch(
                    r'\["weirdo_direction"=[0-3],"upside_down_bit"=(?:true|false)\]', mode[0]):
                raise ValueError(line)
            mode = []
        if block in ("chest", "furnace", "smoker", "blast_furnace", "anvil", "dark_oak_fence_gate") and mode:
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
             if block not in {"air", "water", "oak_fence", "wheat", "chest", "bed"}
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
    def test_castle_perimeter_and_routes(self):
        w = blocks("castle")
        for x in (-1,0,1):
            self.assertEqual(w[x,0,38],"dark_oak_fence_gate")
            for z in (36,37,39,40):
                self.assertEqual([w[x,y,z] for y in range(2)],["air"]*2)
        for pos,b in w.items():
            if b.endswith("_carpet"):
                w[pos] = "air"
            elif b in ("stone_brick_wall","dark_oak_fence_gate","iron_bars"):
                w[pos] = "oak_fence"
        # Include the sides and rear so the canal cannot mask an opening.
        entry = (0,-1,3)
        closed = reachable(w,entry)
        self.assertIn((0,-1,89),closed)
        self.assertNotIn((0,-1,43),closed)
        w[0,0,38] = "air"
        walk = reachable(w,entry)
        for side in (-1,1):
            for x in range(4,8):
                for z in range(44,62):
                    self.assertIn((side*x,-1,z),walk)
            for x in range(18,21):
                for i in range(10):
                    step = (side*x,i,48+i)
                    self.assertEqual(w[step],"stone_brick_stairs")
                    self.assertIn(step,walk)
            for z in (39,83):
                x = side*24
                self.assertIn((x,-1,z),walk)
                self.assertIn((x,9,z-1),walk)
                for y in range(10,17):
                    self.assertEqual(w[x,y,z],"ladder")
                    self.assertEqual(w[x,y,z+1],"spruce_log")
                self.assertEqual(w[x,17,z],"air")
                self.assertEqual(w[x,18,z],"air")
                self.assertEqual(w[x,16,z-1],"air")
                self.assertIn((x-1,9,z-4),walk)
            self.assertIn((24*side,9,59),walk)
            for x in range(25,31):
                self.assertEqual(w[side*x,11,59],"air")
        for z in (39,83):
            self.assertIn((0,9,z),walk)
        for x in range(-2,3):
            for z in range(60,73):
                self.assertIn((x,-1,z),walk)

    def test_castle_windows_and_stores(self):
        w = blocks("castle")
        for (x,y,z),b in w.items():
            if b == "glass":
                self.assertTrue(any(all(w[x+s*a,y,z+s*d]=="air" for s in (-1,1))
                                    for a,d in ((1,0),(0,1))), (x,y,z))
            if b == "chest":
                self.assertEqual(w[x,y+1,z],"air")
        commands,checks = castle.plans()["raise"]
        for x,y,z,b in checks:
            self.assertEqual(w[x,y,z],b)
        for x in (-24,24):
            slots = [c.split() for c in commands if c.startswith(f"replaceitem block ~{x} ~0 ~36 ")]
            self.assertEqual(len({s[6] for s in slots}),7)
            self.assertTrue({"minecraft:"+id for id in ("bow","arrow","shield","stone_sword","bread","torch")}
                            <= {s[7] for s in slots})

    def test_castle_rotation(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            lines = phased_lines(pack,"castle")
        for yaw,gate,rise in [(0,"south",2),(90,"west",1),(180,"north",3),(-90,"east",0)]:
            selected = lines[yaw]
            self.assertEqual([c.split()[-1] for c in selected if "dark_oak_fence_gate" in c],
                             [f'["minecraft:cardinal_direction"="{gate}"]'])
            slopes = [int(c.split("=")[1][0]) for c in selected
                      if "stone_brick_stairs" in c and "false" in c]
            self.assertEqual(slopes,[rise]*21)

    def test_bridge_crossing(self):
        w = blocks("bridge")
        # Sample each tread at the higher edge. Both landings meet the bank.
        for x in range(3,28):
            i = min(x-3,27-x)
            h = min(4,i)
            for z in range(4,7):
                tread = "spruce_stairs" if 1<=i<=4 else "spruce_planks"
                self.assertEqual(w[x,h-1,z],tread)
                for y in range(h,h+3):
                    self.assertEqual(w[x,y,z],"air")
            for z in (3,7):
                guard = ("chiseled_stone_bricks" if i in (0,7) else
                         "stone_brick_wall" if i<4 else "spruce_fence")
                self.assertEqual(w[x,h,z],guard)
            if i in (0,7):
                for z in range(3,8):
                    for y in range(-5,h):
                        self.assertNotEqual(w[x,y,z],"air")
            if i>=9:
                for z in range(2,9):
                    for y in range(-5,1):
                        self.assertNotIn((x,y,z),w)
        for x,h in ((3,0),(10,4),(20,4),(27,0)):
            bracket = x+1 if x<15 else x-1
            for a,z in ((x,4),(x,6),(bracket,3),(bracket,7)):
                self.assertEqual(w[a,h+3,z],"lantern")
                self.assertEqual(w[a,h+4,z],"spruce_planks")
            for z in (3,7):
                for y in range(h+1,h+5):
                    self.assertEqual(w[x,y,z],"oak_log")

    def test_colosseum_routes_and_gates(self):
        w = blocks("arena")
        for pos, block in w.items():
            if block in ("dark_oak_fence_gate", "stone_brick_wall", "iron_bars"):
                w[pos] = "oak_fence"  # impassable in the walking model
        entry = (0,-1,3)
        public = reachable(w,entry)
        for pos in [(0,-1,71),(0,8,54),(0,-1,37),(0,13,60)]:
            self.assertIn(pos, public)
        self.assertIn((0,3,37), public)
        for side,end in product((-1,1), repeat=2):
            for x in range(7,10):
                for i in range(10):
                    step = (side*x,4+i,37+end*(14+i))
                    self.assertEqual(w[step],"sandstone_stairs")
                    self.assertIn(step,public)
                # Isolate the fighter gates by closing the new spectator routes.
                w[side*x,4,37+end*14] = "oak_fence"
            self.assertEqual(w[side*11,4,37+end*14],"stone_bricks")
        self.assertNotIn((0,3,37), reachable(w,entry))
        for side in (-1,1):
            for end in (-1,1):
                for x,y,z in [(14,13,26),(8,6,16),(16,-1,7),(17,-1,14)]:
                    self.assertIn((side*x,y,37+end*z),public)
            self.assertIn((side*22,3,37),public)
            gate = (side*21,4,37)
            self.assertEqual(w[gate],"oak_fence")
            w[gate] = "air"
            ring = reachable(w,(0,3,37))
            self.assertIn(entry,ring)
            self.assertIn((0,5,23),ring)
            w[gate] = "oak_fence"
        for x,y,z in product(range(-16,17),range(4,10),range(27,48)):
            self.assertEqual(w[x,y,z],"air")

    def test_colosseum_gate_rotation(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            by_yaw = phased_lines(pack,"arena")
        for yaw, direction in [(0,"east"),(90,"south"),(180,"west"),(-90,"north")]:
            gates = [line for line in by_yaw[yaw] if "dark_oak_fence_gate" in line]
            self.assertEqual(len(gates),10)
            for gate in [g for g in gates if g.split()[2] == "~4"]:
                self.assertIn(f'["minecraft:cardinal_direction"="{direction}"]',gate)

    def test_bounds_and_command_limits(self):
        for name, bounds in BOUNDS.items():
            with self.subTest(name=name):
                actual = tuple((min(axis), max(axis)) for axis in zip(*blocks(name)))
                self.assertEqual(actual, bounds)

    def test_tower_rooms_and_setbacks(self):
        w = blocks("skyscraper")
        for y, left, front in [(1, 4, 5), (19, 5, 6), (37, 6, 7)]:
            for x in (left, 26-left):
                self.assertEqual(w[x, y, 11], "light_blue_stained_glass")
            self.assertEqual(w[13, y+6, front], "light_blue_stained_glass")
            self.assertEqual(w[left, y, front], "smooth_quartz")
            self.assertEqual(w[left+1, y, front-1], "sea_lantern")
        self.assertEqual(w[20, 55, 10], "smooth_quartz")
        self.assertEqual(w[20, 53, 11], "sea_lantern")
        for pos, material in {
            (8, 0, 9): "spruce_planks", (18, 0, 7): "dark_oak_stairs",
            (7, 6, 18): "crafting_table", (8, 12, 10): "polished_blackstone",
            (6, 19, 12): "bookshelf", (8, 24, 8): "polished_blackstone",
            (10, 33, 11): "gold_block", (8, 36, 10): "blue_carpet",
            (8, 42, 10): "red_carpet", (14, 42, 8): "polished_blackstone",
            (15, 42, 19): "dark_oak_stairs", (7, 48, 19): "dark_oak_stairs",
        }.items():
            self.assertEqual(w[pos], material)

    def test_tower_dry_route(self):
        w = blocks("skyscraper")
        # No assistance from the lift, furniture, pool or glass railings.
        walk = reachable(w, (13, -1, 3))
        for z in range(3, 12):
            self.assertIn((13, -1, z), walk)
        for h in range(0, 48, 6):
            self.assertIn((12, h-1, 11), walk)
            self.assertIn((14, h-1, 11), walk)
            self.assertIn((17, h+5, 11), walk)
            for x in range(14, 19):
                self.assertIn((x, h+2, 15), walk)
            for x, i in product((14, 15, 17, 18), range(3)):
                y = h+i if x < 16 else h+5-i
                z = 12+i
                self.assertIn((x, y, z), walk)
                self.assertEqual(w[x, y, z], "spruce_stairs")
                self.assertTrue(all(w[x, y+j, z] == "air" for j in (1, 2, 3)))
            for x, z in product((13, 19), range(12, 18)):
                self.assertEqual(w[x, h, z], "glass")
            self.assertEqual(w[16, h, 12], "smooth_quartz")
        for pos in [(10, 41, 10), (12, 41, 17), (9, 47, 15), (10, 47, 13),
                    (7, 47, 18), (18, 47, 7), (9, -2, 13), (9, -3, 14)]:
            self.assertIn(pos, walk)
        for x, z in product(range(5, 22), range(6, 22)):
            if x in (5, 21) or z in (6, 21):
                self.assertTrue(all(w[x, y, z] == "glass" for y in range(48, 51)))
        for x in range(14, 19):
            self.assertEqual(w[x, 48, 17], "glass")
            if x <= 16:
                self.assertEqual(w[x, 48, 12], "glass")

    def test_tower_water_and_lift_entry(self):
        w = blocks("skyscraper")
        pool = set(product(range(7, 12), [47], range(9, 13)))
        column = {(9, y, 16) for y in range(-2, 48)}
        self.assertEqual({p for p, b in w.items() if b == "water"}, pool | column)
        for x, y, z in pool:
            self.assertIn(w[x, y-1, z], {"prismarine", "sea_lantern"})
            self.assertEqual(w[x, y+1, z], "air")
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                self.assertIn(w[x+dx, y, z+dz], {"water", "oak_planks", "sea_lantern", "smooth_quartz"})
        self.assertEqual(w[9, -3, 16], "soul_sand")
        for _, y, _ in column:
            for x, z in ((8, 16), (10, 16), (9, 17)):
                self.assertEqual(w[x, y, z], "glass")
            if y < 0:
                self.assertEqual(w[9, y, 15], "wall_sign")
                self.assertEqual(w[8, y, 15], "smooth_quartz")
            else:
                self.assertEqual(w[9, y, 15], "glass" if y < 47 else "emerald_block")
        for y in (48, 49):
            self.assertEqual(w[9, y, 16], "air")
            self.assertEqual(w[9, y, 15], "air")
            for x, z in ((8, 16), (10, 16), (9, 17)):
                self.assertEqual(w[x, y, z], "glass")

    def test_tower_rotated_flights_and_signs(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            lines = pack.read("functions/skyscraper.mcfunction").decode().splitlines()
        for yaw, up, back, sign in [(0, 2, 3, 5), (90, 1, 0, 3),
                                    (180, 3, 2, 4), (-90, 0, 1, 2)]:
            selected = dispatch(lines, yaw)
            slopes = [int(re.search(r'weirdo_direction"=(\d)', line)[1])
                      for line in selected if "spruce_stairs" in line]
            self.assertEqual(slopes, ([up]*3 + [back]*3)*8)
            signs = [line.split()[-1] for line in selected if "wall_sign" in line]
            self.assertEqual(signs, [f'["facing_direction"={sign}]'])
            self.assertIn("soul_sand", selected[-2])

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
        w = blocks("treehouse")
        self.assertIn("azalea_leaves_flowered", w.values())
        self.assertGreater(sum(b == "azalea_leaves" for b in w.values()), 6000)
        for xs,zs in product((range(-28,-9),range(10,29)), (range(3,22),range(41,60))):
            quadrant = [w[x,y,z] for x,y,z in product(xs, range(6,49), zs)]
            self.assertGreater(quadrant.count("azalea_leaves"), 50)
            self.assertIn("oak_log", quadrant)

    def test_treehouse_vines_are_supported_and_placed_last(self):
        w = blocks("treehouse")
        vines = [(x,y,z) for (x,y,z),b in w.items() if b == "cave_vines_head_with_berries"]
        self.assertEqual(len(vines), 148)
        for x,y,z in vines:
            self.assertIn(w[x,y+1,z], {"azalea_leaves", "azalea_leaves_flowered", "oak_planks", "moss_block"})
        lines = treehouse.plans()["grow"][0]
        self.assertEqual([line for line in lines if treehouse.VINE in line], lines[-len(vines):])

    def test_treehouse_stairs_and_guards(self):
        w = blocks("treehouse")
        walk = reachable(w, (0,-1,3))
        for i in range(4):
            z = 35 if i%2 == 0 else 37
            for j in range(9):
                x,y = (j-4)*(1 if i%2 == 0 else -1), 9*i+j
                self.assertEqual(w[x,y,z], "spruce_stairs")
                self.assertIn((x,y,z), walk)
                for side in (-1,1):
                    self.assertIn(w[x,y+1,z+side], {"spruce_log","shroomlight","oak_fence","oak_planks"})
                self.assertTrue(all(w[x,y+k,z] == "air" for k in (1,2,3)))
        for dx,dz,h in [(-1,0,8),(1,0,17),(0,-1,26)]:
            for d in range(7,17):
                for u in (-1,0,1):
                    self.assertIn((dx*d-dz*u,h,30+dz*d+dx*u), walk)
                if d <= 14:
                    for u in (-2,2):
                        self.assertIn(w[dx*d-dz*u,h+1,30+dz*d+dx*u], {"oak_fence","spruce_log"})
            for d in range(9,13):
                for u in (-2,2):
                    x,z = dx*d-dz*u,30+dz*d+dx*u
                    self.assertEqual(w[x,h+1,z], "oak_fence")
                    for offset in (2,3):
                        self.assertEqual(w[x,h+offset,z], "air")
            for u,block in [(-2,"chest"),(2,"crafting_table")]:
                self.assertEqual(w[dx*23-dz*u,h+1,30+dz*23+dx*u],block)
                self.assertIn((dx*22-dz*u,h,30+dz*22+dx*u),walk)
        for x in range(-8,9):
            for z in (22,39):
                self.assertIn(w[x,36,z], {"oak_fence","spruce_log"})
        for z in range(22,40):
            for x in (-8,8):
                self.assertIn(w[x,36,z], {"oak_fence","spruce_log"})

    def test_treehouse_water(self):
        w = blocks("treehouse")
        walk = reachable(w,(0,-1,3))
        self.assertEqual(w[0,-1,31],"soul_sand")
        stops = (-1,8,17,26,35)
        for h in stops:
            self.assertIn((0,h,29),walk)
        for y in range(36,40):
            self.assertEqual(w[0,y,31],"air")
            self.assertEqual(w[0,y,30],"air")
        for y in range(36):
            self.assertEqual(w[0,y,31],"water")
            for x,z in [(-1,31),(1,31),(0,32)]:
                self.assertEqual(w[x,y,z],"glass")
            if any(h < y <= h+3 for h in stops):
                self.assertEqual(w[0,y,30],"wall_sign")
                self.assertEqual(w[-1,y,30],"shroomlight")
                self.assertEqual(w[0,y,29],"air")
            else:
                self.assertEqual(w[0,y,30],"emerald_block" if y==35 else "glass")
        self.assertEqual(w[11,35,20],"water")
        self.assertTrue(all(w[11,y,20]=="air" for y in range(35)))
        pond = {(x,z) for (x,y,z),b in w.items() if y==-1 and b=="water"}
        self.assertIn((11,20),pond)
        self.assertGreater(len(pond),30)
        for x,z in pond:
            self.assertEqual(w[x,-2,z],"mossy_cobblestone")
        for (x,y,z),b in w.items():
            if b=="water":
                for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                    self.assertNotEqual(w[x+dx,y,z+dz],"air")

    def test_treehouse_rotations(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            lines = phased_lines(pack, "treehouse")
        for yaw, east, west, sign in [(0,0,1,5),(90,2,3,3),(180,1,0,4),(-90,3,2,2)]:
            selected = dispatch(lines, yaw)
            dx,dz = {0:(0,1),90:(-1,0),180:(0,-1),-90:(1,0)}[yaw]
            x,z = 20*dx+11*dz,20*dz-11*dx
            source = selected.index(f"setblock ~{x} ~35 ~{z} minecraft:water")
            self.assertEqual(selected[source-1], f"setblock ~{x} ~34 ~{z} minecraft:stone")
            self.assertEqual(selected[source+1], f"setblock ~{x} ~34 ~{z} minecraft:air")
            slopes = [int(re.search(r'weirdo_direction"=([0-3])', line)[1])
                      for line in selected if "spruce_stairs" in line]
            self.assertEqual(slopes[-36:], ([east]*9+[west]*9)*2)
            self.assertEqual([cmd.split()[-1] for cmd in selected if ":wall_sign " in cmd],
                             [f'["facing_direction"={sign}]']*4)
            axes = "".join(re.search(r'pillar_axis"="([xz])"', line)[1]
                           for line in selected if "pillar_axis" in line)
            if yaw == 0:
                original = axes
                self.assertEqual(set(original), {"x", "z"})
            expected = original.translate(str.maketrans("xz", "zx")) if abs(yaw) == 90 else original
            self.assertEqual(axes, expected)

    def test_access_routes(self):
        routes = {
            "pyramid": ((34, 0, 3), [(34, 6, 11), (34, 0, 22), (46, 10, 41),
                                      (46, 10, 47), (34, 10, 47)]),
            "treehouse": ((0,-1,3), [(-19,8,31),(19,17,31),(1,26,11),(0,35,23)]),
        }
        for name, (start, destinations) in routes.items():
            with self.subTest(name=name):
                world = blocks(name)
                visited = reachable(world, start)
                for pos in destinations:
                    self.assertIn(pos, visited, f"{name} cannot reach {pos}")


    def test_cottage_supplies_rotate_with_storage(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            lines = pack.read("functions/house.mcfunction").decode().splitlines()
        for yaw, dx, dz in ((0,0,1),(90,-1,0),(180,0,-1),(-90,1,0)):
            selected = dispatch(lines, yaw)
            world = blocks("house", source="\n".join(selected))
            stock = {}
            for line in selected:
                if not line.startswith("replaceitem "):
                    continue
                args = line.split()
                x,y,z = (int(v[1:] or 0) for v in args[2:5])
                key = (x*dz-z*dx,y,x*dx+z*dz,int(args[6]))
                self.assertNotIn(key,stock)
                stock[key] = args[7:]
            self.assertEqual(len({k[:3] for k in stock}),
                             sum(b in ("barrel","chest") for b in world.values()))
            if yaw == 0:
                reference = stock
            self.assertEqual(stock,reference)

    def test_public_house_rooms(self):
        house = blocks("house")
        w = {(x-10,y,z-16): block for (x,y,z),block in house.items()}
        self.assertNotIn("sea_lantern",w.values())
        pots = sum(line.startswith("structure load squiggle:pot_") for line in cottage.generate())
        self.assertEqual(list(w.values()).count("flower_pot"), pots)
        for x in range(3,6):
            self.assertEqual(w[x,0,19],"campfire")
            self.assertEqual(w[x,0,18],"iron_bars")
            self.assertEqual(w[x,0,20],"brick_block")
        for x,z in product(range(7,13),range(6,12)):
            self.assertEqual(w[x,0,z],"air")
        for x,y,z in ((7,0,5),(1,6,3),(14,6,6)):
            for dx,dy in product(range(2),repeat=2):
                self.assertEqual(w[x+dx,y+dy,z],"spruce_door")
        self.assertEqual(w[-1,1,21],"air")
        self.assertEqual(w[11,0,2],"water")
        for x,z in [(10,2),(12,2),(10,3),(11,3),(12,3)]:
            self.assertEqual(w[x,0,z],"farmland")
            self.assertIn(w[x,1,z],("wheat","carrots"))
        for x in (9,11,13):
            self.assertEqual(w[x,0,21],"dark_oak_stairs")
            self.assertEqual(w[x,0,20],"green_carpet")
            self.assertEqual(w[x,1,20],"air")
        for x in range(10,13):
            self.assertEqual(w[x,0,19],"spruce_slab")
        for x in (9,12):
            self.assertEqual(w[x,2,12],"lantern")
            self.assertEqual(w[x,2,13],"dark_oak_fence")
        for x,z in product((-2,-1,0),range(7,15)):
            self.assertTrue(all(w[x,y,z]=="air" for y in range(4)))
        for x,z in product((8,13),range(11,18)):
            self.assertEqual(w[x,6,z],"spruce_fence")
        self.assertEqual(w[7,5,9],"spruce_planks")
        for x,y,z in ((6,4,3),(9,4,3),(1,2,17),(7,2,17)):
            self.assertEqual(w[x,y,z],"lantern")
            self.assertIn(w[x,y+1,z],("oak_log","dark_oak_planks"))
        # Treat rugs as walkable and the landing rail as impassable.
        walk = reachable({p:"air" if b=="spruce_door" or b.endswith("_carpet") else "oak_fence" if b.endswith("_fence") else b for p,b in w.items()}, (7,-1,0))
        for x,block in [(0,"furnace"),(1,"crafting_table"),(-1,"chest")]:
            self.assertEqual(w[x,0,21],block)
            self.assertIn((x,-1,20),walk)
        for i in range(6):
            self.assertIn((19,i,i-4),walk)
        for x in (10,11):
            for i in range(6):
                self.assertIn((x,i,12+i),walk)
                # Moving uphill needs clearance above the trailing edge too.
                self.assertEqual(w[x,i+3,12+i],"air")
            self.assertIn((x,5,18),walk)
        for pos in [(1,5,1),(13,5,4),(19,5,2),(14,5,8),(4,5,8),(5,5,8),(11,5,18),(14,5,6),(7,-1,13),(4,-1,16)]:
            self.assertIn(pos,walk)

    def test_lantern_hollow(self):
        w = blocks("village")
        # From each viewing direction the hour hand must point left.
        for x,z,dx,dz in ((0,60,0,1),(0,79,0,-1),(-9,69,1,0),(9,69,-1,0)):
            for d in (1,2):
                self.assertEqual(w[x+d*dz,28,z-d*dx], "black_concrete")
                self.assertEqual(w[x-d*dz,28,z+d*dx], "ochre_froglight")
                self.assertEqual(w[x,28+d,z], "black_concrete")
        # Only doors and rugs become passable. No jumping onto furniture.
        clear = {"air","spruce_door"}
        def passable(x,y,z):
            b = w.get((x,y,z))
            return b in clear or (b and b.endswith("_carpet"))
        floors = {"gravel","grass_block","andesite","polished_andesite","stone_bricks",
                  "spruce_planks","oak_planks","spruce_stairs"}
        todo = [(0,-1,3)]
        visited = set()
        while todo:
            x,y,z = todo.pop()
            if (x,y,z) in visited:
                continue
            visited.add((x,y,z))
            for a,c in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                for h in (y-1,y,y+1):
                    b = w.get((a,h,c))
                    if b not in floors or (h>y and b!="spruce_stairs") or (h<y and w[x,y,z]!="spruce_stairs"):
                        continue
                    if all(passable(a,j,c) for j in range(h+1,max(h,y)+3)):
                        todo.append((a,h,c))
        for pos in [(0,17,60),(-26,7,42),(-30,7,50),(-30,7,59),(-26,-1,52),
                    (-24,-1,21),(24,-1,25),(27,-1,49),(25,-1,76),(36,-1,76),(-25,-1,76)]:
            self.assertTrue(pos in visited, f"Blocked route to {pos}")
        for x,z,h in [(-26,50,6),(24,24,6),(27,48,5),(-24,20,5),(25,75,5),(35,76,4)]:
            for a,c in product(range(x-1,x+2),range(z-1,z+2)):
                self.assertTrue(all(passable(a,j,c) for j in range(h)),(a,c))
        for x in range(-2,3):
            for z in range(3,27):
                self.assertTrue(all(passable(x,y,z) for y in range(4)),(x,z))
        for crop in ("wheat","carrots"):
            self.assertEqual(list(w.values()).count(crop),32)
        for block in ("smithing_table","blast_furnace","smoker","lectern","composter"):
            self.assertIn(block,w.values())

    def test_bed_pairs_and_access(self):
        # Left pillow in each template, including all four cottage offsets.
        rooms = {
            "house": [(14, 6, 22)],
            "castle": [(-26,0,85),(22,0,85)],
            "village": [(-34,8,47),(-34,8,56),(-30,0,16),(18,0,80),(29,0,80)],
            "skyscraper": [(8, 36, 8), (8, 42, 8)],
            "treehouse": [(-21,9,29),(19,18,29),(-1,27,9)],
        }
        vectors = [(0, 1), (-1, 0), (0, -1), (1, 0)]
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            for name, pillows in rooms.items():
                lines = pack.read(f"functions/{name}.mcfunction").decode().splitlines()
                if name in ("treehouse", "arena", "village", "castle"):
                    lines = phased_lines(pack, name)
                source = blocks(name)
                for x, y, z in pillows:
                    for side in (0, 1):
                        self.assertEqual(source[x+side, y, z], "bed")
                for yaw, turn in [(0, 0), (90, 1), (180, 2), (-90, 3)]:
                    with self.subTest(name=name, yaw=yaw):
                        selected = dispatch(lines, yaw)
                        world = blocks(name, source="\n".join(selected))
                        dx, dz = vectors[turn]
                        if name in ("house","village"):
                            doors = [line for line in selected if "squiggle:door_" in line]
                            self.assertEqual(len(doors),6 if name=="house" else 14)
                            self.assertTrue(all(line.endswith(f" {90*turn}_degrees") for line in doors))
                            world = {p:"air" if b=="spruce_door" else b for p,b in world.items()}
                        if name=="castle":
                            world = {p:"air" if b in ("dark_oak_fence_gate","red_carpet") else b for p,b in world.items()}
                        if name=="village":
                            world = {p:"air" if b.endswith("_carpet") else b for p,b in world.items()}
                        walk = reachable(world, (3*dx, -1, 3*dz))
                        beds = {}
                        loads = [line for line in selected if line.startswith("structure load squiggle:beds_")]
                        self.assertEqual(len(loads), len(pillows))
                        for line in (cmd for raw in selected for cmd in expand_beds(raw)):
                            if "minecraft:bed " in line:
                                parts = line.split()
                                pos = tuple(int(v[1:] or 0) for v in parts[1:4])
                                self.assertNotIn(pos, beds)
                                state = BED_STATE.fullmatch(parts[-1])
                                beds[pos] = (int(state[1]), state[2] == "true")
                        self.assertEqual(len(beds), 4*len(pillows))
                        facing = (turn + 2) % 4
                        fx, fz = vectors[facing]
                        for (x, y, z), (direction, head) in beds.items():
                            self.assertEqual(direction, facing)
                            self.assertEqual(world[x, y, z], "bed")
                            self.assertIn(world[x, y-1, z], {"spruce_planks", "oak_planks", "smooth_stone", "sea_lantern"})
                            for h in (1, 2):
                                self.assertEqual(world[x, y+h, z], "air")
                            if head:
                                continue
                            self.assertEqual(beds[x+fx, y, z+fz], (direction, True))
                            self.assertTrue(any((x+a, y-1, z+b) in walk for a, b in vectors))

    def test_rotated_cottage_states(self):
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            lines = pack.read("functions/house.mcfunction").decode().splitlines()
            for yaw, rise, left, right, seat, hearth in [
                (0, 2, 0, 1, 3, "north"), (90, 1, 2, 3, 0, "east"),
                (180, 3, 1, 0, 2, "south"), (-90, 0, 3, 2, 1, "west"),
            ]:
                chosen = dispatch(lines, yaw)
                stairs = [int(re.search(r'weirdo_direction"=(\d)', line)[1])
                          for line in chosen if "_stairs " in line]
                expected = [[left,right,rise,seat][int(re.search(r'weirdo_direction"=(\d)', line)[1])] for line in cottage.generate() if "_stairs " in line]
                self.assertEqual(stairs, expected)
                for block in ("chest", "furnace"):
                    self.assertEqual([line.split()[-1] for line in chosen if f":{block} " in line],
                                     [f'["minecraft:cardinal_direction"="{hearth}"]'])
    def test_readme_clearances(self):
        root = FUNCTIONS.parents[1]
        readme = (root / "README.md").read_text(encoding="utf-8")
        with ZipFile(root / "downloads/SquiggleBuilds.mcpack") as pack:
            for name in BOUNDS:
                with self.subTest(name=name):
                    lines = pack.read(f"functions/{name}.mcfunction").decode().splitlines()
                    if name in ("treehouse", "arena", "village", "castle"):
                        lines = phased_lines(pack, name)
                    if name == "pyramid":
                        lines = pyramid_lines(pack)
                    world = blocks(name, source="\n".join(dispatch(lines, 0)))
                    # Facing south, positive X is left. README uses positive right.
                    axes = zip(*((-x, y, z) for x, y, z in world))
                    bounds = [(min(axis), max(axis)) for axis in axes]
                    size = " × ".join(str(high-low+1) for low, high in bounds)
                    offsets = " | ".join(f"{low}…{high}" for low, high in bounds).replace("-", "−")
                    self.assertIn(f"| `/function {name}` | {size} | {offsets} |", readme)

    def test_facing_placements(self):
        # Expected near-edge centreline in template coordinates, independently
        # of the packager. Each heading must map every block, including air.
        entrances = dict(castle=0, pyramid=34, skyscraper=13,
                         treehouse=0, arena=0, village=0, house=17)
        with ZipFile(FUNCTIONS.parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
            for name in BOUNDS:
                source = blocks(name)
                lines = pack.read(f"functions/{name}.mcfunction").decode().splitlines()
                if name in ("treehouse", "arena", "village", "castle"):
                    lines = phased_lines(pack, name)
                if name == "pyramid":
                    lines = pyramid_lines(pack)
                for yaw, dx, dz in [(0, 0, 1), (90, -1, 0), (-90, 1, 0), (180, 0, -1)]:
                    with self.subTest(name=name, yaw=yaw):
                        selected = dispatch(lines, yaw)
                        if name == "treehouse":
                            self.assertEqual(len(selected), len(treehouse.plans()["grow"][0]))
                        elif name == "castle":
                            self.assertEqual(len(selected),len(castle.plans()["raise"][0]))
                        elif name == "village":
                            self.assertEqual(len(selected),sum(len(cmds) for cmds,_ in village.plans().values()))
                        elif name == "arena":
                            self.assertEqual(len(selected), len(arena.plans()["raise"][0]))
                        elif name == "pyramid":
                            self.assertEqual(len(selected), len(pyramid.generate()))
                        else:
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
                            uphill = [(1,0),(-1,0),(0,1),(0,-1)].index((dx,dz))
                            steps = [int(line.split("=")[1][0]) for line in selected
                                     if "spruce_stairs " in line]
                            self.assertEqual(steps,[uphill]*4+[uphill^1]*4)
                        elif name in ("house", "castle", "skyscraper"):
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


def replay_phase(lines, name, phase, heading, dx, dz, plan):
    """Check the packaged dispatch and return the placements in local coordinates."""
    commands, checks = plan
    tag = f"sq_{name}_{phase}_{heading}"
    assert f"tag=!{tag}" in lines[0]
    guard = f"execute if entity @s[type=player,tag={tag}]"
    selected = [line for line in lines if line.startswith(guard)]
    ack = selected.pop()
    assert len(selected) == len(commands)
    assert ack.endswith("run tag @s remove " + tag)
    selected = [line.removeprefix(guard + " run ") for line in selected]
    placed = blocks(name, source="\n".join(selected))
    local = {(x*dz-z*dx,y,x*dx+z*dz): b for (x,y,z),b in placed.items()}
    for x,y,z,block in checks:
        assert f" if block ~{dx*z+dz*x} ~{y} ~{dz*z-dx*x} minecraft:{block} " in ack
    return selected, local


def phased_lines(pack, name):
    if name in ("village","castle"):
        lines = pack.read(f"functions/{name}.mcfunction").decode().splitlines()
        plans = castle.plans() if name=="castle" else village.plans()
        assert len(lines) == 1+4*sum(len(cmds)+1 for cmds,_ in plans.values()) < 10000
        result = {}
        for yaw,heading,dx,dz in [(0,"south",0,1),(90,"west",-1,0),(180,"north",0,-1),(-90,"east",1,0)]:
            result[yaw] = []
            for phase,plan in plans.items():
                selected,_ = replay_phase(lines,name,phase,heading,dx,dz,plan)
                result[yaw].extend(selected)
        return result
    phase = "grow" if name == "treehouse" else "raise"
    header,*body = pack.read(f"functions/{name}.mcfunction").decode().splitlines()
    assert header.endswith(f"run scriptevent squiggle:{name} start")
    assert len(body) < 10000
    result = {}
    for yaw, heading in [(0,"south"),(90,"west"),(180,"north"),(-90,"east")]:
        tag = f"sq_{name}_{phase}_" + heading
        assert "tag=!" + tag in header
        guard = f"execute if entity @s[type=player,tag={tag}]"
        lines = [line for line in body if line.startswith(guard)]
        ack = lines.pop()
        assert ack.endswith("run tag @s remove "+tag)
        result[yaw] = [line.removeprefix(guard+" run ") for line in lines]
        w = blocks(name,source="\n".join(result[yaw]))
        checks = re.findall(r"if block ~(-?\d+) ~(-?\d+) ~(-?\d+) minecraft:(\w+)",ack)
        assert len(checks) >= (11 if name == "treehouse" else 4)
        for x,y,z,b in checks:
            assert w[int(x),int(y),int(z)] == b
    assert sum(map(len,result.values()))+4 == len(body)
    return result


def pyramid_lines(pack):
    headings = {}
    combined = pack.read("functions/pyramid.mcfunction").decode().splitlines()[1:]
    for yaw, heading in [(0, "south"), (90, "west"), (-90, "east"), (180, "north")]:
        tag = "sq_pyramid_" + heading
        lines = [line for line in combined if f"tag={tag}]" in line]
        confirmation = lines.pop()
        assert confirmation.startswith(f"execute if entity @s[type=player,tag={tag}] if block ")
        assert confirmation.endswith(f" run tag @s remove {tag}")
        checks = re.findall(r"if block ~(-?\d+) ~(-?\d+) ~(-?\d+) minecraft:(\w+)", confirmation)
        dx, dz = {0: (0, 1), 90: (-1, 0), -90: (1, 0), 180: (0, -1)}[yaw]
        expected = {(dx*36, 10, dz*36, "beacon")}
        expected.update((dx*f+dz*s, -1, dz*f-dx*s, "sandstone")
                        for s in (-30, 30) for f in (3, 63))
        assert {(int(x), int(y), int(z), b) for x, y, z, b in checks} == expected
        guard = f"execute if entity @s[type=player,tag={tag}] run "
        assert all(line.startswith(guard) for line in lines)
        headings[yaw] = [line[len(guard):] for line in lines]
    return headings


def dispatch(lines, yaw):
    """Model the packaged commands for a heading."""
    if isinstance(lines, dict):
        return lines[yaw]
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
