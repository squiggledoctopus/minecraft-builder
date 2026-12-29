"""Replay the shipped phases and check the full walking loop in local coordinates."""
import unittest
from zipfile import ZipFile

import volcano
from build_pack import COMPASS, DOWNLOAD, VECTORS
from test_structures import replay_phase


class SleepingGiant(unittest.TestCase):
    def test_loop_and_containment(self):
        plan = volcano.plans()["wake"]
        with ZipFile(DOWNLOAD) as pack:
            lines = pack.read("functions/volcano.mcfunction").decode().splitlines()
        for heading, (dx, dz) in zip(COMPASS, VECTORS):
            with self.subTest(heading=heading):
                _, w = replay_phase(lines, "volcano", "wake", heading, dx, dz, plan)
                for x,y,z,block in plan[1]:
                    self.assertEqual(w[x,y,z], block)
                for axis, bounds in zip(zip(*w), [(-40,40),(-1,49),(3,83)]):
                    self.assertEqual((min(axis),max(axis)), bounds)
                self.walk(w)
                self.check_lava(w)
                for line in plan[0]:
                    if "lantern" in line:
                        x,y,z = (int(t[1:]) for t in line.split()[1:4])
                        self.assertIn("lantern", w[x,y,z], line)
                        support = w[x,y+(1 if "hanging" in line else -1),z]
                        self.assertNotIn(support, ("air","stonecutter_block"), line)

    def walk(self, w):
        # Footpath centre, including the blind turn, both descents and east exit.
        path = [(0,min(11,max(-1,z-13)),z) for z in range(3,31)]
        path += [(x,11,30) for x in range(-1,-11,-1)]
        path += [(-10,max(7,min(11,43-z)),z) for z in range(31,41)]
        path += [(-11,7,40),(-12,7,40)]
        path += [(-12,max(2,min(7,49-z)),z) for z in range(41,49)]
        path += [(x,2,48) for x in range(-11,1)]
        path += [(0,2,z) for z in range(49,57)]
        path += [(1,2,z) for z in range(56,62)]
        path += [(x,2,61) for x in range(2,19)]
        path += [(18,max(-1,min(12,z-13,max(2,44-z))),z) for z in range(60,7,-1)]
        path += [(x,-1,8) for x in range(17,-1,-1)]
        for x,y,z in path:
            self.assertNotIn(w[x,y,z], ("air","lava","magma"), (x,y,z))
            self.assertIn(w[x,y+1,z], ("air","rail"), (x,y,z))
            self.assertEqual(w[x,y+2,z], "air", (x,y,z))
        for a,b in zip(path,path[1:]):
            self.assertEqual(abs(a[0]-b[0])+abs(a[2]-b[2]),1)
            if a[1] != b[1]:
                high = max((a,b), key=lambda point: point[1])
                self.assertEqual(abs(a[1]-b[1]),1)
                self.assertEqual(w[high],"stone_brick_stairs", high)

    def check_lava(self, w):
        self.assertEqual(w[0,0,40], "lava")
        for (x,y,z), block in w.items():
            if block == "lava":
                for i,j,k in [(0,-1,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1)]:
                    self.assertNotIn(w.get((x+i,y+j,z+k)), (None,"air"), (x,y,z))
