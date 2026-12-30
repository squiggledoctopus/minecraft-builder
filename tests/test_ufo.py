"""Check the shipped route and control signatures in every heading."""
import unittest
from zipfile import ZipFile

import ufo
from build_pack import COMPASS, DOWNLOAD, VECTORS
from test_structures import replay_phase


class FallenStar(unittest.TestCase):
    def test_round_trip(self):
        plan = ufo.plans()["land"]
        with ZipFile(DOWNLOAD) as pack:
            lines = pack.read("functions/ufo.mcfunction").decode().splitlines()
        for heading, (dx,dz) in zip(COMPASS,VECTORS):
            with self.subTest(heading=heading):
                _, w = replay_phase(lines, "ufo", "land", heading, dx, dz, plan)
                for axis, bounds in zip(zip(*w), [(-32,32),(-2,72),(3,65)]):
                    self.assertEqual((min(axis),max(axis)), bounds)
                for x,y,z in [(0,0,30),(0,0,44),(0,52,44),(4,52,32),(0,52,30),(0,52,24)]:
                    self.assertEqual(w[x,y-1,z], "lodestone")
                    self.assertEqual(w[x,y-1,z+1], "crying_obsidian")
                    if y and z in (24,30):
                        self.assertEqual(w[x,y,z], "polished_blackstone_pressure_plate")
                    else:
                        self.assertEqual(w[x,y+1,z], "lever")
                for y,z in [(0,42),(52,42),(52,21),(52,34)]:
                    self.assertEqual(w[0,y-1,z], "sea_lantern")
                for h in range(4):
                    self.assertEqual(w[0,h,36], "iron_block")
                    w[0,h,36] = "air"
                # Walk around the reactor, through the lab and down the glass deck.
                route = [(0,0,z) for z in range(3,30)]
                route += [(x,0,z) for x in range(5) for z in (29,35)]
                route += [(4,0,z) for z in range(29,36)]
                route += [(0,0,z) for z in range(35,44)]
                route += [(x,0,40) for x in range(-3,9)]
                route += [(0,52,z) for z in range(31,44)]
                route += [(x,52,34) for x in range(5)]
                route += [(0,52,z) for z in range(15,24)]
                for x,y,z in route:
                    self.assertNotEqual(w[x,y-1,z],"air",(x,y,z))
                    for h in (y,y+1):
                        self.assertEqual(w[x,h,z],"air",(x,h,z))
