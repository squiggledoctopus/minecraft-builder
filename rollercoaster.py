"""The Sky Serpent. Waypoints are level turns with straight ramps between."""
from structure_plan import Plan
from railway import rails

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


def plans():
    p = Plan()
    for y in range(0,66,3):
        p.air(-48,y,3,48,y+2,105)
    p.box(-48,-1,3,48,-1,105,"grass_block")
    route = list(track())
    for i,(x,y,z) in enumerate(route):
        if i%5==0 and i<len(route)-7:
            p.put(x,y-1,z,"redstone_block")
        else:
            p.put(x,y-1,z,"dark_prismarine")
    p.put(-1,1,24,"dark_prismarine")
    p.put(1,1,30,"dark_prismarine")
    p.put(0,0,22,"lodestone")
    p.put(0,1,22,"emerald_block")
    p.put(0,2,22,LEVER)
    p.box(-5,0,18,5,0,23,"smooth_stone")
    p.put(0,0,22,"lodestone")
    p.box(-8,0,25,5,0,29,"smooth_stone")
    rails(p, route)
    return {"ride": (p.lines, [(0,2,22,"lever"), (0,1,24,"golden_rail"), (0,1,30,"golden_rail")])}
