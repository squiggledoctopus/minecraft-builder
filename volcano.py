"""The Sleeping Giant. Floors are blocks underfoot, relative to the player."""
from math import atan2, cos, hypot, sin
from random import Random

from structure_plan import Plan

DARK = "polished_blackstone_bricks"
GOLD = "gilded_blackstone"
FIRE = "shroomlight"
WOOD = "spruce_log"
TRIM = "cut_copper"
STAIRS = 'stone_brick_stairs ["weirdo_direction"={},"upside_down_bit"=false]'
LEVER = 'lever ["lever_direction"="up_north_south","open_bit"=false]'


def mountain(p):
    rng = Random(82)
    for x in range(-40, 41, 8):
        p.air(x, 0, 3, min(x+7, 40), 49, 83)
    # Keep the original ground between outcrops instead of paving a pad.
    p.box(-4,-1,3,4,-1,15,"tuff")
    # Vertical outcrops, with ridges radiating from the vent.
    for x in range(-39,40,3):
        for z in range(5,83,3):
            angle = atan2(z-46,x)
            radius = hypot(x,(z-46)*.95)
            rib = 3*sin(7*angle) + 2*cos(11*angle)
            h = min(43,round(52-1.36*radius+rib)+rng.randint(-3,3))
            if z<32:
                h = min(h,round((z-12)*1.25)+rng.randint(-3,2))
            if h < 0:
                continue
            rock = rng.choice(["basalt","smooth_basalt","blackstone"] if h>24 else
                              ["deepslate","andesite","tuff","basalt"])
            if h<9 and (x+z)%4:
                rock = "cobblestone" if x%2 else "andesite"
            p.box(x-1,-1,z-1,x+1,h,z+1,rock)
            if rng.random()<.54 and z>=15:
                p.box(x,0,z-1,x+1,h+rng.randint(1,4),z,"basalt")
    # Fractured spurs with dark, cooled tongues between them.
    for angle in (.62,1.58,2.52,3.55,4.07,5.34,5.84):
        for r in range(10,37,2):
            x = round(r*cos(angle)+sin(r*.45))
            z = 46+round(r*sin(angle))
            h = max(0,round(46-1.19*r)+rng.randint(-2,3))
            p.box(x-1,-1,z-1,x+1,h,z+1,rng.choice(["basalt","blackstone","smooth_basalt","obsidian"]))
    for i in range(30):
        r = 8+sin(i*.84)+.6*cos(i*1.7)
        x,z = round(r*cos(i*.21)),46+round(r*sin(i*.21))
        h = rng.randint(42,48)
        if abs(x)<=4 or abs(z-46)<=3:
            h = min(h,43)
        p.box(x-1,33,z-1,x+1,h,z+1,"basalt")
        p.put(x,h+1,z,"magma" if i%3 else FIRE)
    for x,z in [(-8,46),(7,46),(-1,54)]:
        p.box(x,38,z,x,43,z,"basalt")
        p.put(x,44,z,"campfire")
        p.air(x,45,z,x,49,z)


def channels():
    """Cross sections from rim to basin, split around rocky islands."""
    for side in (-1,1):
        for direction in (-1,1,0):
            rows = []
            # A common head and terminal apron, with different bends on each face.
            bends = [0,1,2,2,3,4,4,5,6,6,6,6,7,8,9,10,10,9,9,10,10]
            if direction == 0:
                bends[2:8] = [1,2,3,3,4,5]
            elif direction == side:
                bends[13:18] = [7,8,8,9,9]
            for i,offset in enumerate(bends):
                y = max(5,41-2*i)
                width = 5 if 8<=i<=12 or i>=18 else 2+int(i%3==2)
                row = []
                for j in range(width):
                    if 9<=i<=11 and j==2:
                        continue
                    u = offset+j
                    x,z = (side*(4+u),46+direction*(7+i)) if direction else (side*(9+i),49+u)
                    row.append((x,y,z))
                rows.append(row)
            yield rows


def ravines(p):
    for rows in channels():
        for i,row in enumerate(rows):
            x,y,z = row[0]
            a,_,c = row[-1]
            # Trim the shoulders so the stream is visible from the valley.
            p.air(min(x,a)-1,y+8,min(z,c)-1,max(x,a)+1,49,max(z,c)+1)
            # Each bank rises above the preceding drop.
            p.box(min(x,a)-1,0,min(z,c)-1,max(x,a)+1,y+5,max(z,c)+1,
                  ("basalt","smooth_basalt","blackstone","obsidian")[i%4])
        for row in rows:
            for x,y,z in row:
                p.air(x,y,z,x,49,z)


def camp(p):
    p.air(-23,0,3,-7,15,14)
    p.box(-26,-1,4,-7,-1,14,"coarse_dirt")
    p.box(-14,-1,8,2,-1,10,"andesite")
    p.box(-8,-1,5,-3,-1,7,"coarse_dirt")
    p.box(-16,-1,10,-10,-1,14,"spruce_planks")
    p.box(-16,0,14,-10,2,14,"spruce_planks")
    for x in (-16,-10):
        for z in (10,14):
            p.box(x,0,z,x,3,z,WOOD)
    p.box(-17,4,10,-9,4,12,"dark_oak_planks")
    p.box(-17,3,13,-9,3,15,"dark_oak_planks")
    p.put(-10,3,11,'lantern ["hanging"=true]')
    p.put(-15,0,13,"furnace")
    p.put(-14,0,13,"crafting_table")
    p.put(-11,0,13,"chest")
    p.put(-10,0,9,"lantern")


def mine(p):
    # Stagger the short ascent and turn behind a rock spur.
    p.air(-3,0,3,3,15,14)
    for z in range(3,15):
        x = int(z>=9)+int(z>=12)
        y = max(-1,z-9)
        p.box(x-1,-1,z,x,y,z,"cobblestone")
        if y>=0:
            p.box(x-1,y,z,x,y,z,STAIRS.format(2))
    p.box(0,0,15,4,11,22,"tuff")
    p.box(-10,4,19,4,11,31,"deepslate")
    p.air(1,6,14,2,9,21)
    for x in (0,3):
        p.box(x,5,15,x,9,15,WOOD)
    p.box(0,9,15,3,9,15,WOOD)
    p.put(3,5,14,WOOD)
    p.put(3,6,14,"lantern")
    p.put(-2,0,8,"lantern")
    p.air(-6,6,20,2,8,21)
    p.air(-7,6,20,-5,10,26)
    p.air(-8,6,23,-4,9,25)
    p.box(-8,6,24,-8,8,24,"iron_ore")
    p.put(-7,6,25,"barrel")
    p.put(-7,7,25,"lantern")
    p.put(0,7,22,"glowstone")
    p.box(-6,6,21,-6,6,24,"rail")
    # The mine ends at a glazed fissure. A side cut descends past crystals.
    p.box(-7,6,27,-5,9,27,"glass")
    p.box(-7,6,28,-5,9,28,"lava")
    p.air(-4,6,24,-2,8,25)
    for i in range(3):
        x,y = -2+i,5-i
        p.air(x,y+1,24,x,y+4,25)
        p.box(x,y,24,x,y,25,STAIRS.format(1))
        p.put(x,y+1,26,"amethyst_block" if i!=1 else FIRE)
    p.air(1,3,24,4,6,27)
    p.air(3,3,26,5,7,30)
    p.air(0,3,29,4,5,31)
    p.air(-2,3,30,1,7,36)
    for x,z in [(4,27),(2,30),(-1,32)]:
        p.put(x,2,z,FIRE)
        p.put(x-1,2,z,"calcite")


def heart(p):
    # Low, lobed cave opening onto the exposed throat.
    p.box(-10,0,33,10,2,53,"blackstone")
    for x,z,w,d,h in [(0,37,4,3,8),(-4,41,3,4,10),(4,42,4,4,9),
                      (0,44,5,5,13),(0,46,3,3,22)]:
        p.air(x-w,3,z-d,x+w,h,z+d)
    for x,z,h in [(-6,39,7),(-5,44,6),(4,36,5),(6,45,8),(-3,47,9)]:
        p.box(x,3,z,x,h,z,"amethyst_block")
        p.put(x,2,z,FIRE)
        p.put(x,3,z-1,"calcite")
    for s in (-1,1):
        p.box(2*s,2,38,2*s,2,47,"red_glazed_terracotta")
        p.box(3*s,3,35,3*s,8,35,DARK)
        p.box(3*s,4,34,3*s,6,34,TRIM)
        p.put(3*s,7,34,FIRE)
        p.put(2*s,3,35,"soul_lantern")
        p.box(4*s,3,43,4*s,10,43,"polished_basalt")
        p.put(4*s,4,42,GOLD)
        p.put(4*s,5,42,"soul_lantern")
    p.box(-2,8,35,2,8,35,DARK)
    p.put(0,7,35,GOLD)
    p.put(-5,3,41,"chest")
    p.put(-5,3,42,"barrel")
    p.put(-5,4,42,"lantern")
    p.put(0,2,39,GOLD)
    p.put(0,2,38,"lodestone")
    p.put(0,3,38,"ancient_debris")
    p.put(0,4,38,LEVER)
    # A window into the live column, with the pulse on its near face.
    p.air(-3,12,43,3,38,50)
    p.box(-2,0,45,2,39,49,"glass")
    p.box(-2,0,45,2,3,49,"crying_obsidian")
    p.box(0,4,45,0,36,45,"red_glazed_terracotta")
    p.box(-6,39,40,6,40,52,"blackstone")
    p.air(-5,41,41,5,49,51)
    p.box(-1,4,46,1,40,48,"lava")
    # Asymmetric pool with a broken basalt shelf and small cooled islands.
    for z,(a,b) in enumerate([(-2,1),(-4,2),(-5,4),(-4,5),(-5,5),(-5,3),
                              (-3,4),(-4,5),(-3,4),(-1,4),(0,2)],41):
        p.box(a,40,z,b,40,z,"lava")
    for x,z,h in [(-4,41,2),(-5,42,1),(4,42,2),(-4,48,1),(3,49,1),(-2,50,2)]:
        p.box(x,40,z,x,40+h,z,"basalt")
        p.put(x,40+h,z,"magma")


def track():
    # Climb out of the mine, turn uphill twice, then take a level lap at
    # eye height above the rim. Leave the spiral inside the approach bend.
    for x in range(7,34):
        yield x,min(24,max(3,x-7)),42
    for z in range(43,65):
        yield 33,24+min(18,max(0,z-44)),z
    for x in range(32,11,-1):
        yield x,42+min(4,max(0,23-x)),64
    for z in range(63,33,-1):
        yield 12,46,z
    for x in range(11,-13,-1):
        yield x,46,34
    for z in range(35,59):
        yield -12,46,z
    for x in range(-11,9):
        yield x,46,58
    for z in range(59,77):
        yield 8,46-min(12,max(0,z-61)),z
    for x in range(7,-35,-1):
        yield x,34-min(21,max(0,4-x)),76
    for z in range(75,7,-1):
        yield -34,13-min(12,max(0,35-z)),z
    for x in range(-33,-17):
        yield x,1,8


def railway(p):
    route = list(track())
    # Cut the loading gauge first. The rim lap is above the rock.
    for i,(x,y,z) in enumerate(route):
        if z==42 and 0<x<26 and y<24:
            p.air(x,y,z-1,x,y+4,z+1)
        elif i%3==0 and y<46:
            p.air(x-1,y-1,z-1,x+1,49,z+1)
    # Powered rails relay power along each straight. Group level spans to
    # keep the four rotations inside the public function command budget.
    start = 0
    for i,(x,y,z) in enumerate(route):
        a,b,c = route[start]
        if i+1==len(route) or route[i+1][1]!=y or (route[i+1][0]!=a and route[i+1][2]!=c):
            p.box(min(a,x),b-1,min(c,z),max(a,x),y-1,max(c,z),DARK)
            start = i+1
    cuts = {(x,z) for rows in channels() for row in rows for x,_,z in row}
    for i,(x,y,z) in enumerate(route):
        # Span the ravines and the lower track at the crossover.
        if i%7==0 and y>2 and (x,z) not in cuts and (x,z)!=(12,42):
            p.box(x,0,z,x,y-2,z,"polished_basalt")
            p.put(x,y-2,z,FIRE)
        if i<len(route)-7 and i%5==0:
            p.put(x,y-1,z,"redstone_block")
    p.put(6,3,42,DARK)
    # Keep both sides of the raised brakes open. A dismount can place
    # the rider at the base of the rail bed, one below its top.
    p.air(-25,0,6,-17,3,7)
    p.air(-25,0,9,-17,3,12)
    p.put(-17,1,8,DARK)
    p.put(-17,2,8,"lantern")
    # Ordinary curves between powered runs. The last six rails are brakes.
    east,west,south,north = (1,0),(-1,0),(0,1),(0,-1)
    bends = [set(pair) for pair in [(south,east),(south,west),(north,west),(north,east)]]
    for i,(x,y,z) in enumerate(route):
        neighbours = route[max(0,i-1):i+2]
        ends = {(a-x,c-z) for a,b,c in neighbours if (a,c)!=(x,z)}
        direction = int(east in ends or west in ends)
        if ends in bends:
            direction = 6+bends.index(ends)
        for a,b,c in neighbours:
            if b>y:
                direction = 2+[east,west,north,south].index((a-x,c-z))
        rail = "rail" if direction>=6 or i==len(route)-7 else "golden_rail"
        p.put(x,y,z,f'{rail} ["rail_direction"={direction}]')
    p.put(7,2,40,"lodestone")
    p.put(7,3,40,"gold_block")
    p.put(7,4,40,LEVER)
    p.box(4,2,40,6,2,40,TRIM)
    p.put(7,3,39,FIRE)


def plans():
    p = Plan()
    mountain(p)
    camp(p)
    mine(p)
    ravines(p)
    heart(p)
    railway(p)
    checks = [(0,-1,3,"cobblestone"), (3,6,14,"lantern"), (0,4,38,"lever"),
              (0,36,45,"red_glazed_terracotta"), (0,40,46,"lava"),
              (7,3,42,"golden_rail"), (-18,1,8,"golden_rail")]
    return {"wake": (p.lines, checks)}
