"""Follow the packaged Sky Serpent through all four rotations."""
import unittest
from zipfile import ZipFile

import rollercoaster
from build_pack import COMPASS, DOWNLOAD, VECTORS
from rail_checks import check_rails
from test_structures import replay_phase


class SkySerpent(unittest.TestCase):
    def test_circuit(self):
        plan = rollercoaster.plans()["ride"]
        route = list(rollercoaster.track())
        with ZipFile(DOWNLOAD) as pack:
            lines = pack.read("functions/rollercoaster.mcfunction").decode().splitlines()
        for heading, (dx,dz) in zip(COMPASS,VECTORS):
            with self.subTest(heading=heading):
                selected,w = replay_phase(lines,"rollercoaster","ride",heading,dx,dz,plan)
                check_rails(self,route,w,selected,dx,dz,"dark_prismarine")
                self.assertEqual(route[0],(0,1,24))
                self.assertEqual(route[-1],(0,1,30))
                self.assertEqual(w[0,0,22],"lodestone")
                self.assertEqual(w[-1,1,24],"dark_prismarine")
                for axis,bounds in zip(zip(*w),[(-48,48),(-1,65),(3,105)]):
                    self.assertEqual((min(axis),max(axis)),bounds)
                # Every side of the dry tube is sealed, including the end rings.
                for x in range(-23,24):
                    for z in (38,42):
                        for h in range(1,6):
                            self.assertIn(w[x,h,z],("glass","dark_prismarine","oxidized_copper","sea_lantern"))
                    for z in (39,40,41):
                        self.assertIn(w[x,5,z],("glass","sea_lantern","dark_prismarine"))
                    if abs(x)<23:
                        self.assertEqual(w[x,7,40],"water")
                for x in range(-7,1):
                    for z in (29,31):
                        self.assertNotEqual(w[x,0,z],"air")
                        self.assertEqual(w[x,1,z],"air")
                # No elevated footing may sit on air. The chamber stays dark
                # all the way from the plunge mouth to the reef approach.
                for (x,y,z),material in w.items():
                    if material == "stripped_warped_stem":
                        self.assertNotEqual(w[x,y-1,z],"air",(x,y,z))
                for x,y,z in route:
                    if y<=6 and z>=54 and x<=24:
                        self.assertTrue(any(w[x,h,z]!="air" for h in range(y+4,36)),(x,y,z))
