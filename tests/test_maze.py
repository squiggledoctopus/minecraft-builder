"""Walk the packaged geometry, counting water and closed doors as impassable."""
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess
import unittest
from zipfile import ZipFile

from bed_reader import decode
from test_structures import blocks, reachable

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "downloads/SquiggleBuilds.mcpack"
SIGNS = [(-1,-1), (1,-1), (-1,1), (1,1)]
GEMS = ["emerald_block", "amethyst_block", "diamond_block", "gold_block"]
DIRECTIONS = [("south",0,1), ("west",-1,0), ("north",0,-1), ("east",1,0)]


def expand(line, archive):
    if not line.startswith("structure load squiggle:gate_"):
        yield line
        return
    _, _, name, *coords = line.split()
    x, y, z = (int(v[1:] or 0) for v in coords)
    root = decode(archive.read("structures/" + name.replace(":", "/") + ".mcstructure"))
    width, height, depth = root["size"]
    assert width*depth == 2 and height == 2
    data = root["structure"]
    palette = data["palette"]["default"]["block_palette"]
    hinges = set()
    for i, index in enumerate(data["block_indices"][0]):
        dx, rem = divmod(i, 2*depth)
        dy, dz = divmod(rem, depth)
        state = palette[index]["states"]
        assert palette[index]["name"] == "minecraft:iron_door"
        assert state["upper_block_bit"] == dy and state["open_bit"] == 0
        assert state["minecraft:cardinal_direction"] == name.split("_")[-1]
        hinges.add(state["door_hinge_bit"])
        yield f"setblock ~{x+dx} ~{y+dy} ~{z+dz} minecraft:iron_door"
    assert hinges == {0, 1}


@lru_cache(maxsize=1)
def packaged():
    with ZipFile(PACK) as pack:
        header, *lines = pack.read("functions/maze.mcfunction").decode().splitlines()
        assert header.endswith("run scriptevent squiggle:maze start")
        assert len(lines) < 10000
        count = 0
        base = None
        for turn, (heading, dx, dz) in enumerate(DIRECTIONS):
            commands, checks = [], []
            for phase in ("walls", "plant"):
                tag = "sq_maze_" + phase + "_" + heading
                assert "tag=!" + tag in header
                guard = f"execute if entity @s[type=player,tag={tag}]"
                variant = [line for line in lines if line.startswith(guard)]
                count += len(variant)
                last = variant.pop()
                assert last.endswith("run tag @s remove " + tag)
                checks.extend(re.findall(r"if block ~(-?\d+) ~(-?\d+) ~(-?\d+) minecraft:(\w+)", last))
                for line in variant:
                    commands.extend(expand(line.removeprefix(guard + " run "), pack))
            facing = ["north", "east", "south", "west"][turn]
            text = "\n".join(commands)
            assert text.count("structure load squiggle:beds_"+facing) == 1
            assert text.count('lever_direction"="up_' + ("east_west" if dx else "north_south")) == 4
            assert text.count('weirdo_direction"=' + str([2,1,3,0][turn])) == 13
            assert sum("structure load squiggle:gate_" + facing in line for line in lines if
                       "tag=sq_maze_walls_" + heading + "]" in line) == 8
            world = blocks("maze", source=text)
            assert len(checks) >= 14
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
        import { generateMaze, passages } from './squiggle-builds/scripts/labyrinth.js';
        for (let seed=0; seed<128; seed++) {
            const layout = generateMaze(Math.imul(seed,0x9e3779b9));
            console.log(JSON.stringify([layout,passages(layout)]));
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
        w = packaged()
        bounds = [(min(axis),max(axis)) for axis in zip(*w)]
        self.assertEqual(bounds, [(-40,40),(-2,16),(3,83)])
        self.assertIn("| `/function maze` | 81 × 19 × 81 | −40…40 | −2…16 | 3…83 |", (ROOT/"README.md").read_text())
        for (sx,sz), gem, indicator in zip(SIGNS, GEMS, (-6,-3,3,6)):
            x,z = sx*31,43+sz*31
            self.assertEqual([w[x,h,z] for h in (-1,0,1)], [gem,"lodestone","lever"])
            self.assertEqual(w[x,1,z+1], gem)
            self.assertEqual(w[x,2,z+1], "redstone_lamp")
            self.assertEqual(w[indicator,1,50], gem)
            self.assertEqual(w[indicator,2,50], "redstone_lamp")
            self.assertEqual(w[sx*35,0,43+sz*26], "chest")
            for a, sensor in [(8,"daylight_detector"), (21,"daylight_detector_inverted")]:
                for i,(u,v) in enumerate(sorted(gap(sx,sz,a,a+6))):
                    if i in (0,3):
                        self.assertEqual(w[u,0,v], sensor)
                        self.assertTrue(all(w[u,h,v] in ("air","glass") for h in range(1,17)))
                    else:
                        self.assertEqual(w[u,0,v], "iron_door")
                        self.assertEqual(w[u,1,v], "iron_door")
                        self.assertNotIn(w[u,-1,v], ("air","water"))
                        for side in (-1,1):
                            self.assertEqual(w[u,0,v+side], "air")

    def test_every_physical_cut_and_dry_routes(self):
        w = packaged()
        floor = dry(w)
        all_edges = set()
        for seed, (layout,cuts) in enumerate(corpus()):
            opened = set()
            for index, (first, last) in enumerate(cuts):
                i,j = divmod(index,38)
                a,b = layout[i][j]
                all_edges.add((i,a,b))
                x,y,z = first
                u,v,t = last
                actual = {(s,f) for s in range(min(x,u),max(x,u)+1) for f in range(min(z,t),max(z,t)+1)}
                self.assertEqual((y,v), (0,4))
                self.assertEqual(actual, gap(*SIGNS[i],a,b))
                for s,f in actual:
                    self.assertTrue(all(w[s,h,f] != "air" for h in range(5)))
                    self.assertNotIn(w[s,-1,f], ("water","air"))
                opened.update(actual)
            path = walk(floor | opened, (0,3))
            self.assertNotIn((0,55), path)
            for sx,sz in SIGNS:
                for a in range(36):
                    cell = {(sx*(10+5*(a%6)+u),43+sz*(10+5*(a//6)+v)) for u in range(4) for v in range(4)}
                    self.assertTrue(path & cell, (seed,sx,sz,a))
                self.assertIn((sx*31,43+sz*31-1), path)
            self.assertIn((19,43), path)
            self.assertIn((0,49), path)
        self.assertEqual(len(all_edges), 4*58)

    def test_containment_and_final_ascent(self):
        w = packaged().copy()
        for (x,y,z), block in w.items():
            if block == "water":
                for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)):
                    self.assertNotIn(w.get((x+dx,y+dy,z+dz)), (None,"air"))
        self.assertEqual(w[0,5,51], "lodestone")
        self.assertNotIn((0,-1,55), reachable(w, (0,-1,3)))
        for x in range(-1,2):
            for y in range(5):
                self.assertEqual(w[x,y,51],"iron_block")
                w[x,y,51] = "air"
        path = reachable(w, (0,-1,3))
        self.assertIn((0,-1,56), path)
        self.assertIn((0,12,77), path)
        self.assertIn((0,-1,3), reachable(w, (0,12,77)))
