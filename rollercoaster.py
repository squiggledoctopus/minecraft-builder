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


def geode(p):
    # Line the inside before carving. Stagger the bands between chambers so
    # the reveal changes from violet to sapphire to rose on the return leg.
    for a,b,c,d,h in [(-45,54,-25,97,17),(-25,54,0,86,19),(1,62,25,86,17)]:
        for i,stone in enumerate(("crying_obsidian","amethyst_block","blue_ice",
                                  "purple_concrete","amethyst_block")):
            p.box(a,i*3,b,c,i*3+2,d,stone)
        p.box(a,15,b,c,h,d,"crying_obsidian")


def kingdom(p):
    # The outer cliffs double as the far walls of the first gallery.
    for i,stone in enumerate(("crying_obsidian","amethyst_block","blue_ice","amethyst_block")):
        p.box(-46,i*4,55,-46,i*4+3,90,stone)
        p.box(-43,i*4,53,-7,i*4+3,53,stone)
    # Backlit ribbons beside the rails. Keep the bed itself clear for power.
    for a,b,c,d in [(-41,64,-41,86),(-37,57,-13,57),(-10,60,-10,78),
                    (-7,81,19,81),(22,67,22,78)]:
        for side in (-1,1):
            u,v = (side,0) if a==c else (0,side)
            p.box(a+u,-1,b+v,c+u,-1,d+v,"sea_lantern")
            p.box(a+u,0,b+v,c+u,0,d+v,"cyan_stained_glass" if u else "magenta_stained_glass")

    # Cross the rider's line of sight just beyond each bend. A luminous
    # back wall silhouettes moving water, sealed behind tinted crystal.
    for x,z,dx,dz in [(-41,54,0,-1),(-5,57,1,0),(-10,85,0,1),
                       (25,81,1,0),(22,62,0,-1)]:
        def curtain(offset,width,low,high,block):
            a,b = x+dx*offset,z+dz*offset
            p.box(a-width*abs(dz),low,b-width*abs(dx),
                  a+width*abs(dz),high,b+width*abs(dx),block)
        curtain(1,3,0,12,"sea_lantern")
        curtain(0,3,0,12,"amethyst_block")
        curtain(-1,3,1,12,"light_blue_stained_glass")
        curtain(0,2,1,10,"air")
        curtain(0,2,11,11,"water")
        curtain(-1,2,12,12,"gold_block")
        curtain(-1,1,12,13,"pearlescent_froglight")
        for s in (-1,1):
            a,b = x-dx+3*s*dz,z-dz+3*s*dx
            p.box(a,0,b,a,10,b,"purpur_pillar")
            p.put(a,11,b,"ochre_froglight")

    # A sequence of pointed arches and suspended diamond hearts over the
    # eastbound straight. Leave the far window visible beneath each heart.
    for x in (-1,5,11):
        for s in (-1,1):
            z = 81+s*3
            p.box(x,0,z,x,6,z,"purpur_pillar")
            p.box(x,2,z,x,4,z,"pearlescent_froglight")
            for i in range(3):
                p.box(x,6+i,z-s*i,x,7+i,z-s*i,"gold_block")
            p.put(x,7,81+s,"magenta_stained_glass")
        p.box(x,8,81,x,10,81,"amethyst_block")
        p.put(x,7,81,"sea_lantern")
        p.put(x,6,81,"cyan_stained_glass")

    # Low, luminous mushroom groves with drooping turquoise fronds.
    for i,(x,z) in enumerate([(-38,84),(-44,66),(-31,60),(-22,60),(-14,62),
                              (-6,67),(-15,72),(-5,77),(3,74),(16,78),(19,67)]):
        h = 3+i%3
        p.box(x,0,z,x,h,z,"stripped_crimson_stem")
        p.box(x-2,h,z-1,x+2,h,z+1,"warped_wart_block")
        p.box(x-1,h,z-2,x+1,h,z+2,"warped_wart_block")
        p.box(x-1,h+1,z-1,x+1,h+1,z+1,"shroomlight")
        for s in (-1,1):
            p.box(x+s*2,h-2,z,x+s*2,h-1,z,"warped_wart_block")
            p.put(x+s,h-1,z+s,"verdant_froglight")
        p.box(x-1,0,z-1,x+1,0,z+1,"warped_nylium")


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
    # Three sealed galleries. Their different floor plans leave deep fins and
    # low connecting throats, with no daylight leaking through the mountainside.
    for left,right,front,back,top in [(-46,-26,52,98,19),(-26,0,52,87,20),(1,26,60,87,18)]:
        for y in range(0,top+1,9):
            p.box(left,y,front,right,min(top,y+8),back,"deepslate")
    p.box(-5,0,52,2,19,86,"smooth_basalt")
    # Taper the outer ridges over the chamber roofs, then carve the ride.
    for cx,cz,rx,rz,peak in [(-23,81,24,23,36),(9,76,23,20,30),(-31,63,16,14,30),
                             (-9,62,18,11,26),(-39,87,9,13,28)]:
        for y in range(16,peak,2):
            r = 1-(y-16)/(peak-12)
            w,d = round(rx*r),round(rz*r)
            for i in range(-w,w+1,4):
                length = max(1,round(d*sqrt(1-((i+1)/(w+2))**2)))
                rock = rng.choice(["smooth_basalt","tuff","andesite"]) if y<peak-4 else "calcite"
                x = cx+i
                p.box(x,y,cz-length,x+min(3,w-i),y+1,cz+length,rock)
                if y<peak-4 and rng.random()<.66:
                    p.box(x,y+1,cz-length,x+min(3,w-i),y+1,cz+length,"moss_block")
    geode(p)
    for a,b,c,d,h in [(-43,55,-39,96,10),(-43,55,-7,61,7),
                      (-13,55,-7,83,9),(-12,79,24,83,7),(20,63,24,83,7),
                      (21,63,38,67,6),(-44,92,-21,96,11)]:
        p.air(a,0,b,c,h,d)
    path = {(x,z) for x,y,z in route if y<5}
    for x,z,w,d,h in [(-37,76,8,13,16),(-28,59,13,5,14),(-12,69,11,11,18),
                      (4,78,11,7,16),(18,72,6,9,15)]:
        p.air(x-w,0,z-d,x+w,h-4,z+d)
        p.air(x-w+1,h-3,z-d+1,x+w-1,h-2,z+d-1)
        p.air(x-w+3,h-1,z-d+2,x+w-3,h,z+d-2)
        p.box(x-w,0,z-d,x+w,0,z+d,"crying_obsidian")
        for i in range(-w,w+1,3):
            for side in (-1,1):
                edge = z+side*d
                if (x+i,edge) in path:
                    continue
                p.box(x+i,0,edge,x+i,rng.randint(1,5),edge,"amethyst_block")
    # Open a five-wide mouth along the actual descent profile.
    for x,y,z in route:
        if z==94 and -38<=x<=5:
            p.air(x,y-1,92,x,y+5,96)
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
    # Backlit, tapered prisms with luminous cores and split tips.
    palette = [("purple_stained_glass","pearlescent_froglight","amethyst_block"),
               ("cyan_stained_glass","sea_lantern","blue_ice"),
               ("magenta_stained_glass","ochre_froglight","crying_obsidian")]
    for j,(x,z,h) in enumerate([(-35,80,15),(-38,69,11),(-44,75,9),(-26,60,13),
            (-20,55,9),(-15,68,17),(-6,73,13),(-14,76,9),(-2,77,14),
            (6,84,12),(11,76,10),(18,71,14),(24,75,8),(29,63,6)]):
        glass,light,base = palette[j%3]
        p.box(x-1,0,z-1,x+1,h-3,z+1,glass)
        p.box(x,0,z,x,h-1,z,light)
        p.box(x-1,0,z-1,x+1,2,z+1,base)
        p.put(x,h,z,glass)
        for side in (-1,1):
            top = rng.randint(3,h-2)
            p.box(x+side,1,z,x+side,top,z,base)
            p.put(x+side,top+1,z,light)
            if (x,z+2*side) in path:
                continue
            p.box(x,0,z+2*side,x,rng.randint(1,4),z+2*side,base)
    for x,z,h in [(-39,80,16),(-35,75,16),(-15,64,18),(-8,72,18),(3,77,16),(19,71,15)]:
        p.box(x-1,h-3,z-1,x+1,h+1,z+1,"amethyst_block")
        p.box(x,h-6,z,x,h-3,z,"pearlescent_froglight")
        p.put(x,h-7,z,"magenta_stained_glass")


def gardens(p):
    # Buttresses soften the exposed cliff, framing twin falls at the bridge.
    rng = Random(82)
    for x in range(-45,0,4):
        h = rng.randint(9,18)
        p.box(x,0,49,x+3,h,53,"tuff")
        p.box(x,0,48,x+2,h//2,51,"moss_block")
        p.box(x,h,49,x+3,h+1,52,"moss_block")
    for x in (-34,-13):
        # A sheer source lip, two vertical banks and a recessed stone catch pool.
        p.box(x-3,0,47,x+3,17,52,"dark_prismarine")
        p.box(x-2,1,47,x+2,17,50,"light_blue_stained_glass")
        p.air(x-1,1,48,x+1,17,49)
        p.box(x-1,0,48,x+1,0,49,"sea_lantern")
        p.box(x-1,17,48,x+1,17,49,"water")
    for x,y,z in [(-30,20,73),(-39,20,58),(-12,21,57),(17,19,65),(24,19,81),
                  (31,0,30),(38,0,35),(33,0,72),(19,0,23),(-31,0,26),(-20,0,20),
                  (23,0,15),(-9,0,9),(-32,0,8),(7,0,7)]:
        h = y+rng.randint(5,9)
        p.box(x,y,z,x,h,z,"stripped_crimson_stem")
        p.box(x-3,h-1,z-1,x+3,h,z+1,"warped_wart_block")
        p.box(x-1,h,z-3,x+1,h+1,z+3,"warped_wart_block")
        p.box(x-1,h+2,z-1,x+1,h+2,z+1,"nether_wart_block")
        p.put(x+2,h-2,z,"shroomlight")
        p.box(x-2,h-4,z,x-2,h-2,z,"warped_wart_block")


def reef(p):
    # Low coral gardens flank the rider. The transparent roof carries
    # another nine blocks of water over the train, right up to each end cap.
    p.box(-23,0,33,23,15,47,"glass")
    p.box(-22,0,34,22,0,46,"sand")
    p.air(-23,1,39,23,4,41)
    for z in (34,43):
        p.box(-22,1,z,22,14,z+3,"water")
    p.box(-22,6,38,22,14,42,"water")
    # Stagger the two banks so gaps frame coral across the tunnel.
    # Leave the centre low and put tall kelp at the edges of the station view.
    coral = ["brain_coral_block","bubble_coral_block","fire_coral_block",
             "horn_coral_block","tube_coral_block"]
    for side in (-1,1):
        z = 40+5*side
        for i,x in enumerate((-20,-14,-9,-3,4,10,15,20)):
            if side>0:
                x = -x
            height = (3,2,3,1,1,2,3,2)[i]
            colour = (i+side)%5
            p.box(x-1,1,z,x+1,1,z,coral[colour])
            p.box(x,1,z+side,x+1,height,z+side,coral[(colour+2)%5])
            p.box(x,2,z,x,height+1,z,coral[(colour+4)%5])
            p.put(x-1,1,z-side,coral[(colour+1)%5])
            p.put(x+1,1,z-side,"seagrass")
            p.put(x-2,1,z,"seagrass")
            p.put(x,0,z-side,"sea_lantern")
            if abs(x)>6:
                p.box(x+2,1,z+side,x+2,4+i%4,z+side,"kelp")
    # Illuminate the sand from the tunnel edge, leaving open water overhead.
    for x in (-17,-6,6,17):
        for z in (37,43):
            p.put(x,0,z,"sea_lantern")
    # Intermittent hoops emphasise the speed of the crossing.
    for x in (-23,-12,0,12,23):
        p.box(x,5,38,x,5,42,"dark_prismarine")
        p.put(x,5,40,"sea_lantern")
        if abs(x)!=23:
            continue
        for z in (38,42):
            p.box(x,1,z,x,4,z,"oxidized_copper")
            p.put(x,2,z,"sea_lantern")


def trestles(p,route):
    # Closely spaced pairs of luminous fins rush past the passenger as
    # the last straight dives. Leave the centre and the sky unobstructed.
    for x,y,z in route:
        if x==-44 and z in (44,36,29,23,18,14):
            p.box(x-2,y-2,z,x+2,y-2,z,"dark_prismarine")
            for side in (-2,2):
                p.box(x+side,y-1,z,x+side,y+2,z,"oxidized_copper")
                p.put(x+side,y+2,z,"sea_lantern")
                p.put(x+side,y+3,z,"gold_block")
    # Sink every pier to grade before carving the vaulted chambers.
    for i,(x,y,z) in enumerate(route):
        if i%7 or y<4 or (-24<=x<=24 and 32<=z<=48):
            continue
        if any(abs(a-x)<=1 and abs(c-z)<=1 and b<y-2 for a,b,c in route):
            continue
        p.box(x,0,z,x,y-2,z,"stripped_warped_stem")
        p.put(x,y-2,z,"shroomlight")
        if y>10:
            p.box(x-1,0,z,x+1,2,z,"dark_prismarine")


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
    for z in (26,29,32):
        p.put(0,0,z,"sea_lantern")
    for x in (-4,3):
        p.box(x,1,19,x,1,21,"spruce_planks")
        p.box(x,1,27,x,1,28,"spruce_planks")
    # Open bleachers on the approach, facing the finale.
    for i in range(4):
        p.box(10+2*i,0,8,11+2*i,i,18,"warped_planks")
        for z in (8,18):
            p.put(11+2*i,i+1,z,"shroomlight")
    # Fan out from a narrow approach into an octagonal jade sun court.
    p.air(-16,0,-29,16,29,2)
    p.box(-16,-1,-29,16,-1,2,"grass_block")
    p.box(-4,-1,-29,4,-1,16,"dark_prismarine")
    p.box(-11,-1,-15,11,-1,-3,"dark_prismarine")
    p.box(-8,-1,-18,8,-1,1,"dark_prismarine")
    p.box(-10,-1,-14,10,-1,-4,"oxidized_copper")
    p.box(-7,-1,-17,7,-1,0,"oxidized_copper")
    p.box(-3,-1,-29,3,-1,16,"prismarine_bricks")
    for r,material in [(6,"gold_block"),(5,"dark_prismarine"),(3,"sea_lantern"),(2,"warped_planks")]:
        p.box(-r,-1,-11,r,-1,-7,material)
        p.box(-2,-1,-9-r,2,-1,-9+r,material)
    p.put(0,-1,-9,"emerald_block")
    for x in range(-3,4):
        p.put(x,0,16,'sandstone_stairs ["weirdo_direction"=2,"upside_down_bit"=false]')
    p.box(-2,0,17,2,0,21,"prismarine_bricks")

    # Project the muzzle well ahead of the cheeks. Step successive layers
    # back towards the station so the face reads from below and in profile.
    p.box(-8,10,7,8,16,15,"dark_prismarine")
    p.box(-6,13,6,6,18,14,"warped_wart_block")
    p.box(-4,16,8,4,19,13,"oxidized_copper")
    p.box(-6,9,4,6,12,10,"oxidized_copper")
    p.box(-5,9,2,5,11,6,"warped_wart_block")
    p.box(-3,10,1,3,12,5,"oxidized_copper")
    p.box(-5,9,2,5,9,5,"gold_block")
    p.box(-5,9,6,5,9,13,"crimson_planks")
    p.box(-2,13,5,2,16,7,"oxidized_copper")
    p.box(-1,15,4,1,17,6,"gold_block")
    p.put(0,16,3,"sea_lantern")
    for s in (-1,1):
        def span(a,y,z,b,h,end,material):
            p.box(min(s*a,s*b),y,z,max(s*a,s*b),h,end,material)
        for z in (-23,-16,-2,6,14):
            p.put(3*s,-1,z,"sea_lantern")
        for z in (-14,-4):
            span(9,0,z,10,1,z+1,"warped_planks")
            span(9,2,z,10,2,z+1,"gold_block")
            span(9,3,z,10,3,z+1,"ochre_froglight")
        # Curving lower jaw, recessed gums and upward ivory teeth.
        span(6,0,6,9,13,14,"dark_prismarine")
        span(5,0,8,5,9,14,"crimson_planks")
        span(5,0,3,8,2,10,"oxidized_copper")
        span(4,0,2,6,1,6,"gold_block")
        span(5,2,5,5,3,6,"calcite")
        span(7,3,5,8,10,8,"warped_wart_block")
        # Broad roots taper inward to a single hooked tip.
        span(4,7,2,5,8,4,"quartz_block")
        span(4,5,2,4,6,3,"quartz_block")
        span(4,4,3,4,4,3,"calcite")
        span(3,8,6,3,8,7,"calcite")
        span(2,11,0,3,11,1,"black_concrete")
        # Slit pupils, luminous irises and raised, swept brows.
        span(3,12,5,8,16,8,"dark_prismarine")
        span(3,13,2,7,16,5,"ochre_froglight")
        span(5,13,2,5,16,2,"black_concrete")
        p.put(4*s,15,2,"sea_lantern")
        for i in range(3):
            span(2+2*i,15+i,2,3+2*i,16+i,5,"gold_block")
            span(3+2*i,16+i,4,4+2*i,17+i,7,"oxidized_copper")
        # Swept horns and flared cobra hood with overlapping gilded scales.
        for i in range(4):
            span(5+i,17+i*2,8+i,7+i,19+i*2,10+i,"gold_block")
            x = 8+2*i
            span(x,4+i*3,9+i,x+1,15+i,14,"dark_prismarine")
            span(x,6+i*3,8+i,x+1,15+i,9+i,"oxidized_copper")
            span(x,15+i,8+i,x+1,16+i,10+i,"gold_block")
            p.put(x*s,14+i,7+i,"sea_lantern")
        for y in (4,8,12):
            span(7,y,4,8,y+1,6,"gold_block")
            p.put(8*s,y+2,5,"sea_lantern")
        # Frame the emerald launch pedestal without blocking either platform.
        span(2,1,22,2,4,22,"dark_prismarine")
        p.put(s*2,3,21,"shroomlight")
        p.put(s,1,22,"gold_block")
    p.box(-2,5,22,2,5,22,"gold_block")
    p.put(0,5,22,"sea_lantern")


# Preserve the circuit's local coordinates while leaving room for the plaza.
APPROACH = 32


class StationPlan(Plan):
    @staticmethod
    def point(x, y, z):
        return Plan.point(x, y, z + APPROACH)


def plans():
    p = StationPlan()
    for y in range(0,66,3):
        p.air(-48,y,3,48,y+2,105)
    p.box(-48,-1,3,48,-1,105,"grass_block")
    route = list(track())
    trestles(p,route)
    crags(p,route)
    gardens(p)
    kingdom(p)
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
    p.put(0,0,21,"ochre_froglight")
    p.put(0,0,22,"lodestone")

    rails(p, route, compact=True)
    return {"ride": (p.lines, [(0,2,22+APPROACH,"lever"), (0,1,24+APPROACH,"golden_rail"), (0,1,30+APPROACH,"golden_rail")])}
