"""Atlantis. Fill overlapping solid shells before hollowing any dry space."""
from math import isqrt
from structure_plan import Plan

RIM = "dark_prismarine"
LIGHT = "sea_lantern"
TRIM = "waxed_cut_copper"
TILE = "prismarine_bricks"
LADDER = 'ladder ["facing_direction"=2]'


def dome(shell, rooms, x, z, radius):
    # Each higher tier starts at the previous ceiling. Leave a solid
    # shoulder around the narrower space, including at diagonal steps.
    y = 0
    for r in range(radius, 1, -2):
        top = y + (5 if y == 0 else 2)
        for dz in range(-r, r+1):
            w = isqrt(r*r + r - dz*dz)
            row = z + dz
            shell.box(x-w,y,row,x+w,top,row,"glass")
            shell.box(x-w,y,row,x+w,y,row,RIM if y else TILE)
            if abs(dz) < r:
                inner = isqrt(r*r-r-dz*dz)
                rooms.air(x-inner,max(y,1),row,x+inner,top-1,row)
            if dz % 4 == 0:
                for edge in (x-w,x+w):
                    shell.put(edge,y,row,LIGHT)
                    if not y:
                        shell.box(edge,1,row,edge,4,row,TRIM)
                        shell.box(edge,-2,row,edge,-1,row,RIM)
        y = top
    shell.box(x-1,y,z-1,x+1,y,z+1,LIGHT)
    rooms.put(x,0,z,LIGHT)


def city(s, p):
    for x,z,r in [(0,33,11),(-21,33,7),(21,33,7),(0,53,7)]:
        dome(s,p,x,z,r)

    # Dry galleries, including a narrow passage to the old treasury.
    for x,z,a,b in [(-17,31,17,35),(-2,12,2,49),(5,51,17,55)]:
        s.box(x,0,z,a,5,b,"glass")
        s.box(x,0,z,a,0,b,TILE)
        p.air(x+1,1,z+1,a-1,4,b-1)
        for i in range(2,max(a-x,b-z),4):
            u,v = (x+i,z+2) if a-x > 4 else (x+2,z+i)
            p.put(u,0,v,LIGHT)
            p.put(u,5,v,LIGHT)
    # Restore the atrium where the galleries intersect.
    p.air(-6,1,27,6,5,39)
    p.box(-2,0,31,2,0,35,RIM)
    p.put(0,0,33,LIGHT)
    for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
        for i in range(3,10):
            p.put(i*dx,0,33+i*dz,TRIM if i%3 else LIGHT)
    for x in (-5,5):
        for z in (28,38):
            p.box(x,1,z,x,7,z,"quartz_pillar")
            for y in (1,6):
                p.put(x,y,z,LIGHT)
            p.put(x,7,z,TRIM)
    # Suspended crown over the heart of the city.
    for x,z in [(0,33),(-2,33),(2,33),(0,31),(0,35)]:
        p.box(x,7,z,x,9,z,"gold_block")
        p.put(x,7,z,LIGHT)
    for i in (-2,2):
        p.box(i,8,31,i,8,35,TRIM)
        p.box(-2,8,33+i,2,8,33+i,TRIM)
    p.box(0,10,33,0,12,33,TILE)
    p.put(0,6,33,"amethyst_block")
    for x in (-2,2):
        for z in (31,35):
            p.put(x,1,z,"prismarine")
            p.put(x,2,z,"flowering_azalea")

    # West residences and workshop.
    for x in (-25,-21):
        p.lines.append(f"structure load squiggle:beds_north {p.point(x,1,30)}")
        p.put(x,1,29,"bookshelf")
    for x,block in enumerate(["barrel","crafting_table",'furnace ["minecraft:cardinal_direction"="north"]',
                              "smithing_table","barrel","ender_chest"],-24):
        p.put(x,1,37,block)
    for z in (32,34):
        p.put(-26,1,z,"barrel")
        p.put(-26,2,z,"lantern")

    # Lit, irrigated greenhouse and research benches.
    for z in (30,36):
        p.box(18,1,z-1,24,1,z+1,"smooth_quartz")
        p.box(19,1,z,23,1,z,"water")
        for row in (z-1,z+1):
            p.box(19,1,row,23,1,row,'farmland ["moisturized_amount"=7]')
            p.box(19,4,row,23,4,row,LIGHT)
    for z,block in enumerate(["cartography_table","brewing_stand","barrel"],32):
        p.put(26,1,z,"smooth_quartz")
        p.put(26,2,z,block)

    # Panoramic lounge.
    for x in (-4,3):
        p.box(x,1,52,x,2,54,"bookshelf")
    p.box(-2,1,55,2,1,55,'spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]')
    p.box(-1,1,53,1,1,53,"stripped_oak_log")
    p.put(0,2,53,"lantern")
    # Broken colonnade beyond the eastern window.
    s.box(15,0,47,25,6,59,"mossy_stone_bricks")
    p.air(16,1,48,24,5,58)
    for x in (16,19,22,24):
        for z in (48,58):
            p.box(x,1,z,x,6,z,"chiseled_stone_bricks")
            p.put(x,5,z,LIGHT)
            p.box(x,7,z,x,7+(x+z)%4,z,"cracked_stone_bricks")
    p.box(18,0,51,22,0,55,"gold_block")
    p.put(20,1,53,"chest")
    p.put(20,6,53,LIGHT)


def station(s,p):
    s.box(-5,0,4,5,16,14,"glass")
    s.box(-5,0,4,5,0,14,TILE)
    for y in (5,10,15):
        s.box(-5,y,4,5,y,14,RIM)
    p.air(-4,1,5,4,4,13)
    p.air(-1,1,14,1,4,14)
    # Solid head above the lobby except for the three enclosed shafts.
    p.box(-5,16,4,5,16,14,"spruce_planks")
    p.air(-5,17,4,5,21,14)
    for x in (-5,5):
        for z in (4,14):
            p.box(x,1,z,x,20,z,TRIM)
            for y in (3,8,13,20):
                p.put(x,y,z,LIGHT)
        p.box(x,17,5,x,17,13,"spruce_fence")
    p.box(-5,21,4,5,21,14,RIM)
    p.box(-4,21,5,4,21,13,"glass")
    for x in (-3,0,3):
        p.box(x,21,6,x,21,12,TILE)
        p.put(x,20,6,LIGHT)
        p.put(x,20,12,LIGHT)
    for x in (-4,4):
        p.put(x,17,13,"barrel")
        p.put(x,18,13,"lantern")
    p.box(-1,0,3,1,0,3,RIM)
    # Bedrock drops ladders attached to glass. The deck supports the top row.
    p.box(-1,1,4,1,15,4,RIM)
    p.box(-1,1,3,1,16,3,LADDER)
    p.box(-4,1,8,-2,4,10,"glass")
    for x,marker in [(-3,"lapis_block"),(0,LIGHT),(3,"emerald_block")]:
        p.box(x,1,9,x,16,9,"air")
        for y in (0,16):
            p.put(x,y,8,marker)
        p.air(x,1,8,x,3,8)
    p.box(0,1,10,0,16,10,TILE)
    p.box(0,1,9,0,16,9,LADDER)
    p.put(-3,-2,9,LIGHT)
    p.box(-4,-1,8,-2,-1,10,TILE)
    p.box(-3,-1,9,-3,0,9,"water")
    p.box(2,1,8,4,4,10,"glass")
    p.box(3,1,8,3,3,8,'wall_sign ["facing_direction"=5]')
    p.box(3,1,9,3,16,9,"water")
    p.put(3,0,9,"soul_sand")


def moon_pool(s,p):
    # Swim under the wall. Water cannot rise through the floor opening.
    s.box(8,-2,5,19,6,15,"glass")
    s.box(8,-2,5,19,0,15,TILE)
    s.box(0,-2,10,10,0,13,RIM)
    p.box(9,1,6,18,6,14,"water")
    p.box(1,-1,11,10,0,12,"water")
    p.box(3,1,11,8,1,12,"glass")
    for x in (1,2,9,10):
        p.box(x,-2,11,x,-2,12,LIGHT)
    for x in range(-2,3):
        for y in range(-2,3):
            for z in range(-2,3):
                if max(abs(x),abs(y),abs(z)) == 2 and 0 in (x,y,z):
                    p.put(14+x,3+y,10+z,TILE)
    p.put(14,3,10,"conduit")


def plans():
    s,p = Plan(),Plan()
    city(s,p)
    station(s,p)
    moon_pool(s,p)

    # Let the room drain and the lanterns light the farmland before planting.
    plants = Plan()
    checks = []
    for z, crop in ((29,"wheat"), (31,"wheat"), (35,"carrots"), (37,"carrots")):
        plants.box(19,2,z,23,2,z,crop)
        checks.append((19,2,z,crop))
    return {
        "seal": (s.lines,[(0,13,33,LIGHT),(-21,0,33,TILE),(20,6,53,"mossy_stone_bricks"),(8,6,5,"glass")]),
        "open": (p.lines,[(0,1,33,"air"),(0,1,54,"air"),(3,0,9,"soul_sand"),(14,3,10,"conduit"),(20,1,53,"chest")]),
        "plant": (plants.lines, checks),
    }
