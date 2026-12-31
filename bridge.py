"""The King's Crossing. Local X runs from the near bank to the far bank."""
from structure_plan import Plan


def stairs(east, inverted=False):
    return ('stone_brick_stairs ["weirdo_direction"=' + str(0 if east else 1)
            + ',"upside_down_bit"=' + str(inverted).lower() + ']')


def generate():
    p = Plan()
    # Bottom of the three stone vaults, from the bank to the crown.
    # Only the abutments and the two narrow piers reach the bed.
    soffit = [-5, -1, 0, 1, 2, 1, -5, 0, 1, 2, 2, 3, 3]
    for x in range(3,28):
        i = min(x-3,27-x)
        rise = min(3,max(0,i-1)) + int(i>7)
        step = i in (1,2,3,7)
        low = soffit[i]
        p.box(x,low,3,x,rise-1,7,"stone_bricks")
        if i in (1,2,3,5,7,8,10):
            # Inverted steps round the underside. The solid half faces the pier.
            p.box(x,low,3,x,low,7,stairs((i == 5) == (x<15),True))
        if step:
            p.box(x,rise,4,x,rise,6,stairs(x<15))
        else:
            p.box(x,rise-1,4,x,rise-1,6,"andesite")
            p.put(x,rise-1,5,"polished_andesite")
        # Clear only the walk, never excavate the waterway.
        p.air(x,rise+int(step),4,x,rise+3,6)
        for z in (3,7):
            p.put(x,rise,z,"stone_bricks" if i%3 else "chiseled_stone_bricks")
            if step:
                p.put(x,rise+1,z,"stone_bricks")
            p.put(x,rise+1+int(step),z,"stone_brick_slab")
            if i in (5,7,9):
                p.put(x,rise-1,z,"cracked_stone_bricks")
            if i in (0,6):
                p.box(x,-5,z,x,-3,z,"mossy_stone_bricks")
            if i in (4,12):
                p.put(x,low,z,"polished_andesite")

    for x in (3,27):
        for z in (3,7):
            p.put(x,1,z,"chiseled_stone_bricks")
            p.put(x,2,z,"lantern")

    for x in (9,21):
        for side in (-1,1):
            z = 5+2*side
            nose = z+side
            # Projecting cutwater with a battered cap and a pale string course.
            p.box(x,-5,nose,x,0,nose,"stone_bricks")
            p.put(x,-2,nose,"mossy_stone_bricks")
            p.put(x,1,nose,"chiseled_stone_bricks")
            p.put(x,2,nose,"stone_brick_slab")
            p.box(x,2,z,x,4,z,"polished_andesite")
            p.put(x,4,z,"chiseled_stone_bricks")
            p.box(x,5,z,x,7,z,"dark_oak_fence")
            p.box(x,8,z-1,x,8,z+1,"dark_oak_planks")
            p.put(x,9,z,"stone_brick_slab")
            for arm in (z-1,z+1):
                p.put(x,7,arm,'lantern ["hanging"=true]')
    return p.lines
