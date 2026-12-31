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
                shifted = [(x,y,z+32) for x,y,z in route]
                check_rails(self,shifted,w,selected,dx,dz,"dark_prismarine")
                w = {(x,y,z-32): b for (x,y,z),b in w.items()}
                for z in range(-29,22):
                    floor = int(z>=16)
                    self.assertNotEqual(w[0,floor-1,z],"air")
                    for y in range(floor,floor+2):
                        self.assertEqual(w[0,y,z],"air")
                self.assertEqual(w[0,0,16],"sandstone_stairs")
                self.assertEqual(w[0,2,22],"lever")
                self.assertEqual(route[0],(0,1,24))
                self.assertEqual(route[-1],(0,1,30))
                self.assertEqual(w[0,0,22],"lodestone")
                self.assertEqual(w[-1,1,24],"dark_prismarine")
                for axis,bounds in zip(zip(*w),[(-48,48),(-1,65),(-29,105)]):
                    self.assertEqual((min(axis),max(axis)),bounds)
                # Each bend faces a falling sheet with a solid sill, glass
                # towards the cart and lights behind all five water columns.
                for x,z,dx,dz in [(-41,54,0,-1),(-5,57,1,0),(-10,85,0,1),
                                  (25,81,1,0),(22,62,0,-1)]:
                    for side in range(-2,3):
                        a,b = x+side*dz,z-side*dx
                        self.assertEqual(w[a,11,b],"water")
                        self.assertEqual(w[a,0,b],"amethyst_block")
                        for y in range(1,12):
                            self.assertEqual(w[a-dx,y,b-dz],"light_blue_stained_glass")
                            self.assertEqual(w[a+dx,y,b+dz],"sea_lantern")
                            if y<11:
                                self.assertEqual(w[a,y,b],"air")
                    for sign in (-1,1):
                        for y in range(1,12):
                            self.assertEqual(w[x+3*sign*dz,y,z-3*sign*dx],"amethyst_block")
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
