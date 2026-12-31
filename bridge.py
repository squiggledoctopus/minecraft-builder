"""The King's Crossing. Local X runs from the near bank to the far bank."""
from structure_plan import Plan


def stairs(east, inverted=False, timber=False):
    material = "spruce_stairs" if timber else "stone_brick_stairs"
    return f'{material} ["weirdo_direction"={0 if east else 1},"upside_down_bit"={str(inverted).lower()}]'


def pier(p, x):
    # Three courses of stepped footings narrow to a single shaft at the
    # springing line. The pointed ends stand proud of the arch faces.
    p.box(x-1,-5,3,x+1,-1,7,"stone_bricks")
    p.box(x,-5,2,x,-1,8,"stone_bricks")
    for side in (-1,1):
        face = 5+2*side
        nose = face+side
        p.box(x-1,-2,face,x+1,-2,face,"mossy_stone_bricks")
        p.put(x+side,-1,face,"cracked_stone_bricks")
        p.box(x-1,-5,nose,x+1,-2,nose,"stone_bricks")
        p.put(x,-1,nose,"polished_andesite")
        p.put(x,0,nose,"mossy_stone_bricks")
        p.put(x,1,nose,"stone_bricks")
        p.put(x,2,nose,"chiseled_stone_bricks")
        p.put(x,3,nose,"stone_brick_slab")
        for d in (-1,1):
            p.put(x+d,-1,nose,stairs(d<0))


def lamps(p, x, h):
    # Oak uprights on dressed stone shoes. Light the path and the river
    # with staggered brackets so the posts do not hide the lights in profile.
    for side in (-1,1):
        z = 5+2*side
        p.put(x,h-1,z,"polished_andesite")
        p.put(x,h,z,"chiseled_stone_bricks")
        p.box(x,h+1,z,x,h+4,z,"oak_log")
        p.put(x,h+5,z,"stone_brick_slab")
        inward = 1 if x<15 else -1
        for a,b in ((x,z-side),(x+inward,z)):
            p.put(a,h+4,b,"spruce_planks")
            p.put(a,h+3,b,'lantern ["hanging"=true]')


def generate():
    p = Plan()
    # Mirror the bank spans and half of the wider middle arch. Never clear
    # below the vaults, so both river water and dry ground stay in place.
    soffit = [-5,-1,0,1,2,1,0,-5,0,1,1,2,2]
    for x in range(3,28):
        i = min(x-3,27-x)
        h = min(i,4)
        low = soffit[i]
        p.box(x,low,3,x,h-1,7,"stone_bricks")
        if i in (1,2,3,5,6,8,10):
            # Inverted stone stairs turn towards the nearest support.
            p.box(x,low,3,x,low,7,stairs((i in (5,6)) == (x<15),True))
        p.air(x,h,4,x,h+2,6)
        tread = stairs(x<15,timber=True) if 1<=i<=4 else "spruce_planks"
        p.box(x,h-1,4,x,h-1,6,tread)
        for side in (-1,1):
            z = 5+side*2
            if i in (0,7):
                continue
            if i<4:
                p.put(x,h-1,z,"polished_andesite")
                p.put(x,h,z,"stone_brick_wall")
            else:
                # Expose end grain where the transverse joists meet the rail.
                edge = 'oak_log ["pillar_axis"="z"]' if i in (5,9,12) else "spruce_planks"
                p.put(x,h-1,z,edge)
                p.put(x,h,z,"spruce_fence")
            if i in (4,12):
                p.put(x,low,z,"chiseled_stone_bricks")
            if i in (6,8):
                p.put(x,1,z,"mossy_stone_bricks" if side*x%3 else "cracked_stone_bricks")
                p.put(x,2,z,"polished_andesite")
    for x in (10,20):
        pier(p,x)
        lamps(p,x,4)
    for x in (3,27):
        lamps(p,x,0)
    return p.lines
