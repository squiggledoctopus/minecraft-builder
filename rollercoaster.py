"""The Sky Serpent. Waypoints are level turns with straight ramps between."""
from structure_plan import Plan
from railway import rails, foundation
from random import Random
from math import sqrt

LEVER = 'lever ["lever_direction"="up_north_south","open_bit"=false]'


def track():
    x,y,z = 0,1,24
    yield x,y,z
    # Destination and number of level blocks before each ramp.
    for a,b,c,lead in [
        (41,34,24,4), (41,60,94,5), (-41,6,94,12),
        (-41,1,57,4), (-10,1,57,0), (-10,1,81,0),
        (22,1,81,0), (22,1,65,0), (36,1,65,0),
        (36,1,40,0), (-38,1,40,0), (-38,17,18,3),
        (-26,17,18,0), (-26,41,88,4), (29,41,88,0),
        (29,31,50,12), (-44,23,50,20), (-44,11,12,16),
        (-16,1,12,8), (-16,1,30,0), (0,1,30,0)
    ]:
        n = abs(a-x)+abs(c-z)
        assert (a==x or c==z) and (y==b or 2<=lead<=n-abs(b-y)-2)
        for i in range(1,n+1):
            h = min(abs(b-y),max(0,i-lead))
            yield x+(a-x)*i//n, y+(h if b>y else -h), z+(c-z)*i//n
        x,y,z = a,b,c


def crags(p,route):
    # Overlapping stepped contours with asymmetric shoulders around the plunge.
    rng = Random(79)
    # Fold two lower ridges over the turns. Leave a skylight between the galleries.
    for z in range(53,100,3):
        rise = min(19,9+(z-53)*2,10+(100-z)*2)
        edge = rng.randint(-48,-46)
        p.box(edge,0,z,-24,rise-5,z+2,"tuff")
        p.box(edge+1,rise-4,z,-27,rise-2,z+2,"stone")
        p.box(edge+2,rise-1,z,-30,rise+rng.randrange(3),z+2,"moss_block")
    for x in range(-28,0,4):
        front = rng.randint(51,53)
        p.box(x,0,front,x+3,7,75,"andesite")
        p.box(x,8,front+2,x+3,12,74,"stone")
        p.box(x,13,front+3,x+3,rng.randint(14,17),72,"moss_block")
    for cx,cz,rx,rz,peak in [(-23,81,24,23,34),(9,76,29,20,24),(-31,63,16,14,20)]:
        for y in range(0,peak,2):
            r = 1-y/(peak+4)
            w,d = round(rx*r),round(rz*r)
            for i in range(-w,w+1,4):
                length = max(1,round(d*sqrt(1-((i+1)/(w+2))**2)))
                rock = rng.choice(["stone","andesite","tuff","stone"]) if y<peak-6 else "calcite"
                x = cx+i
                p.box(x,y,cz-length,x+min(3,w-i),y+1,cz+length,rock)
                if y<peak-6 and rng.random()<.72:
                    p.box(x,y+1,cz-length,x+min(3,w-i),y+1,cz+length,"moss_block")
    # Low throats alternate with tall galleries. Retain several rock fins.
    for a,b,c,d,h in [(-44,54,-38,96,11),(-44,54,-7,61,6),
                      (-14,55,-6,84,8),(-12,77,25,85,6),(18,62,38,83,7),
                      (-44,66,-28,84,14),(-27,56,-6,65,10),(-16,71,7,85,14)]:
        p.air(a,0,b,c,h,d)
    for z in (59,73,91):
        p.air(-48,3,z,-43,8,z+1)
    for x,y,z in route:
        if z==94 and -38<=x<=5:
            p.air(x,y-1,92,x,y+5,96)
        if x==-41 and y>1:
            p.air(-43,y-1,z,-39,y+4,z)
    # The plunge dives between the serpent's fangs. Keep the centre five wide.
    p.box(-24,17,89,-18,20,99,"dark_prismarine")
    p.box(-20,19,90,-17,21,98,"oxidized_copper")
    p.box(-19,20,92,-16,21,96,"warped_planks")
    for s in (-1,1):
        cheek = 94+s*4
        p.box(-23,6,cheek-1,-19,17,cheek+1,"dark_prismarine")
        p.box(-18,10,cheek,-18,17,cheek,"gold_block")
        p.box(-17,20,cheek,-17,21,cheek,"shroomlight")
        p.put(-16,21,cheek,"black_concrete")
        p.box(-21,21,cheek,-21,24,cheek,"gold_block")
        p.box(-23,24,cheek,-22,24,cheek,"gold_block")
        p.box(-19,12,94+s*3,-19,16,94+s*3,"calcite")
        p.put(-35,9,94+s*2,"sea_lantern")
    # Split geodes framing the bends. No crystal sits on the rail centreline.
    for j,(x,z) in enumerate([(-38,78),(-37,71),(-43,64),(-24,60),(-19,59),
                             (-13,68),(-7,73),(-13,78),(-4,84),(4,78),(13,83),
                             (19,77),(24,69),(28,63),(33,60)]):
        h = rng.randint(4,9)
        for k in (-1,0,1):
            top = h if k==0 else rng.randint(2,h-1)
            p.box(x+k,0,z,x+k,top,z,"amethyst_block" if j%2 else "blue_ice")
            p.put(x+k,top,z,"pearlescent_froglight" if j%2 else "sea_lantern")
        p.put(x,1,z+1,"crying_obsidian")


def reef(p):
    # Seal the shell and the full glass tube before filling the three reservoirs.
    p.box(-23,0,33,23,10,47,"glass")
    p.box(-22,0,34,22,0,46,"sandstone")
    p.air(-23,1,39,23,4,41)
    for z in (34,43):
        p.box(-22,1,z,22,9,z+3,"water")
    p.box(-22,6,38,22,9,42,"water")
    for x in range(-20,21,5):
        for z in (35,45):
            p.put(x,0,z,"sea_lantern")
            p.put(x-1,1,z,"seagrass")
            h = 2+(x+z)%4
            p.box(x+1,1,z,x+1,h,z,"warped_wart_block")
            p.put(x,1,z,"brain_coral_block" if x%2 else "bubble_coral_block")
            p.put(x+1,h+1,z,"fire_coral_block")
        p.put(x,5,40,"sea_lantern")


def trestles(p,route):
    # Stop at the mountainside and skip the rail crossings and aquarium.
    for i,(x,y,z) in enumerate(route):
        if i%7 or y<4 or (-24<=x<=24 and 32<=z<=48):
            continue
        if any(abs(a-x)<=1 and abs(c-z)<=1 and b<y-2 for a,b,c in route):
            continue
        foot = 0
        if 52<=z and -44<=x<37:
            # Leave the cavern clear beneath the upper viaduct.
            if y<23:
                continue
            foot = 16
        p.box(x,foot,z,x,y-2,z,"stripped_warped_stem")
        p.put(x,y-2,z,"shroomlight")
        if y>foot+10:
            p.box(x-1,foot,z,x+1,foot+2,z,"dark_prismarine")


def pavilion(p):
    # Open-sided jade platform, flared eaves and a pair of gilded horns.
    p.box(-8,0,17,7,0,32,"warped_planks")
    for x in (-7,6):
        for z in (18,26,32):
            p.box(x,1,z,x,6,z,"stripped_warped_stem")
            p.put(x,5,z,"shroomlight")
            p.put(x,1,z,"gold_block")
    for i in range(5):
        p.box(-9+i,6+i,16+i,8-i,6+i,27-i,"dark_prismarine")
        p.box(-8+i,6+i,17+i,7-i,6+i,26-i,"oxidized_copper")
        for x in (-9+i,8-i):
            p.put(x,7+i,16+i,"gold_block")
    p.air(4,6,23,9,10,25)
    p.box(-3,10,20,2,10,22,"gold_block")
    p.box(-2,10,17,1,12,22,"dark_prismarine")
    p.box(-2,10,15,1,10,16,"warped_planks")
    for x in (-2,1):
        p.put(x,11,16,"shroomlight")
        p.put(x,9,15,"calcite")
        p.box(x,13,20,x,14,20,"gold_block")
        p.put(x,14,21,"gold_block")
    for z in (17,21,26,29,32):
        p.put(0,0,z,"sea_lantern")
    for x in (-4,3):
        p.box(x,1,19,x,1,21,"spruce_planks")
        p.box(x,1,27,x,1,28,"spruce_planks")
    # Open bleachers on the approach, facing the finale.
    for i in range(4):
        p.box(10+2*i,0,8,11+2*i,i,18,"warped_planks")
        for z in (8,18):
            p.put(11+2*i,i+1,z,"shroomlight")
    for x in (-3,3):
        for z in (6,11,15):
            p.box(x,0,z,x,1,z,"dark_prismarine")
            p.put(x,2,z,"shroomlight")


def plans():
    p = Plan()
    for y in range(0,66,3):
        p.air(-48,y,3,48,y+2,105)
    p.box(-48,-1,3,48,-1,105,"grass_block")
    route = list(track())
    trestles(p,route)
    crags(p,route)
    pavilion(p)
    reef(p)
    foundation(p,route,"dark_prismarine")
    for i,(x,y,z) in enumerate(route):
        if i%5==0 and i<len(route)-7:
            p.put(x,y-1,z,"redstone_block")

    p.put(-1,1,24,"dark_prismarine")
    p.put(1,1,30,"dark_prismarine")
    p.put(0,1,22,"emerald_block")
    p.put(0,2,22,LEVER)
    p.box(-5,0,18,5,0,23,"smooth_stone")
    p.put(0,0,22,"lodestone")
    p.box(-8,0,25,5,0,29,"smooth_stone")
    rails(p, route)
    return {"ride": (p.lines, [(0,2,22,"lever"), (0,1,24,"golden_rail"), (0,1,30,"golden_rail")])}
