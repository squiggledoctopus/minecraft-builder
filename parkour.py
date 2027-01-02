"""Sky Trials. Local u follows each crossing, v points up the mountainside."""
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
# Each entry describes a landing centre, half width, rise above the checkpoint.
RUNS = (
    ((0,2,0),(0,2,1),(1,2,1),(2,2,2),(1,2,2),(0,2,3),(-1,2,3),(-1,2,4),(0,2,4)),
    ((0,2,1),(-1,1,1),(-2,1,2),(-2,2,2),(0,2,3),(1,1,3),(2,1,4),(1,2,4),(0,1,5)),
    ((0,1,1),(1,1,1),(2,1,2),(1,1,2),(0,0,3),(-1,1,3),(-2,1,4),(-1,1,4),(0,1,5)),
    ((0,1,1),(-1,1,1),(-2,1,2),(-1,1,2),(0,1,3),(1,1,3),(2,1,4),(1,1,4),(0,1,5)),
)


def route(stage):
    """Inclusive bounds u0,u1,v0,v1 and standing height, including both decks."""
    yield -26,-19,-6,6,0
    for i,(v,r,h) in enumerate(RUNS[stage]):
        u = 4*i-17
        short = (stage,i) in {(1,2),(2,0),(2,6),(3,2),(3,6)}
        yield u,u+2-int(short),v-r,v+r,h
    yield 19,26,-6,6,5


def terrace(p,n):
    sign = (-1)**n
    z,y = 28+20*n,10*n
    base,trim = BASES[n],TRIM[n]
    def box(a,b,c,d,e,f,block):
        lo,hi = sorted((sign*a,sign*d))
        p.box(lo,y+b,z+c,hi,y+e,z+f,block)

    # The trough has a solid bed and a shallow source layer. Only the green
    # end has steps out. Keep both return lanes clear of the obstacle roots.
    for a,b in ((-8,1),(2,11)):
        box(-27,-y-3,a,27,-3,b,ROCK)
    box(-27,-2,-8,27,0,-8,base)
    box(-27,-2,8,27,0,11,base)
    box(-27,-2,-7,-19,-1,7,base)
    box(19,-2,-7,27,4,7,base)
    box(-18,-2,-7,18,-2,7,"water")
    for v in (-6,6):
        up = f'stone_brick_stairs ["weirdo_direction"={int(sign>0)},"upside_down_bit"=false]'
        box(-18,-2,v-1,-18,-2,v+1,up)
        box(-19,-1,v-1,-19,-1,v+1,up)
        box(-20,-1,v-1,-20,-1,v+1,"emerald_block")
        box(-17,-3,v,18,-3,v,LIGHT)
    for u in (-27,27):
        top = 5 if u>0 else 0
        box(u,top,-7,u,top+1,7,RAIL)
        box(u,top,-7,u,top+2,-7,base)
        box(u,top+3,-7,u,top+3,-7,SUN)
    box(-26,0,7,-19,0,7,RAIL)
    box(19,5,-7,26,5,-7,RAIL)
    if n:
        box(-26,-1,-8,-19,1,-8,"air")
        box(-26,-1,-8,-19,-1,-8,base)
        box(-26,0,-8,-25,0,-8,RAIL)
        box(-20,0,-8,-19,0,-8,RAIL)
    box(-25,-1,-2,-19,-1,2,"emerald_block")
    box(19,4,-2,25,4,2,GOLD)
    for u in range(-18,19,4):
        box(u,-3,-4,u,-3,4,LIGHT)
        box(u,-2,-9,u,1,-9,trim)
        box(u,2,-9,u,2,-9,LIGHT)
    for i,(a,b,c,d,h) in enumerate(list(route(n))[1:-1]):
        mid = (c+d)//2
        if n==0:
            box(a,-2,c,b,h-1,d,MOSS)
            box(a,h-1,c,b,h-1,d,"chiseled_stone_bricks")
            box(a+1,-2,c,a+1,h-2,c,"moss_block")
            box(a+1,-2,d,a+1,h-2,d,"jungle_log")
            box(a,h-1,mid,a,h-1,mid,"moss_block")
        elif n==1:
            box(a,-2,c,b,h-1,d,"packed_ice")
            box(a,-2,mid,a,h-1,mid,ICE)
            if i in (2,6):
                box(a,h-1,c,b,h-1,d,ICE)
            else:
                box(a,h-1,c,b,h-1,d,"snow")
        elif n==2:
            box(a,-2,c,b,h-1,d,"basalt")
            box(a,h-2,c,b,h-2,d,"shroomlight")
            box(a,h-1,c,b,h-1,d,trim)
            box(a,-2,mid,a,h-1,mid,"polished_blackstone_bricks")
        else:
            box(a,h-1,c,b,h-1,d,MARBLE)
            box(a,h-2,c,b,h-2,d,"purpur_block")
            box(a+1,h-3,mid,a+1,h-3,mid,GOLD)
            box(a,h-1,mid,b,h-1,mid,"smooth_quartz")
        # Mark the departure lip. Leave ice uninterrupted along its middle.
        box(b,h-1,c,b,h-1,c,LIGHT)
        if c!=d:
            box(b,h-1,d,b,h-1,d,LIGHT)
    if n<3:
        for i in range(5):
            box(20,0,7+i,26,4+i,7+i,base)
            box(21,5+i,7+i,25,5+i,7+i,STAIR)
            for u in (20,26):
                box(u,5+i,7+i,u,6+i,7+i,RAIL)
                box(u,4+i,7+i,u,4+i,7+i,SUN)
        box(19,0,7,19,5,7,RAIL)
    scenery(box,n)


def scenery(box,n):
    base = BASES[n]
    # Break the cliff into buttresses and recessed luminous fissures.
    for i,u in enumerate(range(-18,19,6)):
        height = (8,12,10,14,9,13,8)[i]
        box(u-2,0,9,u+2,height,11,base)
        box(u-1,0,8,u+1,height-2,8,TRIM[n])
        box(u,1,8,u,height-3,8,(LIGHT,ICE,"shroomlight",GOLD)[n])
        box(u,height+1,10,u,height+1,10,SUN)
    if n==0:
        for u in (-14,-2,10):
            for x in (u,u+6):
                box(x-1,0,5,x+1,1,7,MOSS)
                box(x,2,6,x,8,7,"chiseled_stone_bricks")
                box(x,6,6,x,6,6,SUN)
            box(u,8,5,u+6,9,7,MOSS)
            box(u+1,10,5,u+5,10,7,"moss_block")
            box(u+1,7,5,u+1,7,6,MOSS)
            box(u+5,7,5,u+5,7,6,MOSS)
            box(u+3,0,7,u+3,8,7,"air")
            box(u+3,8,7,u+3,8,7,"water")
            box(u+4,6,5,u+4,9,5,LEAF)
            box(u+2,8,5,u+2,10,5,LEAF)
            box(u+3,9,5,u+3,9,5,GOLD)
            box(u+2,10,6,u+4,11,7,LEAF)
    elif n==1:
        for i,u in enumerate((-16,-10,-5,2,9,15)):
            height = (12,8,16,11,9,15)[i]
            box(u-1,-2,5,u+1,height//2,7,"packed_ice")
            box(u,1,5,u,height,6,ICE)
            box(u,height-2,5,u,height-1,5,LIGHT)
            box(u+1,height//2,6,u+1,height-4,6,"amethyst_block")
            box(u,height+1,5,u,height+1,5,"snow")
    elif n==2:
        for i,u in enumerate((-16,-11,-4,3,8,14)):
            h = 9+(i*5)%8
            box(u-1,-2,5,u+1,h,7,"basalt")
            box(u,0,5,u,h-1,5,"orange_stained_glass")
            box(u,0,6,u,h-1,6,"lava")
            box(u+1,h,6,u+1,h+2,6,"blackstone")
            box(u,h,5,u,h,5,"shroomlight")
    else:
        for u in (-15,-7,4,14):
            box(u-2,3,5,u+2,3,7,"purpur_block")
            box(u-1,2,6,u+1,2,7,MARBLE)
            box(u,1,6,u,1,6,LIGHT)
            for x in (u-1,u+1):
                box(x,4,6,x,10,6,"quartz_pillar")
                box(x,9,6,x,9,6,GOLD)
            box(u-2,11,6,u+2,11,6,MARBLE)
            box(u,12,6,u,12,6,SUN)


def approach(p):
    p.box(-35,-3,3,35,-2,19,STONE)
    p.box(-35,-1,3,35,-1,19,"grass_block")
    p.box(-3,-1,3,3,-1,16,MOSS)
    p.box(-25,-1,12,2,-1,18,MOSS)
    p.box(-34,-1,14,0,-1,16,"emerald_block")
    p.box(-34,-1,14,-27,-1,16,"cyan_concrete")
    p.box(-25,-1,14,-21,-1,19,"emerald_block")
    p.box(-26,0,20,-19,1,20,"air")
    p.box(-26,-1,20,-19,-1,20,STONE)
    # A two-storey arch high enough to frame the sun over the last kingdom.
    for x in (-7,7):
        p.box(x-2,0,10,x+2,1,13,MOSS)
        p.box(x-1,2,11,x+1,9,13,"chiseled_stone_bricks")
        p.box(x,3,11,x,8,11,"emerald_block")
        p.put(x,5,11,SUN)
        p.box(x-2,10,10,x+2,11,13,MOSS)
        p.box(x-1,12,11,x+1,13,13,LEAF)
        p.put(x,14,12,GOLD)
        side = 1 if x>0 else -1
        for i in range(3):
            p.box(x-side*(i+2),7+i,11,x-side*(i+2),10,13,MOSS)
        p.box(x+2*side,6,10,x+2*side,11,10,LEAF)
    p.box(-5,10,11,5,11,13,MOSS)
    for x,b in zip((-3,-1,1,3),("emerald_block",ICE,"shroomlight",GOLD)):
        p.put(x,11,10,b)
        p.put(x,10,10,LIGHT)
    for x in (-31,-15,12,20,30):
        p.box(x,0,7,x,6,7,"jungle_log")
        p.box(x-2,5,5,x+2,7,9,LEAF)
        p.box(x-1,8,6,x+1,8,8,LEAF)
    for x in range(-23,1,4):
        p.put(x,-1,15,LIGHT)
    p.box(0,-1,3,0,-1,13,"emerald_block")


def gallery(p):
    # Raise each viewing bay eight blocks above its pool, clear of the gold
    # landing. A glazed screen keeps the high walk separate from the jumps.
    def section(z,h,steps=0):
        p.box(-35,-3,z,-30,h-1,z,STONE)
        if steps:
            up = STAIR if steps>0 else STAIR.replace("=2","=3")
            p.box(-34,h-1,z,-31,h-1,z,up)
        else:
            p.box(-34,h-1,z,-31,h-1,z,"cyan_concrete")
        p.put(-35,h,z,RAIL)
        p.box(-30,h,z,-30,h+2,z,"glass")
        p.put(-30,h+3,z,"dark_prismarine")
        if z%3==0:
            p.put(-35,h-1,z,LIGHT)
            p.put(-30,h+3,z,LIGHT)
    for n in range(4):
        h,z = 8+10*n,25+20*n
        for i in range(8 if n==0 else 10):
            section(z-1-i,h-i,1)
        for i in range(10 if n<3 else 2):
            section(z+i,h)
        # Colonnades stay on the outer edge, behind the spectators.
        for dz in ((0,7) if n<3 else (0,)):
            p.box(-35,h,z+dz,-35,h+3,z+dz,BASES[n])
            p.box(-35,h+4,z+dz,-30,h+4,z+dz,"dark_prismarine")
            p.put(-33,h+4,z+dz,SUN)
            p.put(-35,h+5,z+dz,GOLD)
            p.box(-35,0,z+dz,-35,h-2,z+dz,BASES[n])
        if n<3:
            p.box(-35,h+4,z,-35,h+4,z+7,"dark_prismarine")
    for i in range(5):
        section(87+i,38-i,-1)
    # The summit exit drops two blocks to the return landing.
    p.box(-35,-3,92,-30,32,97,STONE)
    p.box(-35,33,92,-35,33,97,RAIL)
    p.box(-35,33,97,-30,33,97,RAIL)
    p.box(-30,33,92,-30,33,92,RAIL)
    p.box(-30,33,96,-30,33,96,RAIL)


def summit(p):
    p.box(-28,30,85,-19,34,101,MARBLE)
    p.box(-28,33,85,-19,33,101,GOLD)
    p.box(-27,35,86,-27,36,95,"air")
    p.box(-28,35,85,-28,35,92,RAIL)
    p.box(-28,35,96,-28,35,101,RAIL)
    p.box(-28,35,101,-19,35,101,RAIL)
    p.box(-19,35,92,-19,35,101,RAIL)
    p.box(-29,34,92,-29,34,96,"cyan_concrete")
    for z in (92,96):
        p.put(-29,35,z,RAIL)
    p.box(-24,34,86,-22,34,99,GOLD)
    for x in (-26,-20):
        for z in (87,91,97,99):
            p.box(x,35,z,x,43,z,"quartz_pillar")
            for y in (35,41,43):
                p.put(x,y,z,GOLD)
            p.put(x,42,z,SUN)
    for i,w in enumerate((5,4,3,2,1)):
        p.box(-23-w,44+i,85+i,-23+w,44+i,101-i,GOLD if i%2==0 else MARBLE)
    p.box(-23,49,92,-23,52,94,GOLD)
    p.put(-23,53,93,SUN)
    p.put(-23,35,94,"diamond_block")
    p.put(-23,36,94,"lapis_block")
    p.put(-23,37,94,'lever ["lever_direction"="up_north_south","open_bit"=false]')
    p.put(-23,35,95,"chiseled_stone_bricks")
    p.put(-25,35,98,"chest")
    p.lines.append("replaceitem block ~-25 ~35 ~98 slot.container 0 minecraft:golden_apple 1")


def skyline(p):
    # The exposed flank has an outcrop for each level, with smaller offshoots.
    for n,(z,h) in enumerate(((26,18),(46,33),(66,41),(86,47))):
        for dx,dz,rise in ((0,0,h),(3,5,h-6),(-1,-5,h-9)):
            x = 30+dx
            for i,r in enumerate((2,1,0)):
                top = rise-(2-i)*3
                p.box(x-r,0,z+dz-r,x+r,top,z+dz+r,BASES[n])
                p.box(x-r,top-2,z+dz-r,x+r,top-2,z+dz+r,TRIM[n])
                p.put(x,top-1,z+dz-r,LIGHT)
            p.put(x,rise+1,z+dz,GOLD if n==3 else SUN)
    # A pierced solar halo held up by paired ribs above the final arcade.
    for x in (-5,5):
        p.box(x-1,30,98,x+1,41,100,MARBLE)
        p.box(x,32,97,x,40,97,GOLD)
    for x in range(-8,9):
        for y in range(-8,9):
            d = x*x+y*y
            if 49<=d<=78:
                p.box(x,47+y,98,x,47+y,99,GOLD if d>57 else SUN)
            elif d<=85 and (x==0 or y==0 or abs(x)==abs(y)):
                p.put(x,47+y,98,GOLD)
            elif d<13:
                p.put(x,47+y,98,SUN)
    for x in (-15,-10,10,15):
        p.box(x-2,38,100,x+2,39,102,MARBLE)
        p.box(x-1,37,100,x+1,37,102,GOLD)
        p.box(x,40,101,x,44,101,"quartz_pillar")
        p.put(x,45,101,SUN)


def plans():
    p = Plan()
    p.box(-35,-3,3,35,-1,102,STONE)
    p.box(-35,-1,3,35,-1,102,"grass_block")
    p.air(-18,-1,21,18,-1,35)
    for y in range(0,56,4):
        p.air(-35,y,3,35,y+3,102)
    for n in range(4):
        terrace(p,n)
    approach(p)
    gallery(p)
    summit(p)
    skyline(p)
    return {"raise":(p.lines, [(0,-1,3,"emerald_block"),(-23,37,94,"lever"),
                               (-23,53,93,SUN),(-23,19,68,"emerald_block"),
                               (-32,32,94,STONE)])}
