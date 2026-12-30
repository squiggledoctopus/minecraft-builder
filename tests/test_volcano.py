"""Replay the shipped phases and check the full walking loop in local coordinates."""
import json
import unittest
from math import floor
from zipfile import ZipFile

import volcano
from build_pack import COMPASS, DOWNLOAD, VECTORS
from test_structures import replay_phase


class SleepingGiant(unittest.TestCase):
    def test_loop_and_containment(self):
        plan = volcano.plans()["wake"]
        with ZipFile(DOWNLOAD) as pack:
            lines = pack.read("functions/volcano.mcfunction").decode().splitlines()
            script = pack.read("scripts/volcanoPaths.js").decode()
            paths = json.loads(script.removeprefix("export const channels = ").strip().removesuffix(";"))
        for heading, (dx, dz) in zip(COMPASS, VECTORS):
            with self.subTest(heading=heading):
                selected, w = replay_phase(lines, "volcano", "wake", heading, dx, dz, plan)
                for x,y,z,block in plan[1]:
                    self.assertEqual(w[x,y,z], block)
                for axis, bounds in zip(zip(*w), [(-40,40),(-1,49),(3,83)]):
                    self.assertEqual((min(axis),max(axis)), bounds)
                self.walk(w)
                self.ride(w, selected, dx, dz)
                self.check_lava(w, paths)
                for line in plan[0]:
                    if "lantern" in line:
                        x,y,z = (int(t[1:]) for t in line.split()[1:4])
                        self.assertIn("lantern", w[x,y,z], line)
                        support = w[x,y+(1 if "hanging" in line else -1),z]
                        self.assertNotIn(support, ("air","stonecutter_block"), line)

    def walk(self, w):
        # The same path must work backwards without the lever or cart.
        path = [(0,max(-1,z-9),z) for z in range(3,12)]
        path += [(1,min(5,z-9),z) for z in range(11,22)]
        path += [(x,5,21) for x in range(0,-7,-1)]
        path += [(-6,5,z) for z in range(22,25)]
        path += [(x,min(5,max(2,3-x)),24) for x in range(-5,4)]
        path += [(3,2,z) for z in range(25,31)]
        path += [(x,2,30) for x in (2,1,0)]
        path += [(0,2,z) for z in range(31,38)]
        path += [(1,2,z) for z in range(37,40)]
        path += [(x,2,39) for x in range(2,7)]
        for x,y,z in path:
            self.assertNotIn(w[x,y,z], ("air","lava","magma"), (x,y,z))
            self.assertIn(w[x,y+1,z], ("air","rail"), (x,y,z))
            for h in (2,3):
                self.assertEqual(w[x,y+h,z], "air", (x,y,z,h))
        for a,b in zip(path,path[1:]):
            self.assertEqual(abs(a[0]-b[0])+abs(a[2]-b[2]),1)
            if a[1] != b[1]:
                high = max((a,b), key=lambda point: point[1])
                self.assertEqual(abs(a[1]-b[1]),1)
                self.assertEqual(w[high],"stone_brick_stairs", high)

    def ride(self, w, selected, dx, dz):
        # Decode the shipped states in world coordinates independently of rotate_state.
        rails = {}
        for line in selected:
            if 'rail_direction' in line:
                pos = tuple(int(s[1:] or 0) for s in line.split()[1:4])
                rails[pos] = int(line.split('=')[-1][0])
        route = list(volcano.track())
        self.assertEqual(len(route),len(rails))
        self.assertEqual(route[0],(7,3,42))
        self.assertEqual(route[-1],(-18,1,8))
        # The cart passes the vent on every side before the descent.
        ring = [(x,z) for x,y,z in route if y==46 and 34<=z<=58]
        self.assertTrue(all(x*x+(z-46)**2 <= 17**2 for x,z in ring))
        # Sample sightlines from seated eye height to a plume five blocks
        # above the track. A close ride inside a tunnel would fail this.
        def sees_plume(x,z):
            for i in range(60):
                t = i/60
                cell = (floor(x*(1-t)+.5), floor(47.25*(1-t)+51*t), floor(z*(1-t)+46*t+.5))
                if w.get(cell,"air") != "air":
                    return False
            return True

        self.assertGreaterEqual(sum(sees_plume(*point) for point in ring),80)
        self.assertEqual([point for point in ring if point in [(12,46),(0,34),(-12,46),(0,58)]],
                         [(12,46),(0,34),(-12,46),(0,58)])
        east,west,south,north = (1,0),(-1,0),(0,1),(0,-1)
        ends = [(north,south),(west,east),(west,east),(west,east),(north,south),
                (north,south),(south,east),(south,west),(north,west),(north,east)]
        for i,(x,y,z) in enumerate(route):
            code = rails[x*dz+z*dx,y,z*dz-x*dx]
            for a,b,c in route[max(0,i-1):i+2]:
                if (a,b,c)==(x,y,z):
                    continue
                delta = ((a-x)*dz+(c-z)*dx,(c-z)*dz-(a-x)*dx)
                self.assertIn(delta,ends[code],(i,code))
                if b>y:
                    self.assertEqual(b,y+1)
                    self.assertEqual(code,2+[east,west,north,south].index(delta))
            for h in range(1,4):
                self.assertEqual(w[x,y+h,z],"air")
            kind = "rail" if code>=6 or i==len(route)-7 else "golden_rail"
            self.assertEqual(w[x,y,z],kind)
            self.assertEqual(w[x,y-1,z],"redstone_block" if i<len(route)-7 and i%5==0 else volcano.DARK)

        # Walk from the shelter to the approach even over a void.
        for x in range(-13,1):
            self.assertNotIn(w.get((x,-1,6)),(None,"air"))
            for y in (0,1):
                self.assertEqual(w[x,y,6],"air")

        for x in range(-23,-17):
            for z in (7,9,10):
                self.assertNotEqual(w[x,-1,z],"air")
                for y in range(3):
                    self.assertEqual(w[x,y,z],"air")

    def check_lava(self, w, paths):
        # Replay the runtime data as well as the dry layout. No cell may
        # empty into a track cutting, the cave or an adjacent air pocket.
        self.assertEqual(len(paths),3)
        rock = {"blackstone","smooth_basalt","basalt","obsidian","deepslate","polished_basalt"}
        beds = {(x,z):y for path in paths for row in path for x,y,z in row}
        self.assertEqual(len(beds),sum(len(row) for path in paths for row in path))
        # Sample the dry cuts from the invocation point at eye level.
        def visible(x,y,z):
            for i in range(1,160):
                t = i/160
                point = floor(.5+x*t),floor(1.62+(y-1.12)*t),floor(.5+z*t)
                if point==(x,y,z):
                    return True
                if w.get(point,"air")!="air":
                    return False
            return False

        for path in paths[:2]:
            visible_rows = sum(any(visible(x,y+h,z) for x,y,z in row for h in range(3))
                               for row in path)
            self.assertGreaterEqual(visible_rows,14)
        for path in paths:
            self.assertGreaterEqual(len(path[-1]),5)
            for row,following in zip(path,path[1:]):
                self.assertIn(row[0][1]-following[0][1],(0,1,2))
                self.assertTrue(sum(abs(x-a)+abs(z-c)==1 for x,_,z in row for a,_,c in following)>=2)
        for (x,z),y in beds.items():
            self.assertIn(w[x,y-1,z],rock)
            for h in range(y,y+5):
                self.assertEqual(w[x,h,z],"air",(x,h,z))
            for a,c in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                if (a,c) not in beds:
                    for h in range(y,y+3):
                        self.assertIn(w[a,h,c],rock,(a,h,c))
        for y in range(4,41):
            self.assertEqual(w[0,y,46],"lava")
        for y in range(41,50):
            self.assertEqual(w[0,y,46],"air")
        for (x,y,z), block in w.items():
            if block == "lava":
                for i,j,k in [(0,-1,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1)]:
                    self.assertIn(w.get((x+i,y+j,z+k)), ("blackstone","glass","lava",
                        "basalt","smooth_basalt","polished_basalt","crying_obsidian","deepslate",
                        "shroomlight","red_glazed_terracotta"), (x,y,z))
