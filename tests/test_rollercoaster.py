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
