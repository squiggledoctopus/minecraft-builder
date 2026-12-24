"""Walk the packaged geometry, counting water and raised gates as impassable."""
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess
import unittest
from zipfile import ZipFile

from test_structures import blocks, reachable

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "downloads/SquiggleBuilds.mcpack"
SIGNS = [(-1,-1), (1,-1), (-1,1), (1,1)]
GEMS = ["emerald_block", "amethyst_block", "diamond_block", "gold_block"]
DIRECTIONS = [("south",0,1), ("west",-1,0), ("north",0,-1), ("east",1,0)]


@lru_cache(maxsize=4)
def packaged(pattern):
    with ZipFile(PACK) as pack:
        header, *lines = pack.read("functions/maze.mcfunction").decode().splitlines()
        assert header.endswith("run scriptevent squiggle:maze start")
        assert len(lines) < 10000
        count = 0
        base = None
        for turn, (heading, dx, dz) in enumerate(DIRECTIONS):
            commands, checks = [], []
            for phase in ("walls", "finish0", "finish1", "finish2", "finish3"):
                tag = "sq_maze_" + phase + "_" + heading
                assert "tag=!" + tag in header
                guard = f"execute if entity @s[type=player,tag={tag}]"
                variant = [line for line in lines if line.startswith(guard)]
                count += len(variant)
                last = variant.pop()
                assert last.endswith("run tag @s remove " + tag)
                if phase not in ("walls", f"finish{pattern}"):
                    continue
                checks.extend(re.findall(r"if block ~(-?\d+) ~(-?\d+) ~(-?\d+) minecraft:(\w+)", last))
                for line in variant:
                    commands.append(line.removeprefix(guard + " run "))
            facing = ["north", "east", "south", "west"][turn]
            text = "\n".join(commands)
            assert text.count("structure load squiggle:beds_"+facing) == 1
            assert text.count('lever_direction"="up_' + ("east_west" if dx else "north_south")) == 4
            assert text.count('weirdo_direction"=' + str([2,1,3,0][turn])) == 13
            assert text.count('sticky_piston ["facing_direction"=1]') == 16
            world = blocks("maze", source=text)
            assert len(checks) == 36
            for x,y,z,block in checks:
                assert world[int(x),int(y),int(z)] == block
            if base is None:
                base = world
            assert len(base) == len(world)
            for (x,y,z), block in base.items():
                assert world[dz*x+dx*z,y,dz*z-dx*x] == block
        assert count == len(lines)
        return base


def corpus():
    js = """
        import { caches, generateMaze, passages, shrineCell } from './squiggle-builds/scripts/labyrinth.js';
        for (let seed=0; seed<128; seed++) {
            const n = Math.imul(seed,0x9e3779b9) >>> 0;
            const layout = generateMaze(n);
            const targets = layout.map((_,i) => shrineCell(n,i));
            console.log(JSON.stringify([n%4, layout, passages(layout), targets, layout.map(caches)]));
        }
    """
    output = subprocess.check_output(["node","--input-type=module","-e",js], cwd=ROOT, text=True)
    return list(map(json.loads, output.splitlines()))


def walk(floor, start):
    todo = [start]
    seen = set()
    while todo:
        x,z = key = todo.pop()
        if key in seen or key not in floor:
            continue
        seen.add(key)
        todo.extend(((x+1,z),(x-1,z),(x,z+1),(x,z-1)))
    return seen


def dry(world):
    return {(x,z) for (x,y,z), block in world.items() if y == -1 and block not in ("air","water")
            and world[x,0,z] == world[x,1,z] == "air"}


def gap(sx, sz, a, b):
    x = 10 + a%6*5
    z = 10 + a//6*5
    return {(sx*(x+4 if b == a+1 else x+i), 43+sz*(z+i if b == a+1 else z+4)) for i in range(4)}


class LivingLabyrinth(unittest.TestCase):
    def test_bounds_shrines_and_solar_gates(self):
        w = packaged(0)
        bounds = [(min(axis),max(axis)) for axis in zip(*w)]
        self.assertEqual(bounds, [(-40,40),(-2,16),(3,83)])
        self.assertIn("| `/function maze` | 81 × 19 × 81 | −40…40 | −2…16 | 3…83 |", (ROOT/"README.md").read_text())
        for pattern in range(4):
            w = packaged(pattern)
            for i, ((sx,sz), gem, indicator) in enumerate(zip(SIGNS, GEMS, (-6,-3,3,6))):
                near = (pattern+i)%4 < 2
                x,z = sx*(21 if near else 31),43+sz*31
                self.assertEqual([w[x,h,z] for h in (-1,0,1)], [gem,"lodestone","lever"])
                self.assertEqual(w[x,0,z+1] == "chiseled_stone_bricks", near)
                self.assertEqual(w[x,1,z+1], gem)
                self.assertEqual(w[x,2,z+1], "redstone_lamp")
                self.assertEqual(w[indicator,1,50], gem)
                self.assertEqual(w[indicator,2,50], "redstone_lamp")
                self.assertEqual(w[sx*30,0,43+sz*26], "chest")

    def test_solar_gate_steps_and_headroom(self):
        w = packaged(0)
        day, night = "daylight_detector", "daylight_detector_inverted"
        for sx,sz in SIGNS:
            for a, panel, close, illuminate in [(8,"gold_block",night,day), (21,"amethyst_block",day,night)]:
                for i,(u,v) in enumerate(sorted(gap(sx,sz,a,a+6))):
                    self.assertEqual(w[u,-2,v], "stone_bricks")
                    if i in (0,3):
                        self.assertEqual(w[u,-1,v], close)
                        self.assertTrue(all(w[u,h,v] == "glass" for h in range(7)))
                        self.assertTrue(all(w[u,h,v] == "air" for h in range(7,17)))
                        for side in (-1,1):
                            self.assertEqual([w[u,h,v+side] for h in range(3)],
                                             ["stone_bricks", "stone_bricks", panel])
                        continue
                    self.assertEqual(w[u,-1,v], "sticky_piston")
                    self.assertEqual(w[u,0,v], panel)
                    self.assertTrue(all(w[u,h,v] == "air" for h in range(1,5)))
                    self.assertEqual(w[u,5,v], panel)
                    self.assertEqual(w[u,6,v], "redstone_lamp")
                    self.assertEqual(w[u,7,v], illuminate)
                    self.assertTrue(all(w[u,h,v] == "air" for h in range(8,17)))
                    for side in (-1,1):
                        self.assertEqual(w[u,0,v+side], "stone_brick_slab")
                        self.assertTrue(all(w[u,h,v+side] == "air" for h in range(1,4)))
                        self.assertTrue(all(w[u,h,v+2*side] == "air" for h in range(3)))

    def test_every_physical_cut_and_dry_routes(self):
        floors = [dry(packaged(i)) for i in range(4)]
        all_edges = set()
        for seed, (pattern,layout,cuts,targets,caches) in enumerate(corpus()):
            w, floor = packaged(pattern), floors[pattern]
            opened = set()
            for index, (first, last) in enumerate(cuts):
                i,j = divmod(index,38)
                a,b = layout[i][j]
                all_edges.add((i,a,b))
                x,y,z = first
                u,v,t = last
                actual = {(s,f) for s in range(min(x,u),max(x,u)+1) for f in range(min(z,t),max(z,t)+1)}
                self.assertEqual((y,v), (0,3))
                self.assertEqual(len(actual), 4 if i == 2 and a%6 == 5 else 3)
                self.assertLessEqual(actual, gap(*SIGNS[i],a,b))
                for s,f in gap(*SIGNS[i],a,b):
                    self.assertTrue(all(w[s,h,f] != "air" for h in range(5)))
                    self.assertNotIn(w[s,-1,f], ("water","air"))
                opened.update(actual)
            # No parallel crossing through either neighbouring wall.
            for sx,sz in SIGNS:
                for a in (8,21):
                    for j in (a-1,a,a+1):
                        self.assertFalse(gap(sx,sz,j,j+6) & (floor | opened))
            path = walk(floor | opened, (0,3))
            self.assertNotIn((0,55), path)
            for i,(sx,sz) in enumerate(SIGNS):
                for a in range(36):
                    cell = {(sx*(10+5*(a%6)+u),43+sz*(10+5*(a//6)+v)) for u in range(4) for v in range(4)}
                    self.assertTrue(path & cell, (seed,sx,sz,a))
                shrine = sx*(11+5*(targets[i]%6)), 43+sz*(11+5*(targets[i]//6))
                self.assertEqual(w[shrine[0],1,shrine[1]], "lever")
                self.assertIn((shrine[0],shrine[1]-1), path)
                for u,v in caches[i]:
                    self.assertEqual(w[sx*u,0,43+sz*v], "chest")
                    self.assertIn((sx*(u+1),43+sz*v), path)
                for u,v in ((21,19), (26,29)):
                    for side in (-1,1):
                        self.assertIn((sx*(u+1),43+sz*v+side*2), path)
            self.assertIn((19,43), path)
            self.assertIn((0,49), path)
        self.assertEqual(len(all_edges), 4*54)

    def test_containment_and_final_ascent(self):
        w = packaged(0).copy()
        for (x,y,z), block in w.items():
            if block == "water":
                for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)):
                    self.assertNotIn(w.get((x+dx,y+dy,z+dz)), (None,"air"))
        self.assertEqual(w[0,5,51], "lodestone")
        self.assertEqual(w[0,12,77], "lodestone")
        for i, gem in enumerate(GEMS):
            self.assertEqual(w[2*i-3,12,78], gem)
        for x in (-1,0,1):
            for z in (75,76):
                self.assertEqual(w[x,12,z], "chiseled_stone_bricks")
                self.assertEqual(w[x,13,z], "stone_pressure_plate")
                self.assertEqual(w[x,14,z], "air")
                # The walking model treats every solid block as full height.
                w[x,13,z] = "air"
        self.assertNotIn((0,-1,55), reachable(w, (0,-1,3)))
        for x in range(-1,2):
            for y in range(5):
                self.assertEqual(w[x,y,51],"iron_block")
                w[x,y,51] = "air"
        path = reachable(w, (0,-1,3))
        self.assertIn((0,-1,56), path)
        self.assertIn((0,12,77), path)
        self.assertIn((0,-1,3), reachable(w, (0,12,77)))
