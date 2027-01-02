"""Sky Trials. A square spiral rising nine blocks per quarter turn."""
from structure_plan import Plan

LIGHT = "sea_lantern"
SUN = "ochre_froglight"
GOLD = "gold_block"
MARBLE = "quartz_block"
MOSS = "mossy_stone_bricks"
ROCK = "deepslate_bricks"
ICE = "blue_ice"
LEAF = 'azalea_leaves_flowered ["persistent_bit"=true,"update_bit"=false]'
STAIR = 'stone_brick_stairs ["weirdo_direction"=2,"upside_down_bit"=false]'
STONE = "stone_bricks"
RAIL = "stone_brick_wall"
BASES = (MOSS, "packed_ice", "polished_blackstone_bricks", MARBLE)
TRIM = ("jungle_planks", "snow", "cracked_deepslate_bricks", "purpur_block")
# Each landing gives its lateral offset, half width and length along the run.
LANES = (
    ((0,2,3),(0,1,2),(1,1,2),(2,2,3),(1,1,2),(0,0,3),(-1,1,2),(-1,2,3),(0,1,2),(0,2,2)),
    ((0,1,2),(-1,1,2),(-2,1,2),(-2,2,2),(0,1,2),(1,0,2),(2,1,2),(1,2,2),(0,0,2),(-1,1,2),(0,2,2)),
    ((-2,1,3),(-3,1,2),(-5,1,2),(-6,1,2),(-7,1,2),(-7,0,1),(-7,1,2),(-6,0,2),(-5,1,2),(-3,1,2),(-1,1,3)),
    ((0,1,3),(-1,1,2),(-2,1,2),(-1,1,2),(0,1,2),(0,0,1),(-1,1,2),(-2,0,1),(-3,1,2),(-4,1,2),(-5,1,3)),
)
# One-based level jumps and their empty block counts. The last two turn east.
LEVEL = ({1:2,7:2},{2:2,4:2,10:2},{2:3,5:2,9:1},{2:2,4:2,12:3,13:3})
DIRECTIONS = ((1,0),(0,1),(-1,0),(0,-1))


def point(n,u,v):
    dx,dz = DIRECTIONS[n]
    return dx*u-dz*(v-22),56+dz*u+dx*(v-22)


def route(n):
    """World-template rectangles x0,x1,z0,z1,feet. The final two jumps turn east."""
    def rect(a,b,c,d,h):
        x,z = point(n,a,c)
        X,Z = point(n,b,d)
        return min(x,X),max(x,X),min(z,Z),max(z,Z),9*n+h

    yield rect(-25,-19,-3,3,0)
    end, height = -19, 0
    for jump,(offset,radius,length) in enumerate(LANES[n],1):
        start = end + 1 + LEVEL[n].get(jump,1)
        end = start + length - 1
        height += int(jump not in LEVEL[n])
        yield rect(start,end,offset-radius,offset+radius,height)
    if n==3:
        # Three-wide runway, four-wide intermediate pad, then the temple.
        yield rect(14,16,0,3,9)
        yield rect(14,16,7,10,9)
    else:
        yield rect(19,25,-3,3,9)


def crossing(p,n):
    # Taper the underside within each landing footprint. Every gap stays open.
    for i,(x,X,z,Z,h) in enumerate(list(route(n))[1:-1]):
        material = TRIM[n]
        if n==1 and i in (2,6):
            material = ICE
        if n==3:
            material = MARBLE
        p.box(x,h-1,z,X,h-1,Z,material)
        p.box(x,h-2,z,X,h-2,Z,BASES[n] if n!=3 else "purpur_block")
        mid,centre = (x+X)//2,(z+Z)//2
        if n==0:
            p.box(mid,-2,centre,mid,h-2,centre,MOSS)
            p.box(x,h-1,z,x,h-1,Z,"moss_block")
        elif n==1:
            p.box(mid,h-4,centre,mid,h-2,centre,ICE)
            p.put(mid,h-5,centre,LIGHT)
        elif n==2:
            p.box(mid,h-4,centre,mid,h-2,centre,"basalt")
            p.put(mid,h-3,centre,"shroomlight")
        else:
            p.put(mid,h-3,centre,GOLD)
        dx,dz = DIRECTIONS[0 if n==3 and i>=len(LANES[n])-1 else n]
        for a,b in ((x,z),(X,Z)):
            p.put(X if dx>0 else x if dx<0 else a,h-1,
                  Z if dz>0 else z if dz<0 else b,LIGHT)


def pedestal(p,x,y,z,marker):
    p.put(x,y-2,z,LIGHT)
    p.put(x,y-1,z,marker)
    p.put(x,y,z,"lapis_block")
    p.put(x,y+1,z,'lever ["lever_direction"="up_north_south","open_bit"=false]')
    p.put(x,y,z+1,"chiseled_stone_bricks")


def islands(p):
    for n,(x,z,marker) in enumerate(((-22,34,"obsidian"),(22,34,"iron_block"),
                                     (22,78,"diamond_ore"),(-22,78,"coal_block"))):
        h = n*9
        for i,r in enumerate((3,3,2,1)):
            if not n and i>1:
                break
            p.box(x-r,h-1-i,z-r,x+r,h-1-i,z+r,BASES[n] if i!=1 else GOLD)
        p.box(x-2,h-1,z-2,x+2,h-1,z+2,"emerald_block")
        for a in (-3,3):
            for b in (-3,3):
                p.put(x+a,h-1,z+b,SUN)
        if not n:
            p.box(x-2,h-1,z-3,x+2,h-1,z-3,"emerald_block")
        else:
            pedestal(p,x+(2 if x>0 else -2),h,z+(2 if z>56 else -2),marker)


def peak(p):
    # Recessed flutes and fractured rock faces within the central exclusion zone.
    for y,h,r,block in ((0,5,13,MOSS),(6,12,12,STONE),(13,19,11,"packed_ice"),
                        (20,27,10,"basalt"),(28,33,9,"purpur_block"),(34,35,10,MARBLE)):
        for edge in range(4):
            w = r-3+edge
            p.box(-w,y,56-r+edge,w,h,56+r-edge,block)
    for n in range(4):
        def face(a,y,c,b,h,d,block):
            x,z = point(n,a,c)
            X,Z = point(n,b,d)
            p.box(min(x,X),y,min(z,Z),max(x,X),h,max(z,Z),block)
        for i,u in enumerate((-9,-5,0,5,9)):
            height = (14,19,24,17,13)[i]
            face(u-1,0,9,u+1,height,12,ROCK)
            face(u,1,9,u,height-1,9,BASES[n])
            face(u,height,9,u,height,9,LIGHT)
        for u in (-8,0,8):
            face(u-1,0,8,u+1,9,10,MOSS)
            face(u,4,8,u,8,8,"chiseled_stone_bricks")
            face(u,7,8,u,7,8,SUN)
            face(u-2,10,8,u+2,11,10,LEAF)
        face(-9,9,8,9,10,9,MOSS)
        for u in (-4,4):
            face(u-1,1,9,u+1,7,10,"air")
            face(u,9,8,u,9,8,"water")
        for u,h in ((-7,18),(-2,22),(3,17),(8,20)):
            face(u-1,11,9,u+1,h-2,11,"packed_ice")
            face(u,11,9,u,h,9,ICE)
            face(u,h-1,9,u,h-1,9,LIGHT)
            face(u,h+1,9,u,h+1,9,"snow")
        for u in (-5,0,5):
            face(u-1,20,11,u+1,28,13,"basalt")
            face(u,21,11,u,27,11,"orange_stained_glass")
            face(u,21,12,u,27,12,"lava")
            face(u,28,11,u,28,11,"shroomlight")
        for u in (-7,-3,3,7):
            face(u,29,12,u,34,12,"quartz_pillar")
            face(u,32,12,u,32,12,GOLD)
            face(u,33,12,u,33,12,SUN)


def summit(p):
    p.box(-15,34,40,-12,35,41,MARBLE)
    p.box(-15,35,40,-12,35,41,GOLD)
    p.box(-15,34,42,10,35,65,MARBLE)
    p.box(-15,35,43,0,35,45,GOLD)
    p.box(-1,35,44,1,35,62,GOLD)
    for x in (-9,-5,5,9):
        for z in (48,54,60):
            p.box(x,36,z,x,44,z,"quartz_pillar")
            for y in (36,42,44):
                p.put(x,y,z,GOLD)
            p.put(x,43,z,SUN)
    for i in range(6):
        p.box(-10+i,45+i,47+i,10-i,45+i,61-i,GOLD if i%2==0 else MARBLE)
    p.box(-1,51,53,1,52,55,GOLD)
    p.box(0,53,54,0,55,54,SUN)
    p.put(0,36,55,"diamond_block")
    p.put(0,37,55,"lapis_block")
    p.put(0,38,55,'lever ["lever_direction"="up_north_south","open_bit"=false]')
    p.put(0,36,56,"chiseled_stone_bricks")
    # Victory dive. Keep the centre line unobstructed all the way to the lip.
    p.box(-1,35,63,1,35,71,GOLD)
    for side in (-1,1):
        for z in range(66,72):
            p.put(side*2,35,z,SUN if z%2 else MARBLE)
            p.put(side*2,36,z,RAIL)
        p.box(side*3,34,65,side*3,34,68,MARBLE)
        p.put(side*3,35,68,SUN)
    p.put(-7,36,51,"chest")
    p.lines.append("replaceitem block ~-7 ~36 ~51 slot.container 0 minecraft:golden_apple 1")
    for x in (-6,6):
        for z in (50,57):
            p.put(x,35,z,SUN)


def approach(p):
    p.box(-35,-3,3,35,-2,19,STONE)
    p.box(-35,-1,3,35,-1,19,"grass_block")
    p.box(-3,-1,3,3,-1,16,MOSS)
    p.box(-25,-1,12,2,-1,18,MOSS)
    p.box(-34,-1,14,1,-1,16,"emerald_block")
    p.box(-34,-1,14,-27,-1,16,"cyan_concrete")
    p.box(-25,-1,14,-20,-1,19,"emerald_block")
    p.box(-26,0,20,-19,1,20,"air")
    p.box(-26,-1,20,-19,-1,20,STONE)
    # Split the arch to keep the entire golden roof visible on arrival.
    for x in (-7,7):
        p.box(x-2,0,10,x+2,1,13,MOSS)
        p.box(x-1,2,11,x+1,9,13,"chiseled_stone_bricks")
        p.box(x,3,11,x,8,11,"emerald_block")
        p.put(x,5,11,SUN)
        p.box(x-2,10,10,x+2,11,13,MOSS)
        p.box(x-1,12,11,x+1,13,13,LEAF)
        p.put(x,14,12,GOLD)
        side = 1 if x>0 else -1
        p.box(x+2*side,6,10,x+2*side,11,10,LEAF)
        for i,b in enumerate((GOLD,"shroomlight",ICE,"emerald_block")):
            p.put(x,10-i,10,b)
        p.put(x-side,9,10,SUN)
    for x in (-31,-15,12,20,30):
        p.box(x,0,7,x,6,7,"jungle_log")
        p.box(x-2,5,5,x+2,7,9,LEAF)
        p.box(x-1,8,6,x+1,8,8,LEAF)
    for x in range(-23,1,4):
        p.put(x,-1,15,LIGHT)
    p.box(-1,-1,3,1,-1,13,"emerald_block")


def promenade(p):
    # Low lakeside walk bends around the far shore to the ice crossing.
    p.box(-35,-1,17,-30,-1,99,STONE)
    p.box(-35,-1,95,34,-1,100,STONE)
    p.box(-34,-1,17,-32,-1,98,"cyan_concrete")
    p.box(-34,-1,96,33,-1,98,"cyan_concrete")
    for z in range(20,94,8):
        p.box(-35,0,z,-35,0,z+4,LEAF)
        p.put(-35,0,z+5,ROCK)
        p.put(-35,1,z+5,SUN)
        p.put(-33,-1,z,LIGHT)
    for x in range(-32,33,8):
        p.box(x,0,100,x+4 if x<32 else x,0,100,LEAF)
        p.put(x,-1,97,LIGHT)
    # Open timber viewing bays with benches behind the sightline.
    for x,z,dx,dz in ((-32,54,0,1),(22,97,1,0)):
        for u in range(-5,6):
            for v in range(-2,3):
                a,b = x+u*dx+v*dz,z+u*dz-v*dx
                p.put(a,-1,b,"jungle_planks" if abs(u)<5 else "dark_prismarine")
                if v==-2 and 1<abs(u)<5:
                    p.put(a,0,b,'spruce_stairs ["weirdo_direction"='+("1" if dz else "2")+',"upside_down_bit"=false]')
                if abs(u)==5 and abs(v)==2:
                    p.put(a,0,b,ROCK)
                    p.put(a,1,b,SUN)


def plans():
    p = Plan()
    for y in range(0,56,4):
        p.air(-35,y,3,35,y+3,102)
    p.box(-35,-3,3,35,-1,102,STONE)
    p.box(-35,-1,3,35,-1,102,"grass_block")
    for x in range(-28,33,4):
        p.box(x,-3,21,x,-3,94,LIGHT)
    p.box(-29,-2,21,33,-1,94,"water")
    approach(p)
    p.box(-25,-2,19,-20,-1,30,"emerald_block")
    # Hidden lane and heading markers identify this runner's course.
    for x,marker in enumerate(("iron_block",GOLD,"obsidian","lapis_block","diamond_ore","coal_block"),-25):
        p.put(x,-2,29,marker)
        p.put(x,-2,30,LIGHT)
        p.put(x,0,29,"spruce_pressure_plate")
    for z in (20,95):
        for x in range(-27,33,6):
            p.put(x,-1,z,LIGHT)
    promenade(p)
    peak(p)
    for n in range(4):
        crossing(p,n)
    islands(p)
    summit(p)
    return {"raise":(p.lines, [(0,-1,3,"emerald_block"),(0,38,55,"lever"),
                              (0,55,54,SUN),(-24,28,80,"lever"),(0,35,71,GOLD),(-22,27,73,MARBLE)])}
