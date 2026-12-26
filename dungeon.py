"""The Descent. The fortress starts beyond a 40-block approach."""
from structure_plan import Plan

STONE = "stone_bricks"
MOSS = "mossy_stone_bricks"
CRACK = "cracked_stone_bricks"
DARK = "deepslate_bricks"
BLACK = "polished_blackstone_bricks"
IRON = "iron_bars"
LIGHT = "shroomlight"
SOUL = "soul_lantern"
GOLD = "gold_block"
LEVER = 'lever ["lever_direction"="up_north_south","open_bit"=false]'


class Keep(Plan):
    # Local Z=5 is the fortress front, at 43 ahead.
    def point(self, x, y, z):
        return Plan.point(x, y, z+38)


def stair(direction):
    return f'stone_brick_stairs ["weirdo_direction"={direction},"upside_down_bit"=false]'


def approach(raised):
    p = Plan()
    if not raised:
        p.box(-4,40,3,4,40,42,MOSS)
        p.box(-2,40,3,2,40,42,STONE)
        p.air(-4,41,3,4,46,42)
    for i in range(40):
        y,z = (i+1 if raised else 40), i+3
        if raised:
            p.box(-4,0,z,4,y,z,DARK)
            p.box(-2,y,z,2,y,z,stair(2))
            p.air(-4,y+1,z,4,y+5,z)
        for x in (-3,3):
            p.put(x,y+1,z,MOSS if i%3 else CRACK)
            if i%6 == 2:
                p.put(x,y+2,z,SOUL)
    return p.lines, [(0,40,42,"stone_brick_stairs" if raised else STONE)]


def ruins(p):
    for y in range(0,40,10):
        p.box(-24,y,5,24,y+9,62,DARK)
    p.box(-24,40,5,24,40,62,"grass_block")
    p.air(-24,41,5,24,50,62)
    # Buttresses and ivy along the exposed walls of raised keeps.
    for y in (0,15,23,39):
        p.box(-24,y,5,24,y,62,MOSS)
    for x in (-24,24):
        for z in range(6,62,7):
            p.box(x,0,z,x,41,z+1,CRACK)
            p.put(x,42,z,SOUL)
    for z in (5,62):
        for x in range(-22,23,7):
            p.box(x,0,z,x+1,42,z,STONE)
            for y in (8,18,29,39):
                p.put(x,y,z,LIGHT)
    p.box(-24,40,5,24,40,62,"grass_block")
    p.box(-7,40,5,7,40,22,STONE)
    p.air(-3,41,5,3,46,10)
    for s in (-1,1):
        for i in range(4,23):
            p.box(s*i,41,7,s*i,42+(i*7+s)%5,8,CRACK if i%3 else MOSS)
            if i%4 == 1:
                p.box(s*i,41,6,s*i,42,6,"vine")
        for a,b,h in [(7,9,49),(11,24,46),(17,48,44)]:
            x = s*a
            p.box(x-2,41,b-2,x+2,h,b+2,MOSS)
            p.box(x-1,41,b-1,x+1,h,b+1,"air")
            p.box(x-2,h,b-2,x,h+1,b-2,CRACK)
            p.box(x,43,b-2,x,45,b-2,IRON)
            p.put(x-2,h+1,b+2,SOUL)
            p.put(x,42,b-3,"web")
        p.box(s*3,41,7,s*3,47,8,STONE)
        p.put(s*3,42,6,LIGHT)
        p.box(s*2,44,7,s*2,46,7,IRON)
        p.box(s*12,41,11,s*12,42,22,MOSS)
        for i in range(6):
            p.put(s*(6+i),41,13+2*i,"bone_block" if i%2 else "moss_block")
    p.box(-4,47,7,4,48,8,CRACK)
    p.put(0,47,6,"chiseled_stone_bricks")
    p.box(-2,46,7,2,46,7,IRON)
    p.put(-3,41,11,SOUL)
    p.box(-4,40,9,0,40,9,CRACK)
    p.put(-4,40,10,LIGHT)
    # A collapsed cloister and three memorials visible from the way out.
    for s in (-1,1):
        for i in range(7):
            x,z = s*(9+i%3),28+4*i
            p.box(x,41,z,x,41+(3*i+s)%5,z+1,MOSS)
            p.put(x+s,41,z,"moss_block")
            p.put(x-s,41,z+1,CRACK)
        for z in range(28,60,6):
            p.box(s*5,40,z,s*5,40,z+3,CRACK)
            p.put(s*5,41,z,SOUL)
    for x in (-3,0,3):
        p.box(x,41,36,x,41,39,STONE)
        p.box(x,42,39,x,43,39,CRACK)
        p.put(x,42,38,"bone_block")
        p.put(x,44,39,SOUL)
    # Recessed slit windows in the front face of the raised keep.
    for x in (-17,-10,10,17):
        for y in (6,17,28):
            p.box(x-1,y,5,x+1,y+5,5,BLACK)
            p.box(x,y+1,6,x,y+4,6,LIGHT)
            p.box(x,y+1,5,x,y+4,5,IRON)
            p.put(x,y+5,5,"chiseled_stone_bricks")


def spiral(p):
    # Four three-wide flights around a lit central column.
    p.air(-6,25,11,6,40,23)
    p.box(-2,24,15,2,43,19,MOSS)
    for y in (26,30,34,38,42):
        p.box(-2,y,15,2,y,19,LIGHT)
    for i in range(4):
        y = 39-i
        p.box(-1+i,y,12,-1+i,y,14,stair(1))
        p.box(3,y-4,15+i,5,y-4,15+i,stair(3))
        p.box(2-i,y-8,20,2-i,y-8,22,stair(0))
        p.box(-5,y-12,18-i,-3,y-12,18-i,stair(2))
    for x,z,h in [(-5,12,40),(3,12,36),(3,20,32),(-5,20,28)]:
        p.box(x,h,z,x+2,h,z+2,STONE)
        p.put(x+1,h,z+1,LIGHT)
    p.box(-5,40,11,-3,40,11,STONE)
    # Guard the lip except for the approach. Fill the narrow edge gaps.
    for x in (-6,6):
        p.box(x,24,11,x,41,23,CRACK)
    for z in (11,23):
        p.box(-6,24,z,6,41,z,CRACK)
    p.air(-5,41,11,-3,41,11)
    p.box(-5,24,12,-3,24,14,STONE)
    p.air(-11,25,12,-6,29,14)
    p.air(-11,25,13,-9,29,27)
    for z in (13,18,23):
        p.put(-10,24,z,LIGHT)
    # Close gaps between stairs and core.
    p.box(-2,25,12,-2,40,14,STONE)
    p.box(-5,25,19,-3,28,19,STONE)
    p.box(3,25,19,5,32,19,STONE)
    p.box(-2,25,20,-2,28,22,STONE)


def prison(p):
    p.air(-16,25,25,16,30,29)
    p.air(-4,25,29,4,31,45)
    p.box(-2,24,26,2,24,45,CRACK)
    for s in (-1,1):
        for i,z in enumerate((31,37,43)):
            a,b = sorted((s*5,s*12))
            p.air(a,25,z-2,b,28,z+2)
            p.box(s*5,25,z-2,s*5,28,z+2,IRON)
            if i != 1:
                p.air(s*5,25,z,s*5,27,z+1)
            p.put(s*11,25,z-1,"bone_block")
            p.put(s*12,28,z+2,"web")
            p.box(s*4,25,z+2,s*4,30,z+2,MOSS)
            p.put(s*4,27,z+2,LIGHT)
            p.put(s*3,25,z+2,SOUL)
        # Recessed lamps and ribs across the nave.
        for z in (30,36,42):
            p.box(-4,30,z,4,31,z,STONE)
            p.put(s*3,29,z,CRACK)
    p.air(7,25,16,16,30,26)
    p.box(8,25,17,14,25,17,"barrel")
    p.put(9,26,17,SOUL)
    p.put(11,25,19,"chest")
    p.put(15,25,20,"crafting_table")
    p.put(15,25,21,"anvil")
    p.box(10,25,23,14,25,23,"spruce_planks")
    p.put(12,26,23,"lantern")
    p.box(8,24,25,10,24,27,LIGHT)
    # A bent passage behind the last open cell.
    p.air(-17,25,44,-12,27,45)
    p.air(-18,25,40,-16,28,45)
    p.put(-17,25,40,"chest")
    p.put(-18,26,42,LIGHT)
    # Descend to the library at the far end.
    p.air(-2,18,46,2,29,55)
    for i in range(7):
        p.box(-2,23-i,46+i,2,23-i,46+i,stair(3))
        if i < 6:
            p.box(-2,17,46+i,2,22-i,46+i,STONE)


def library(p):
    p.air(-13,18,32,13,22,58)
    for s in (-1,1):
        for z in range(34,58,5):
            p.box(s*12,18,z,s*12,21,z+3,"bookshelf")
            p.box(s*8,18,z,s*8,22,z,"polished_basalt")
            p.put(s*8,20,z,"amethyst_block")
            p.put(s*7,18,z,SOUL)
        p.box(s*3,17,33,s*3,17,54,"amethyst_block")
    for x in range(-3,4):
        p.put(x,17,35,LIGHT)
    # Fifteen shelves, clear air gap around the table.
    for x in range(-2,3):
        for z in range(-2,3):
            if max(abs(x),abs(z)) == 2 and (x,z) != (0,2):
                p.put(8+x,18,46+z,"bookshelf")
    p.put(8,18,46,"enchanting_table")
    p.put(8,18,50,"chest")
    p.box(-11,18,44,-8,18,44,"polished_blackstone")
    p.put(-10,19,44,"brewing_stand")
    p.put(-8,19,44,"lantern")
    p.put(-11,18,46,"cauldron")
    p.put(-9,18,46,"chest")
    p.box(-2,17,37,2,17,41,"crying_obsidian")
    for x in (-2,2):
        p.box(x,18,38,x,20,38,"amethyst_block")
        p.put(x,21,38,SOUL)
        p.put(x,18,41,"purple_candle")
    p.put(0,18,39,"crying_obsidian")
    p.put(0,19,39,LEVER)
    p.put(0,18,38,"chiseled_deepslate")
    for z in (36,37,42,43,44,45):
        p.put(0,17,z,"amethyst_block")
    # Violet inlay leads to the portcullis and a descending gallery.
    p.air(-2,18,28,2,21,32)
    p.box(-1,18,32,1,20,32,IRON)
    for x in (-2,2):
        p.box(x,18,32,x,21,32,"amethyst_block")
    p.box(-1,21,32,1,21,32,"amethyst_block")
    p.air(-18,18,27,1,21,30)
    p.air(-18,5,10,-16,21,26)
    for i in range(13):
        p.box(-18,16-i,26-i,-16,16-i,26-i,stair(2))
        if i%4 == 0:
            p.put(-19,17-i,26-i,LIGHT)
    p.air(-18,5,10,2,9,13)
    for x in (-16,-10,-4):
        p.put(x,4,11,LIGHT)


def guardian(p):
    p.air(-13,5,9,13,15,39)
    p.air(-13,2,16,13,4,36)
    p.box(-13,1,16,13,1,36,"water")
    p.box(-2,2,15,2,4,37,BLACK)
    for s in (-1,1):
        for z in range(16,37):
            p.put(s*2,5,z,IRON)
            if z%4 == 0:
                p.put(s*2,5,z,BLACK)
                p.put(s*2,6,z,SOUL)
                p.box(s*2,7,z,s*2,15,z,"iron_chain")
                p.put(s*8,1,z,LIGHT)
            x = s*(10+(z*7+s)%4)
            a,b = sorted((x,s*13))
            p.box(a,2,z,b,3+z%6,z,"cobbled_deepslate")
            p.box(a,14-z%3,z,b,15,z,"basalt")
        for z in (12,19,26,34,38):
            p.put(s*6,15,z,LIGHT)
        # Haunches, forelegs, bone claws and spiked collar.
        a,b = sorted((s*4,s*8))
        p.box(a,2,32,b,9,36,BLACK)
        p.box(a,2,27,b,6,33,"polished_basalt")
        for x in range(a,b+1,2):
            p.box(x,2,25,x,3,27,"bone_block")
    p.box(-8,9,31,8,12,36,BLACK)
    p.box(-8,9,30,8,9,30,GOLD)
    for x in range(-8,9,2):
        p.put(x,9,29,"bone_block")
    # Three projecting muzzles over the bridge. The centre head lunges forward.
    for x in (-6,0,6):
        z,h = (24,10) if x == 0 else (27,8)
        p.box(x-2,h,z,x+2,h+3,32,"polished_blackstone")
        for s in (-1,1):
            p.box(x+s*2,h+4,z+1,x+s*2,h+5,z+2,BLACK)
            p.put(x+s,h+2,z-1,"magma")
            p.put(x+s,h+3,z-1,BLACK)
            p.put(x+s,h-1,z-2,"bone_block")
        p.box(x-1,h,z-2,x+1,h+1,z-1,"basalt")
        p.put(x,h+1,z-3,"black_concrete")
        p.box(x-1,h-2,z-1,x+1,h-2,z,BLACK)
        p.put(x,h-1,z-1,"red_nether_brick")
    # A two-high threshold keeps the tall King inside.
    p.air(-2,5,40,2,6,42)
    for x in (-3,3):
        p.box(x,5,39,x,11,39,GOLD)
        p.put(x,8,38,LIGHT)
    p.box(-2,7,39,2,10,39,IRON)


def throne(p):
    p.air(-12,5,43,12,13,55)
    p.box(-12,4,43,12,4,55,BLACK)
    p.box(-2,4,43,2,4,54,"red_terracotta")
    for s in (-1,1):
        for z in (44,49,54):
            x = s*8
            p.box(x-1,5,z-1,x+1,13,z+1,"polished_blackstone")
            p.box(x-1,6,z-1,x+1,6,z+1,GOLD)
            p.box(x-1,12,z-1,x+1,12,z+1,"chiseled_polished_blackstone")
            p.put(s*6,7,z,LIGHT)
            p.box(s*5,12,z,s*5,13,z,BLACK)
            p.box(s*4,13,z,s*4,13,z,BLACK)
        p.box(s*5,4,44,s*5,4,54,"glass")
        p.box(s*5,3,44,s*5,3,54,"lava")
        p.box(s*3,5,51,s*3,9+s,54,BLACK)
        p.put(s*3,10+s,52,"soul_lantern")
        p.put(s*2,5,52,GOLD)
    p.box(-1,5,52,1,5,54,"gilded_blackstone")
    p.box(-1,6,54,1,10,54,BLACK)
    p.box(-1,8,53,1,8,53,GOLD)
    p.put(0,9,53,GOLD)
    p.put(0,5,46,"gilded_blackstone")
    p.put(0,6,46,LEVER)
    p.put(0,5,47,"chiseled_deepslate")
    # Vault window and single-use gate to the left of the throne.
    p.air(-11,5,57,1,9,60)
    p.box(-7,5,56,-5,7,56,IRON)
    p.box(-4,5,56,-2,8,56,"glass")
    p.box(-10,4,58,0,4,60,GOLD)
    for x in (-10,-6,-2):
        p.put(x,9,59,LIGHT)
    p.put(-3,5,58,"chest")
    p.put(-9,5,59,"diamond_block")
    p.put(-4,8,55,LIGHT)
    p.put(11,7,53,LIGHT)
    # Behind the eastern pillars a narrow stair leads to a ruined watchtower.
    p.air(13,5,52,22,6,54)
    p.air(20,7,52,22,8,54)
    p.air(20,5,12,22,44,51)
    for i in range(36):
        p.box(20,5+i,51-i,22,5+i,51-i,stair(3))
        if i%6 == 2:
            p.put(19,5+i,51-i,LIGHT)
    p.box(20,40,12,22,40,15,STONE)
    for x in (19,23):
        p.box(x,41,12,x,44,19,MOSS)
        p.put(x,45,12,SOUL)
    p.box(19,41,11,23,44,11,CRACK)
    p.air(19,41,13,19,43,14)
    p.box(19,44,12,23,44,19,MOSS)
    p.box(19,41,20,23,44,20,CRACK)
    p.box(20,40,20,22,40,51,STONE)
    p.put(14,5,53,"polished_diorite")
    p.put(14,6,53,LEVER)
    p.put(15,5,53,"chiseled_deepslate")
    p.box(17,5,52,17,6,54,DARK)


def plans():
    p = Keep()
    ruins(p)
    spiral(p)
    library(p)
    prison(p)
    guardian(p)
    throne(p)
    checks = [(0,47,44,"chiseled_stone_bricks"), (11,25,57,"chest"),
              (0,19,77,"lever"), (0,11,59,"black_concrete"),
              (0,6,84,"lever"), (-3,5,96,"chest"), (21,40,51,STONE)]
    return {"keep": (p.lines, checks), "rise": approach(True), "road": approach(False)}
