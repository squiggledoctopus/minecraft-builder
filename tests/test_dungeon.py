"""Replay the two approach variants and the dungeon inside the shipped pack."""
import unittest
from zipfile import ZipFile

import dungeon
from build_pack import DOWNLOAD
from test_structures import blocks, reachable


class DungeonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = dungeon.plans()
        cls.parts = {phase: blocks("dungeon", source="\n".join(lines))
                     for phase,(lines,_) in cls.plans.items()}

    def test_packaged_rotations(self):
        with ZipFile(DOWNLOAD) as pack:
            lines = pack.read("functions/dungeon.mcfunction").decode().splitlines()
        self.assertLess(len(lines), 10000)
        self.assertTrue(lines[0].endswith("run scriptevent squiggle:dungeon start"))
        for heading,dx,dz,uphill in [("south",0,1,2),("west",-1,0,1),("north",0,-1,3),("east",1,0,0)]:
            for phase,(commands,checks) in self.plans.items():
                tag = "sq_dungeon_" + phase + "_" + heading
                selected = [s.split(" run ")[1] for s in lines if "tag="+tag+"]" in s]
                self.assertEqual(selected.pop(), "tag @s remove "+tag)
                self.assertEqual(len(selected), len(commands))
                if phase == "rise":
                    steps = [cmd for cmd in selected if "stone_brick_stairs" in cmd]
                    self.assertEqual(len(steps), 40)
                    self.assertTrue(all(f'"weirdo_direction"={uphill}' in cmd for cmd in steps))
                w = blocks("dungeon",source="\n".join(selected))
                self.assertTrue(self.parts[phase] == {(x*dz-z*dx,y,x*dx+z*dz):b for (x,y,z),b in w.items()})
                for x,y,z,b in checks:
                    self.assertEqual(w[dx*z+dz*x,y,dz*z-dx*x],b)

    def test_journey_and_locks(self):
        for phase,h in [("rise",1),("road",40)]:
            w = self.parts["keep"] | self.parts[phase]
            self.assertEqual([(min(a),max(a)) for a in zip(*w)], [(-24,24),(0,50),(3,100)])
            start = (0,h,3)
            path = reachable(w,start)
            for point in [(-4,40,50),(-4,24,51),(11,24,58),(-17,24,79),(0,17,91),(0,17,78)]:
                self.assertIn(point,path)
            self.assertNotIn((0,4,82),path)
            self.assertNotIn((-6,4,95),path)
            for x in range(-1,2):
                for y in range(18,21):
                    self.assertEqual(w[x,y,70],"iron_bars")
                    w[x,y,70] = "air"
            path = reachable(w,start)
            for point in [(-17,4,50),(0,4,68),(0,4,82),(13,4,90)]:
                self.assertIn(point,path)
            self.assertNotIn((-6,4,95),path)
            for z in range(90,93):
                for y in (5,6):
                    w[17,y,z] = "air"
            for x in range(-7,-4):
                for y in (5,6,7):
                    w[x,y,94] = "air"
            # Retreat without relying on the original entrance.
            for x in range(-2,3):
                w[x,5,79] = "stone"
            self.assertIn(start,reachable(w,(-6,4,95)))

    def test_hazards_and_furnishings(self):
        w = self.parts["keep"]
        for (x,y,z),block in w.items():
            if block == "lava":
                self.assertEqual(w[x,y+1,z],"glass")
                for i,j,k in [(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)]:
                    self.assertIn(w[x+i,y+j,z+k], {"lava","deepslate_bricks"})
        self.assertEqual(list(w.values()).count("chest"),5)
        self.assertGreaterEqual(list(w.values()).count("bookshelf"),15)
        for block in ("enchanting_table","brewing_stand","anvil"):
            self.assertIn(block,w.values())
        for x in range(-2,3):
            self.assertEqual(w[x,7,79],"deepslate_bricks")
        for x in (-5,5):
            for z in range(73,78):
                self.assertEqual(w[x,25,z],"iron_bars")
