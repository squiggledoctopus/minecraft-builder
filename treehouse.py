"""The Lost Canopy. Local X runs across the entrance, Z along the path."""
from structure_plan import Plan

BARK = "spruce_log"
WOOD = "oak_planks"
BEAM = "oak_log"
DARK = "dark_oak_planks"
MOSS = "moss_block"
LIGHT = "shroomlight"
RAIL = "oak_fence"
LEAF = 'azalea_leaves ["persistent_bit"=true,"update_bit"=false]'
BLOOM = 'azalea_leaves_flowered ["persistent_bit"=true,"update_bit"=false]'
VINE = 'cave_vines_head_with_berries ["growing_plant_age"=25]'
HANG = 'lantern ["hanging"=true]'
HOMES = [(-1, 0, 8, "green_carpet"), (1, 0, 17, "red_carpet"), (0, -1, 26, "blue_carpet")]


class CanopyPlan(Plan):
    """Hang vines last, skipping sites reclaimed by later construction."""

    def __init__(self):
        super().__init__()
        self.vines = {}  # Preserve placement order for reproducible packaging.

    def put(self, x, y, z, block):
        if block == VINE:
            self.vines[x,y,z] = None
        else:
            self.vines.pop((x,y,z), None)
            super().put(x,y,z,block)

    def box(self, x, y, z, a, b, c, block):
        for i,j,k in list(self.vines):
            if x <= i <= a and y <= j <= b and z <= k <= c:
                del self.vines[i,j,k]
        super().box(x,y,z,a,b,c,block)

    def hang_vines(self):
        for point in self.vines:
            super().put(*point, VINE)


def limb(p, start, end, radius):
    """Overlapping knots along a diagonal. Narrow the tips of larger boughs."""
    dx, _, dz = delta = [b-a for a,b in zip(start,end)]
    steps = max(abs(n) for n in delta)//2 + 1
    axis = "x" if abs(dx) > abs(dz) else "z"
    for i in range(steps+1):
        x,y,z = [a+round(n*i/steps) for a,n in zip(start,delta)]
        r = max(1, radius-i*radius//steps)
        p.box(x-r, max(0,y-r), z-r, x+r, y+r, z+r, f'oak_log ["pillar_axis"="{axis}"]')
        if i%2 == 0:
            p.box(x-r, y+r+1, z, x+r, y+r+1, z+r, MOSS if y < 8 else LEAF)


def crown(p, x, y, z, size):
    # Offset, overlapping lobes, with scalloped edges and trailing berries.
    for i,(dx,dy,dz,r) in enumerate([(0,0,0,size), (2,2,-1,size-2), (-2,1,2,size-2)]):
        a,b,h = x+dx,z+dz,y+dy
        for j in range(min(3,r+1)):
            p.box(a-r+j,h-1,b-r+min(2,r)-j,a+r-j,h+1,b+r-min(2,r)+j,LEAF)
        p.box(a-r+1,h+2,b-r+1,a+r-1,h+2,b+r-1,BLOOM if i==1 else LEAF)
    if size >= 5:
        for i,(dx,dz) in enumerate(((size-2,-2),(-size+2,1),(1,size-2),(-1,-size+2))):
            a,b = x+dx,z+dz
            p.box(a-1,y-2,b-2,a+1,y,b+2,LEAF)
            p.box(a-2,y-2,b-1,a+2,y,b+1,BLOOM if i%2 else LEAF)
            p.box(a,y-4-i%3,b,a,y-3,b,LEAF)
            p.put(a,y-5-i%3,b,VINE)
    for dx,dz in ((size-1,0),(-size+1,1),(0,size-1)):
        p.put(x+dx,y-2,z+dz,BLOOM)
        p.put(x+dx,y-3,z+dz,VINE)


def tree(p):
    for y in range(0,49,10):
        p.air(-28,y,3,28,min(48,y+9),59)
    p.box(-28,-1,3,28,-1,59,"grass_block")
    # Buttresses bend outwards, leaving the central approach and pool free.
    for x,z in [(-23,16),(-9,9),(20,13),(25,36),(16,51),(-4,54),(-25,44),(-16,52)]:
        bend = (x//2,4,31+(z-31)//2)
        limb(p,(x//4,13,31+(z-31)//4),bend,3)
        limb(p,bend,(x,0,z),2)
        crown(p,x,3,z,3)
    for low,high,r in [(0,6,11),(7,13,10),(14,24,9),(25,34,8)]:
        for j in range(r-6+1):
            p.box(-r+j,low,25-j,r-j,high,37+j,BARK)
    for x,z,h in [(-7,24,24),(7,25,30),(-8,36,19),(7,38,33),(-3,39,29),(4,23,23)]:
        p.box(x-1,1,z-1,x+1,h,z+1,BEAM)
        crown(p,x,h,z,4)
    for dx,dz,h,_ in HOMES:
        limb(p,(5*dx,max(2,h-9),30+5*dz),(21*dx,h-2,30+21*dz),3)
    # Forks behind and between the homes. Keep the sky clear over the lookout.
    for x,y,z,r in [(-21,22,32,7),(-18,26,17,7),(-11,34,12,6),
                    (16,33,27,6),(21,30,37,7),(15,39,15,7),
                    (-19,29,45,7),(20,23,49,6),(8,36,50,8),
                    (-9,44,47,8),(-22,38,36,6),(3,42,14,7),
                    (-5,41,20,6),(21,38,31,6),(-16,42,39,6)]:
        joint = (x//2,y-8,31+(z-31)//2)
        limb(p,(0,min(30,y-16),31),joint,3)
        limb(p,joint,(x,y,z),2)
        crown(p,x,y,z,r)


def trunk(p):
    p.air(-6,0,25,6,35,37)
    # Enclosed switchback. Open only the landing that meets each floor.
    for z in (34,36,38):
        p.box(-6,0,z,6,36,z,BARK)
    for x in (-7,7):
        p.box(x,0,34,x,36,38,BARK)
    for i,h in enumerate((-1,8,17,26,35)):
        p.box(-6,h,25,6,h,33,WOOD)
        a = -6 if i%2 == 0 else 5
        p.box(a,h,34,a+1,h,37,WOOD)
        p.air(a,h+1,34,a+1,h+4,37)
        p.put(a,h,34, LIGHT)
        p.put(a+1,h+4,37,LIGHT)
        if i < 4:
            z = 35 if i%2 == 0 else 37
            for j in range(9):
                x = (j-4)*(1 if i%2 == 0 else -1)
                p.put(x,h+j+1,z,f'spruce_stairs ["weirdo_direction"={i%2},"upside_down_bit"=false]')
                if j%3 == 1:
                    p.put(x,h+j+3,36,LIGHT)
            for x in (-5,5):
                p.box(x,h+1,26,x,h+8,26,BEAM)
                p.put(x,h+3,26,LIGHT)

            for x in (-3,3):
                p.box(x,h+7,25,x,h+7,33,BARK)
                p.put(x,h+6,28,HANG)
                p.put(x,h+6,32,HANG)
                p.air(x-1,h+2,20,x+1,h+4,23)
                p.box(x-1,h+2,24,x+1,h+4,24,"glass")
                p.box(x-1,h+1,23,x+1,h+1,23,MOSS)
                p.put(x,h+2,23,"flowering_azalea")
            p.box(-4,h+1,33,-2,h+2,33,"bookshelf")
            p.put(4,h+1,33,"barrel")
            p.put(3,h+1,33,"crafting_table")
            p.put(3,h+2,33,"lantern")
    # Cover the stairwell beside the last landing.
    p.box(-4,35,34,6,35,36,WOOD)
    p.box(0,35,37,6,35,37,WOOD)
    p.box(-4,36,34,-4,36,36,RAIL)
    p.box(-4,36,36,0,36,36,RAIL)
    p.put(0,36,37,RAIL)
    p.air(-6,36,34,-5,39,37)
    p.box(-7,36,34,-7,36,38,RAIL)
    p.box(-6,36,38,6,36,38,RAIL)
    p.air(-2,0,3,2,4,25)
    p.box(-1,-1,3,1,-1,25,"spruce_planks")
    for x in (-2,2):
        for z in (5,10,15,20,24):
            p.put(x,0,z,BEAM)
            p.put(x,1,z,"lantern")
        p.box(x,0,21,x,4,21,DARK)
    p.box(-2,4,21,2,4,21,DARK)
    p.put(0,3,21,HANG)
    p.box(-6,0,28,-6,2,31,"bookshelf")
    p.put(-5,0,30,"enchanting_table")
    p.put(5,0,29,'chest ["minecraft:cardinal_direction"="west"]')
    p.put(5,0,30,'furnace ["minecraft:cardinal_direction"="west"]')
    p.box(-2,0,27,2,0,28,"green_carpet")


def lift(p):
    p.box(-1,0,30,1,39,32,"glass")
    for h in (-1,8,17,26):
        p.put(0,h,29,"emerald_block")
        p.box(-1,h+1,30,-1,h+3,30,LIGHT)
        p.box(0,h+1,30,0,h+3,30,'wall_sign ["facing_direction"=5]')
    # Surface flush with the lookout floor. Leave room to bob up and exit.
    p.put(0,35,29,"emerald_block")
    p.put(0,35,30,"emerald_block")
    p.air(0,36,30,0,39,31)
    p.box(0,0,31,0,35,31,"water")
    p.put(0,-1,31,"soul_sand")


def home(p,dx,dz,h,rug):
    # Across the bridge and out from the trunk, in local house coordinates.
    def pos(u,d):
        return dx*d-dz*u, 30+dz*d+dx*u

    def box(a,y,b,c,top,d,material):
        x,z = pos(a,b)
        X,Z = pos(c,d)
        p.box(min(x,X),h+y,min(z,Z),max(x,X),h+top,max(z,Z),material)

    def put(u,y,d,material):
        x,z = pos(u,d)
        p.put(x,h+y,z,material)

    box(-6,1,14,6,11,26,"air")
    box(-2,1,6,2,5,15,"air")
    box(-2,0,6,2,0,15,"spruce_planks")
    box(-6,0,14,6,0,26,WOOD)
    box(-6,1,26,6,1,26,RAIL)
    for s in (-1,1):
        box(6*s,1,14,6*s,1,26,RAIL)
        box(s*2,1,14,s*6,1,14,RAIL)
        box(s*2,1,7,s*2,1,14,RAIL)
        for d in (8,13):
            box(s*2,1,d,s*2,4,d,BARK)
            put(s*2,5,d,"lantern")
        for d in (15,20,25):
            put(6*s,1,d,BARK)
            put(6*s,2,d,"lantern")
        for d in (17,18,22,23):
            put(6*s,0,d,MOSS)
            put(6*s,1,d,RAIL)
            put(6*s,2,d,BLOOM)
            put(6*s,-1,d,VINE)
    box(-4,1,16,4,5,24,"spruce_planks")
    box(-3,1,17,3,5,23,"air")
    for s in (-1,1):
        box(4*s,2,18,4*s,4,22,"glass")
        for d in (16,24):
            box(4*s,1,d,4*s,6,d,BARK)
            box(s*2,2,d,s*3,4,d,"glass")
            put(s*3,1,d-1 if d==16 else d+1,BLOOM)
        box(s*4,-2,16,s*4,-1,24,BARK)
        box(s*4,-1,15,s*4,-1,25,DARK)
        box(s*2,5,15,s*2,7,15,"iron_chain")
        put(s*2,4,15,HANG)
        for d in (17,23):
            put(5*s,4,d,"iron_chain")
            put(5*s,3,d,HANG)
        box(s*2,1,25,s*3,1,25,MOSS)
        put(s*2,2,25,"poppy")
        put(s*3,2,25,"oxeye_daisy")
    box(-1,1,16,1,3,16,"air")
    box(-1,2,24,1,4,24,"glass")
    for j in range(5):
        box(j-4,6+j,16,4-j,6+j,24,WOOD)
        if j<4:
            box(j-3,6+j,17,3-j,6+j,23,"air")
        for u in (j-5,5-j):
            box(u,5+j,15,u,5+j,25,DARK)
    box(0,10,15,0,10,25,MOSS)
    for d in (16,24):
        box(-1,7,d,1,8,d,"glass")
        put(0,9,d,LIGHT)
    # Planted eaves and pendant lights beneath the outlying corners.
    for s in (-1,1):
        for d,length in [(15,2),(25,4)]:
            box(5*s,-length,d,5*s,-1,d,"iron_chain")
            put(5*s,-length-1,d,HANG)
        box(s*4,7,19,s*4,7,21,LEAF)
        put(s*4,8,20,BLOOM)
        put(s*5,6,20,LEAF)
    for d in (18,22):
        box(-3,6,d,3,6,d,BARK)
        put(0,5,d,HANG)
    for u in (-3,3):
        box(u,1,19,u,2,21,"bookshelf" if u<0 else "barrel")
    put(2,1,23,"crafting_table")
    put(-2,1,23,'chest ["minecraft:cardinal_direction"="south"]')
    # Garden cottage, smithy and cartographer’s loft.
    station = {8: "composter", 17: "smithing_table", 26: "cartography_table"}[h]
    put(-2,1,17,station)
    put(2,1,17,MOSS)
    put(2,2,17,"flowering_azalea")
    box(-1,1,18,1,1,18,rug)
    x,z = pos(0,20)
    p.lines.append(f"structure load squiggle:beds_north {p.point(x-1,h+1,z-1)}")


def summit(p):
    p.air(-8,36,22,8,44,39)
    p.box(-8,35,22,8,35,39,WOOD)
    for x in (-8,8):
        p.box(x,36,22,x,36,39,RAIL)
        for z in (22,30,39):
            p.box(x,36,z,x,38,z,BARK)
            p.put(x,39,z,"lantern")
    for z in (22,39):
        p.box(-7,36,z,7,36,z,RAIL)
    for x in (-6,6):
        p.box(x,36,24,x,36,26,'spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]')
        p.put(x,36,23,BLOOM)


def falls(p):
    # A single suspended source, with an unobstructed drop into a lined basin.
    p.air(7,0,16,15,5,24)
    p.air(10,6,19,12,35,21)
    p.box(7,-2,16,15,-1,24,"mossy_cobblestone")
    for i in range(2):
        p.box(8+i,-1,18-i,14-i,-1,22+i,"water")
    for z in (16,24):
        p.box(7,0,z,15,0,z,MOSS)
    for x in (7,15):
        p.box(x,0,17,x,0,23,"mossy_cobblestone")
    for x,z in [(8,17),(14,17),(14,23),(8,23),(7,20),(15,20)]:
        p.put(x,0,z,MOSS)
        p.put(x,1,z,"flowering_azalea")
        p.put(x,-1,z,LIGHT)
    for x in (8,14):
        p.put(x,0,16,BEAM)
        p.put(x,1,16,"lantern")
    p.box(7,35,19,12,35,22,MOSS)
    p.box(9,35,22,10,35,22,BLOOM)
    p.put(8,36,21,"flowering_azalea")
    p.box(10,35,19,12,35,21,LIGHT)
    # Removing a temporary floor updates the still source from below.
    # Leave all four sides sealed so the only flow is into the basin.
    p.put(11,34,20,"stone")
    p.put(11,35,20,"water")
    p.put(11,34,20,"air")


def plans():
    p = CanopyPlan()
    tree(p)
    summit(p)
    trunk(p)
    for args in HOMES:
        home(p,*args)
    falls(p)
    lift(p)
    p.hang_vines()
    checks = [(0,-1,31,"soul_sand"), (11,34,20,"air"), (0,35,23,WOOD),
              (0,-1,3,"spruce_planks"), (3,0,33,"crafting_table")]
    for dx,dz,h,_ in HOMES:
        checks += [(dx*20-1,h+1,29+dz*20,"bed"), (dx*20,h,30+dz*20,WOOD)]
    return {"grow": (p.lines, checks)}
