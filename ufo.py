"""The Fallen Star. All three scenes share the same columns."""
from structure_plan import Plan

LEVER = 'lever ["lever_direction"="up_north_south","open_bit"=false]'


def controls(p):
    for x,y,z,base in [(0,0,30,"gold_block"), (0,0,44,"iron_block"),
                       (0,52,44,"emerald_block"), (4,52,32,"amethyst_block")]:
        p.put(x,y-1,z,"lodestone")
        p.put(x,y-1,z+1,"crying_obsidian")
        p.put(x,y,z,base)
        p.put(x,y+1,z,LEVER)
    for z in (30,24):
        p.put(0,51,z,"lodestone")
        p.put(0,51,z+1,"crying_obsidian")
        p.put(1,51,z,"gold_block" if z == 30 else "emerald_block")
        p.put(0,52,z,"polished_blackstone_pressure_plate")
    for y,z in [(51,21),(51,34),(51,42),(-1,42)]:
        p.put(0,y,z,"sea_lantern")
    p.put(-4,0,40,"chest")
    p.put(0,0,33,"iron_block")
    p.box(0,1,33,0,5,33,"black_concrete")
    p.box(-2,0,36,2,3,36,"iron_block")
    p.box(-3,52,29,3,57,29,"black_concrete")


def plans():
    p = Plan()
    p.box(-10,-1,3,10,-1,50,"iron_block")
    p.box(-10,51,10,10,51,50,"iron_block")
    controls(p)
    return {"land": (p.lines, [(0,1,30,"lever"), (0,53,44,"lever"), (-4,0,40,"chest")])}
