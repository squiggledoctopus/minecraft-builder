"""The Sleeping Giant. Floors are the blocks underfoot, measured from the player."""
from math import hypot, sin, sqrt
from random import Random

from structure_plan import Plan

ROCK = "deepslate"
DARK = "polished_blackstone_bricks"
GOLD = "gilded_blackstone"
FIRE = "shroomlight"
WOOD = "spruce_log"
TRIM = "cut_copper"
STAIRS = 'stone_brick_stairs ["weirdo_direction"={},"upside_down_bit"=false]'


def mountain(p):
    # Offset, uneven courses with buttresses radiating out from the vent.
    rng = Random(82)
    for x in range(-40, 41, 8):
        p.air(x, 0, 3, min(x+7, 40), 49, 83)
    for y in range(0, 42, 2):
        r = 39 - .69*y
        cz = 46 + y//2
        cx = round(3*sin(y/7))
        for dz in range(-int(r), int(r)+1, 3):
            z = min(83, cz+dz)
            w = round(sqrt(max(0, r*r-dz*dz)))
            a = max(-40, cx-w-rng.randint(0, 3))
            b = min(40, cx+w+rng.randint(0, 3))
            rock = rng.choice([ROCK, "tuff", ROCK, "andesite"] if y < 16 else
                              ["blackstone", "smooth_basalt", ROCK, "basalt"])
            p.box(a, y, z, b, y+1, min(83,z+2), rock)
    # Broad broken ribs conceal the horizontal seams. Keep the front path clear.
    for _ in range(145):
        x, z = rng.randint(-35,35), rng.randint(14,78)
        h = int(43 - hypot(x, (z-60)*.85)*1.12) + rng.randrange(-6,7)
        if h < 1 or (abs(x)<6 and z<26):
            continue
        top = min(47,h)
        p.box(x,0,z,x+rng.randint(1,4),top,z+rng.randint(1,4),
              rng.choice(["basalt","smooth_basalt","blackstone","tuff"]))
    # Glowing mineral faults in the near face. Solid blocks on the outside.
    for side, start in [(-1,9),(1,12)]:
        for i in range(12):
            x = side*(start+i//2+rng.randint(0,2))
            y, z = 36-3*i, 45-2*i + (3 if side==1 else 0)
            p.box(x-2,0,z,x+2,y,z+6,"blackstone")
            p.box(x-1,y-3,z-1,x+1,y,z,"magma")
            p.box(x,y-2,z-2,x,y,z-1,FIRE)
    # Wind-scoured rim and open throat.
    for i in range(28):
        x = round(8*sin(i*1.57/7))
        z = 66+round(8*sin((i+7)*1.57/7))
        h = rng.randint(39,48) - (4 if z<63 else 0)
        p.box(x-1,31,z-1,x+1,h,z+1,"basalt")
        p.put(x,h+1,z,"magma" if i%3 else FIRE)
    for w,d in [(4,6),(6,4)]:
        p.air(-w,21,66-d,w,49,66+d)
    for x,z in [(-6,62),(6,68),(-4,72)]:
        p.box(x,31,z,x,41,z,"basalt")
        p.put(x,42,z,"hay_block")
        p.put(x,43,z,"campfire")


def camp(p):
    p.air(-18,0,3,21,16,16)
    p.box(-17,-1,3,20,-1,16,"coarse_dirt")
    p.box(-2,-1,3,2,-1,12,"cobblestone")
    p.box(-12,-1,7,18,-1,9,"andesite")
    for x in (-9,9):
        p.box(x-4,-1,5,x+4,-1,13,"spruce_planks")
        p.box(x-4,0,12,x+4,3,13,"spruce_planks")
        for a in (x-4,x+4):
            for z in (5,12):
                p.box(a,0,z,a,4,z,WOOD)
                p.put(a,0,z-1,"lantern")
        for j in range(5):
            p.box(x-5+j,4+j,4,x+5-j,4+j,13,"dark_oak_planks")
        p.put(x,3,6,'lantern ["hanging"=true]')
        p.put(x,0,11,"barrel")
        p.put(x,1,11,"lantern")
    for x in (-12,-8):
        p.lines.append(f"structure load squiggle:beds_north {p.point(x,0,9)}")
    for i,block in enumerate(["furnace","crafting_table","smithing_table","stonecutter_block"]):
        p.put(6+i,0,11,block)
    p.put(11,0,9,"anvil")
    for x in (-3,3):
        for z in (4,11):
            p.box(x,0,z,x,1,z,WOOD)
            p.put(x,2,z,"lantern")
    # Spoil heaps soften the edge of the excavation.
    for x,z,h in [(-15,12,3),(13,14,2),(-7,15,2),(5,14,1)]:
        for j in range(h):
            p.box(x-2+j,j,z-2+j,x+2-j,j,z+2-j,"tuff")
        p.put(x,h,z,"coal_ore")


def mine(p):
    # Raise the approach so the mine can descend even over a shallow flat world.
    p.air(-4,0,13,4,22,25)
    for i in range(12):
        z = i+13
        p.box(-3,-1,z,3,i,z,"cobblestone")
        p.box(-2,i,z,2,i,z,STAIRS.format(2))
        for x in (-3,3):
            p.put(x,i+1,z,WOOD)
            if i%4==0:
                p.put(x,i+2,z,"lantern")
    p.box(-4,11,25,4,18,31,"stone")
    p.air(-2,12,25,2,16,31)
    p.box(-12,11,28,-1,16,32,"andesite")
    p.air(-11,12,29,1,15,31)
    for z in (25,28):
        for x in (-3,3):
            p.box(x,12,z,x,17,z,WOOD)
            p.put(x,13,z-1,"spruce_fence")
            p.put(x,14,z-1,"lantern")
        p.box(-3,17,z,3,17,z,WOOD)
    for x in (-4,-8):
        for z in (28,32):
            p.box(x,12,z,x,15,z,WOOD)
        p.box(x,15,28,x,15,32,WOOD)
        p.put(x,14,29,'lantern ["hanging"=true]')
    p.box(0,12,25,0,12,29,"rail")
    p.box(-8,12,30,-2,12,30,"rail")
    p.box(1,12,31,2,13,31,"barrel")
    p.box(-7,12,32,-5,13,32,"iron_ore")
    p.put(-6,14,32,"raw_iron_block")
    for i in range(4):
        z, y = 32+i, 11-i
        p.box(-12,6,z,-8,16,z,"basalt" if i<2 else "obsidian")
        p.air(-11,y+1,z,-9,y+4,z)
        p.box(-11,y,z,-9,y,z,STAIRS.format(3))
        p.put(-12,y+2,z,"amethyst_block" if i%2 else "calcite")
        p.put(-8,y+1,z,"glowstone" if i==2 else "deepslate_gold_ore")


def cavern(p):
    # Solid liner first. Carve narrowing galleries around the clear sightline.
    p.box(-22,-1,34,22,0,70,"blackstone")
    for y,top,w,d in [(1,10,21,17),(11,18,19,16),(19,24,16,14),(25,29,12,11)]:
        for i in range(-d,d+1,2):
            a = int(w*sqrt(1-(i/(d+2))**2))
            p.air(-a,y,52+i,a,top,53+i)
    p.box(-17,0,37,17,0,62,"lava")
    rng = Random(27)
    for x,z,h in [(-16,43,22),(-18,53,24),(16,39,19),(18,58,25),(-14,60,21),(13,49,28)]:
        for i in range(5):
            a,b = x+rng.randrange(-2,3),z+rng.randrange(-2,3)
            p.box(a,0,b,a+1,h+rng.randrange(5),b+1,"basalt")
            p.box(a,0,b,a+1,rng.randint(1,5),b+1,"blackstone")
        p.box(x,2,z-2,x,10,z-2,"magma")
    for x,z in [(-5,39),(12,42),(-13,50),(-6,51),(2,40)]:
        p.box(x-1,0,z-1,x+1,1,z+1,"calcite")
        p.box(x,2,z,x,rng.randint(3,6),z,"amethyst_block")
        p.put(x+1,2,z,FIRE)
    for _ in range(34):
        x,z = rng.randint(-13,13),rng.randint(41,61)
        y = rng.randint(17,26)
        p.box(x,y,z,x,30,z,"smooth_basalt")
        p.put(x,y-1,z,"glowstone" if x%3==0 else "blackstone")


def crossing(p):
    # Broken track ends on the high west balcony.
    p.air(-14,8,36,-6,15,41)
    p.box(-14,6,36,-6,7,41,"spruce_planks")
    for x in (-14,-6):
        p.box(x,8,36,x,8,41,"spruce_fence")
        for z in (36,41):
            p.box(x,0,z,x,9,z,"stone_bricks")
            p.put(x,10,z,"lantern")
    p.box(-14,8,41,-6,8,41,"spruce_fence")
    p.box(-11,8,37,-11,8,40,"rail")
    p.put(-8,8,37,"barrel")
    p.put(-8,9,37,"lantern")
    p.box(-12,7,41,-8,7,46,"stone_bricks")
    p.air(-11,8,41,-9,12,46)
    p.box(-12,8,41,-12,8,46,"stone_brick_wall")
    p.box(-8,8,41,-8,8,42,"stone_brick_wall")
    # Three-wide flight across the lake. Stair state 1 rises toward -X.
    for x in range(-12,11):
        y = max(2,min(7,-x))
        p.box(x,y-1,42,x,y,46,"stone_bricks")
        if -7<=x<=-3:
            p.box(x,y,43,x,y,45,STAIRS.format(1))
        for z in (42,46):
            p.put(x,y+1,z,"stone_brick_wall")
            if x in (-12,-8,-1,5,10):
                p.box(x,0,z,x,y+1,z,DARK)
                p.put(x,y+2,z,"soul_lantern")
    p.box(10,3,42,10,3,46,"stone_brick_wall")
    p.box(6,2,46,10,2,52,DARK)
    p.air(7,3,46,9,8,52)
    for x in (6,10):
        p.box(x,3,46,x,3,49,"polished_blackstone_brick_wall")
    p.box(-3,1,49,10,2,53,DARK)
    p.box(-3,3,49,6,3,49,"polished_blackstone_brick_wall")
    p.box(-3,3,49,-3,3,53,"polished_blackstone_brick_wall")
    p.box(10,3,49,10,3,53,"polished_blackstone_brick_wall")
    for x in (-3,6,10):
        p.put(x,4,49,"soul_lantern")
    p.box(0,2,51,8,2,51,TRIM)
    p.box(8,2,46,8,2,51,TRIM)
    p.box(0,2,51,0,2,58,TRIM)


def temple(p):
    p.box(-12,0,54,12,2,73,DARK)
    p.box(-12,3,54,12,16,73,"chiseled_polished_blackstone")
    p.air(-10,3,56,10,15,71)
    p.air(-6,16,60,6,24,71)
    # Stepped portal, with the same split diamond echoed around the core.
    for half,top in [(3,9),(2,10),(1,11)]:
        p.air(-half,3,54,half,top,55)
    for s in (-1,1):
        for i in range(4):
            x = s*(4-i)
            p.box(x,9+i,53,x,10+i,53,TRIM)
        for i in range(4):
            p.box(-10+i,14+i,54,10-i,14+i,55,DARK)
        for x in (4*s,9*s):
            p.box(x-1,3,53,x+1,13,54,DARK)
            p.box(x,4,52,x,12,52,TRIM)
            for y in (4,8,12):
                p.put(x,y,52,FIRE)
                p.put(x,y+1,52,GOLD)
        for z in (58,63,69):
            x = 7*s
            p.box(x-1,3,z-1,x+1,4,z+1,GOLD)
            p.box(x,5,z,x,14,z,"polished_basalt")
            p.box(x-1,14,z-1,x+1,15,z+1,TRIM)
            p.box(x,6,z-1,x,9,z-1,FIRE)
        p.box(2*s,2,58,2*s,2,67,"red_glazed_terracotta")
        p.box(4*s,2,56,4*s,2,70,GOLD)
        for i in range(6):
            x = s*(1+min(i,5-i))
            p.box(x,4+2*i,66,x,5+2*i,66,TRIM)
            p.put(x,4+2*i,65,GOLD)
        p.put(4*s,3,65,"soul_lantern")
    p.box(-1,3,65,1,3,67,"crying_obsidian")
    p.box(0,4,66,0,36,66,"red_glazed_terracotta")
    p.put(0,2,59,GOLD)
    p.put(0,2,58,"lodestone")
    p.put(0,3,58,"ancient_debris")
    p.put(0,4,58,'lever ["lever_direction"="up_north_south","open_bit"=false]')
    # An abandoned survey station near the return arcade.
    p.put(-9,3,62,"cartography_table")
    p.put(-9,3,63,"barrel")
    p.put(-9,4,63,"lantern")


def return_path(p):
    # The east gallery climbs above the cavern then emerges over the camp.
    p.box(10,1,60,20,2,64,DARK)
    p.air(10,3,61,19,7,63)
    for z in (60,64):
        p.box(11,3,z,20,4,z,DARK)
    for z in range(13,65):
        y = min(12,z-13,max(2,44-z))
        p.air(16,y+1,z,20,y+5,z)
        p.box(16,-1 if z<32 else y-1,z,20,y,z,"stone_bricks")
        if z<=25 or 32<=z<=41:
            p.box(17,y,z,19,y,z,STAIRS.format(2 if z<=25 else 3))
        for x in (16,20):
            if x==16 and 61<=z<=63:
                continue
            p.put(x,y+1,z,"stone_brick_wall")
            if z%5==1:
                p.put(x,y+2,z,"lantern")
    p.box(16,3,64,20,3,64,"stone_brick_wall")
    p.box(11,2,62,18,2,62,TRIM)
    for z in (28,46,55,60):
        for x in (16,20):
            y = 12 if z==28 else 2
            p.box(x,y+1,z,x,y+5,z,"polished_basalt")
            p.put(x,y+4,z-1,FIRE)
        p.box(16,y+5,z,20,y+5,z,TRIM)
    p.air(15,13,17,21,49,28)
    p.box(16,13,25,16,13,28,"stone_brick_wall")
    p.box(20,13,25,20,13,28,"stone_brick_wall")
    p.box(16,12,25,20,12,28,"stone_bricks")
    p.box(17,12,25,19,12,25,STAIRS.format(2))


def plans():
    p = Plan()
    mountain(p)
    cavern(p)
    camp(p)
    mine(p)
    crossing(p)
    temple(p)
    return_path(p)
    checks = [(0,-1,3,"cobblestone"), (0,12,27,"rail"), (-10,7,39,"spruce_planks"),
              (0,2,44,"stone_bricks"), (0,4,58,"lever"), (0,36,66,"red_glazed_terracotta"),
              (18,12,27,"stone_bricks")]
    return {"wake": (p.lines, checks)}
