"""Replay the actual packaged phases, including rotated bed templates."""
import unittest
from zipfile import ZipFile

import atlantis
from build_pack import DOWNLOAD
from test_structures import blocks, reachable, replay_phase


class AtlantisTests(unittest.TestCase):
    def test_packaged_phases(self):
        with ZipFile(DOWNLOAD) as pack:
            lines = pack.read("functions/atlantis.mcfunction").decode().splitlines()
        self.assertLess(len(lines), 10000)
        reference = None
        for heading,dx,dz in [("south",0,1),("west",-1,0),("north",0,-1),("east",1,0)]:
            world = {}
            for phase,plan in atlantis.plans().items():
                _, placed = replay_phase(lines, "atlantis", phase, heading, dx, dz, plan)
                if phase == "plant":
                    self.assertFalse({"wheat", "carrots"} & set(world.values()))
                    self.assertEqual(len(placed), 20)
                    for z in (29,31,35,37):
                        for x in range(19,24):
                            self.assertEqual(world[x,1,z], "farmland")
                            self.assertEqual(world[x,1,30 if z < 33 else 36], "water")
                            self.assertEqual(world[x,2,z], "air")
                            self.assertEqual(world[x,4,z], "sea_lantern")
                            self.assertEqual(placed[x,2,z], "wheat" if z < 33 else "carrots")
                world.update(placed)
                if phase == "seal":
                    self.assertNotIn("air", world.values())
                for x,y,z,b in plan[1]:
                    self.assertEqual(world[x,y,z], b)
            if reference is None:
                reference = world
            else:
                self.assertTrue(reference == world, heading)
        self.assertEqual([(min(a),max(a)) for a in zip(*reference)], [(-28,28),(-2,21),(3,60)])

    @classmethod
    def setUpClass(cls):
        cls.w = blocks("atlantis", source="\n".join(
            line for lines,_ in atlantis.plans().values() for line in lines))

    def test_water_boundaries(self):
        # Assume every untouched cell below the dock is ocean. Include
        # fittings and beds as possible leakage paths. Water cannot rise.
        w = self.w
        for (x,y,z),block in w.items():
            if y >= 16 or block not in {"air","bed","water","chest","lantern","ladder","wall_sign"}:
                continue
            if z == 3:  # exterior ladder
                continue
            for i,j,k in [(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0),(0,1,0)]:
                other = w.get((x+i,y+j,z+k))
                if block == "water":
                    if j <= 0:
                        self.assertNotIn(other, (None,"air"), (x,y,z))
                else:
                    self.assertTrue(other is not None, (x,y,z))
                    if j >= 0 and block != "wall_sign":
                        self.assertNotEqual(other,"water",(x,y,z))

    def test_routes_and_conduit(self):
        w = self.w
        routes = reachable(w,(0,0,7))
        for x,z in [(0,33),(-25,32),(21,33),(0,54),(19,53),(-3,7),(3,7),(1,10)]:
            self.assertIn((x,0,z), routes)
        self.assertEqual(list(w.values()).count("bed"),8)
        for y in range(1,17):
            for x,b in [(-3,"air"),(0,"ladder"),(3,"water")]:
                self.assertEqual(w[x,y,9], b)
            self.assertEqual(w[0,y,10], "prismarine_bricks")
            for x in (-1,0,1):
                self.assertEqual(w[x,y,3], "ladder")
                self.assertEqual(w[x,y,4], "dark_prismarine" if y < 16 else "spruce_planks")
        for y in (-1,0):
            self.assertEqual(w[-3,y,9],"water")
            for x in range(1,11):
                self.assertEqual(w[x,y,11],"water")
        for y in range(1,7):
            self.assertEqual(w[10,y,11],"water")
        frame = [w[x,y,z] for x in range(12,17) for y in range(1,6) for z in range(8,13)]
        self.assertEqual(frame.count("prismarine_bricks"),42)
        self.assertEqual(frame.count("water"),82)
        self.assertEqual(w[14,3,10],"conduit")
