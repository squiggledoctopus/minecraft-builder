"""The Fallen Star. All three scenes share the same columns."""
from math import sqrt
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


def wreck(p):
    # Tilt the concentric hull bands together. Clip the low wing into the scar.
    p.box(-32,-2,3,32,-2,65,"stone")
    p.box(-32,-1,3,32,-1,65,"grass_block")
    for x in range(-28,29):
        r = int(23*sqrt(1-(x/28.5)**2))
        h = 3+x//4
        p.box(x,-1,33-r,x,-1,33+r,"tuff")
        for lo,hi,trim,rock in [(-2,-1,1,"polished_deepslate"), (0,0,0,"iron_block"),
                                (1,1,0,"black_concrete"), (2,2,1,"smooth_quartz"),
                                (3,3,4,"light_gray_concrete"), (4,4,7,"iron_block")]:
            if h+hi >= 0 and r >= trim:
                p.box(x,max(0,h+lo),33-r+trim,x,h+hi,33+r-trim,rock)
        if h >= 0 and x%4 != 2:
            for z in (33-r,33+r):
                p.put(x,h+1,z,"sea_lantern" if x%4==0 else "cyan_stained_glass")
        if abs(x) <= 19:
            inner = int(17*sqrt(1-(x/20)**2))
            p.box(x,0,33-inner,x,max(4,h+3),33+inner,"gray_concrete")
        if abs(x) <= 14:
            arc = int(12*sqrt(1-(x/15)**2))
            p.box(x,h+4,33-arc,x,h+6,33+arc,"cyan_stained_glass")
            p.box(x,h+7,34-arc,x,h+7,32+arc,"iron_block")
            if arc >= 5:
                p.box(x,h+8,37-arc,x,h+8,29+arc,"smooth_quartz")
    for i in range(17):
        z = 3+i
        p.box(-6-i//3,-1,z,3+i//2,-1,z,"coarse_dirt")
        p.box(-2-i//4,-1,z,1,-1,z,"gravel")
        if i%3==0:
            p.box(-8-i//2,-1,z,-6-i//2,i//8,z,"basalt")
    for x,z in [(-14,7),(9,9),(16,14),(-21,22),(25,23)]:
        p.box(x-1,0,z,x+1,1,z+2,"blackstone")
        p.put(x,2,z,"campfire")
        p.put(x+1,1,z-1,"cut_copper")
        p.put(x-2,0,z+2,"iron_block")
    p.air(-2,0,10,1,3,20)
    p.air(-3,2,10,-3,5,14)
    p.box(-4,1,11,-4,4,12,"blackstone")
    p.put(-4,5,11,"campfire")
    p.box(2,0,11,2,2,17,"polished_deepslate")
    for z in (9,13,17):
        p.put(0,-1,z,"ochre_froglight")
        p.put(2,2,z+2,"shroomlight")


def cabins(p):
    # A level spine inside the banked shell. Two ribbed cross passages.
    for a,b,start,end,high in [(5,5,17,46,5),(14,14,22,32,4),(10,10,37,44,4)]:
        p.box(-a-1,-1,start,b+1,high,end,"polished_deepslate")
        p.air(-a,0,start,b,high-1,end)
        p.box(-a,-1,start,b,-1,end,"smooth_stone")
    p.box(-5,5,28,5,6,35,"gray_concrete")
    p.air(-4,4,29,4,5,35)
    p.box(-5,0,36,5,4,36,"gray_concrete")
    p.box(-5,0,46,5,4,46,"gray_concrete")
    for side in (-1,1):
        for z in (18,21,24,27,30,33,39,42,45):
            x = side*4
            p.put(x,3,z,"red_stained_glass")
            p.put(x,4,z,"shroomlight")
            p.put(side*3,-1,z,"black_concrete")
        for z in (22,26,32):
            p.box(side*6,0,z,side*6,3,z,"iron_block")
        for z in (23,27,31):
            x = 12*side
            if side < 0:  # Crew bunks
                for y in (0,2):
                    p.box(x,y,z,x+2,y,z,"blue_concrete")
                    p.put(x,y,z,"white_wool")
                p.put(x+3,0,z,"barrel")
            else:  # Specimens suspended in glass
                p.box(x-1,0,z-1,x+1,3,z+1,"lime_stained_glass")
                p.put(x,0,z,"sea_lantern")
                p.put(x,1,z,{23:"pink_glazed_terracotta",27:"bone_block",31:"shroomlight"}[z])
                p.put(x,2,z,"air")
            p.put(8*side,-1,z,"ochre_froglight")
        for z in (22,32):
            p.box(7*side,0,z,7*side,3,z,"gray_concrete")
        for x in (2,4):
            p.put(x*side,0,20,"polished_blackstone")
            p.put(x*side,1,20,"sea_lantern" if x==2 else "redstone_block")
        p.box(2*side,0,33,2*side,5,33,"iron_block")
        p.box(side,0,33,side,5,33,"cyan_stained_glass")
    p.box(-1,0,32,1,5,32,"cyan_stained_glass")
    p.box(-1,0,34,1,5,34,"cyan_stained_glass")
    p.box(-4,1,17,4,3,17,"cyan_stained_glass")
    p.air(-2,0,17,1,3,17)
    # Empty and occupied stasis tubes beside the instrument locker.
    for z in (38,41,43):
        p.box(-9,0,z,-7,3,z,"light_blue_stained_glass")
        p.put(-8,0,z,"sea_lantern")
        p.put(-8,1,z,"air" if z==41 else "amethyst_block")
        p.put(-8,2,z,"air")
    p.box(9,0,39,9,2,41,"black_concrete")
    p.put(9,1,40,"target")
    p.put(9,3,40,"sea_lantern")
    p.box(-2,0,45,2,3,45,"cyan_stained_glass")
    p.box(-2,4,44,2,4,44,"sea_lantern")


def flagship(p):
    # Swept outer wings around the enclosed star garden and the glass prow.
    for z in range(3,66):
        r = min(31, 16+(z-3)//2, 5+(65-z))
        p.box(-r,49,z,r,50,z,"white_concrete")
        for s in (-1,1):
            p.put(s*r,49,z,"sea_lantern" if z%3 else "cyan_concrete")
            if 12 <= z <= 42:
                p.box(s*(r-1),51,z,s*(r-1),53+(z-12)//5,z,"smooth_quartz")
                p.put(s*(r-1),52,z,"cyan_concrete")
    for start,end,r,h in [(27,47,16,62),(48,55,12,60),(56,60,8,59)]:
        p.box(-r,51,start,r,h,end,"smooth_quartz")
        p.air(1-r,52,start,r-1,h-1,end)
        p.box(-r,52,start,-r,h-2,end,"glass")
        p.box(r,52,start,r,h-2,end,"glass")
        p.box(-r+1,52,end,r-1,h-2,end,"glass")
        if end!=60:
            p.air(-6,52,end,6,57,end)
        p.box(-r+2,h,start,r-2,h,end,"light_blue_stained_glass")
    p.box(-14,49,35,14,51,46,"glass")
    p.box(-2,51,35,2,51,46,"smooth_quartz")
    p.box(-6,49,48,6,51,58,"glass")
    for s in (-1,1):
        for z in (35,39,43,47):
            p.box(s*12,52,z,s*12,59,z,"quartz_pillar")
            p.box(s*12,56,z,s*12,58,z,"sea_lantern")
            p.box(s*2,51,z,s*2,51,z+1,"sea_lantern")
        for x in (4,7,10):
            p.box(s*x-1,52,49,s*x+1,52,50,"cyan_concrete")
            p.put(s*x,53,50,"sea_lantern")
            p.put(s*x,53,49,"light_blue_stained_glass")
        p.box(s*3,52,42,s*3,56,45,"cyan_stained_glass")
        p.box(s*3,55,44,s*3,56,44,"sea_lantern")
        p.box(s*4,52,29,s*4,57,29,"amethyst_block")
        p.box(s*5,53,29,s*5,56,29,"pearlescent_froglight")
        p.box(s*2,52,30,s*2,52,32,"purpur_block")
        p.put(s,52,30,"pearlescent_froglight")
        p.put(s,53,30,"magenta_stained_glass")
    p.box(-3,57,42,3,57,45,"white_concrete")
    p.box(-2,57,43,2,57,44,"sea_lantern")
    p.box(-3,58,29,3,58,29,"pearlescent_froglight")
    p.box(-2,59,29,2,59,29,"amethyst_block")
    p.box(-15,52,27,15,61,28,"black_concrete")
    p.box(-3,52,27,3,57,28,"magenta_stained_glass")
    for z in (31,33,36,39):
        p.put(0,51,z,"pearlescent_froglight")


def garden(p):
    p.box(-17,51,4,17,72,26,"black_concrete")
    p.air(-16,52,5,16,71,25)
    p.box(-16,51,5,16,51,25,"warped_nylium")
    p.box(-3,52,26,3,57,26,"magenta_stained_glass")
    # Constellations and a pair of crescent moons.
    for i in range(42):
        x,y = (i*13)%31-15, 58+(i*7)%13
        p.put(x,y,4,"pearlescent_froglight")
        p.put(x,72,5+i%21,"sea_lantern")
    for x,y,r in [(-8,65,4),(8,62,2)]:
        for i in range(-r,r+1):
            width = round(sqrt(r*r-i*i))
            p.box(x-width,y+i,5,x+width,y+i,5,"ochre_froglight")
            if width:
                p.box(x-width+1,y+i,5,x+width,y+i,5,"black_concrete")
    for s in (-1,1):
        for i in range(10):
            x,z = s*(6+(i*7)%10), 6+2*i
            h = 2+(i*5)%8
            p.box(x-1,52,z-1,x+1,52+h//2,z+1,"warped_wart_block")
            p.box(x,53,z,x,52+h,z,"amethyst_block")
            p.put(x,53+h,z,"pearlescent_froglight")
            p.put(x-s,53+h//2,z,"shroomlight")
            p.put(s*17,56+i,7+i,"sea_lantern")
        for z in (11,16,20,23):
            p.put(4*s,52,z,"warped_fungus")
            p.put(5*s,52,z,"crimson_fungus")
        p.box(2*s,52,24,2*s,55,24,"purpur_block")
        p.box(s,52,24,s,54,24,"pearlescent_froglight")
    p.box(-1,55,24,1,55,24,"amethyst_block")
    # Suspended egg inside a floating broken halo.
    for i in range(-5,6):
        w = round(sqrt(25-i*i))
        for x in {-w,w}:
            p.box(x,59+i,11,x,59+i,12,"purpur_block")
            p.put(x,59+i,13,"pearlescent_froglight")
    for y,r in enumerate([1,2,2,1,0],57):
        p.box(-r,y,11,r,y,13,"crying_obsidian")
        p.put(0,y,13,"ochre_froglight")
    p.box(-2,51,10,2,51,15,"sea_lantern")
    p.box(-1,52,11,1,52,14,"magenta_stained_glass")


def plans():
    p = Plan()
    for y in range(0,73,7):
        p.air(-32,y,3,32,min(y+6,72),65)
    wreck(p)
    cabins(p)
    flagship(p)
    garden(p)
    controls(p)
    checks = [(0,1,30,"lever"), (0,53,44,"lever"), (-4,0,40,"chest"),
              (0,52,24,"polished_blackstone_pressure_plate"), (0,59,13,"ochre_froglight")]
    return {"land": (p.lines, checks)}
