"""Grand Colosseum. Work about the centre, with the public entrances on Z."""
from structure_plan import Plan

CENTRE = 37
STONE = "stone_bricks"
IVORY = "smooth_sandstone"
TRIM = "cut_sandstone"
WHITE = "quartz_block"
RED = "red_concrete"
GOLD = "gold_block"
LIGHT = "shroomlight"
GATE = 'dark_oak_fence_gate ["minecraft:cardinal_direction"="east"]'
SIDES = (-1, 1)


def stairs(direction):
    return f'sandstone_stairs ["weirdo_direction"={direction},"upside_down_bit"=false]'


class Bowl(Plan):
    def span(self, x, y, z, a, b, c, material):
        self.box(min(x,a), y, CENTRE+min(z,c), max(x,a), b, CENTRE+max(z,c), material)

    def oval(self, profile, bottom, top, material):
        # Disjoint strips keep fills small even for the full-height exterior.
        start = 0
        for radius, half_width in profile:
            self.span(start,bottom,-half_width,radius,top,half_width,material)
            if start == 0:
                start = 1
            self.span(-start,bottom,-half_width,-radius,top,half_width,material)
            start = radius+1


def exterior(p):
    s = p.span
    for z in range(-34,35,10):
        s(-42,0,z,42,26,min(z+9,34),"air")
    shell = [(16,33),(22,31),(27,28),(32,24),(36,19),(39,13),(41,7)]
    court = [(14,31),(20,29),(25,26),(30,22),(34,17),(37,11),(39,5)]
    p.oval(shell,-1,20,IVORY)
    for y, block in ((-1,STONE),(6,TRIM),(13,TRIM),(20,"red_terracotta"),(21,WHITE)):
        p.oval([(x+1,z+1) for x,z in shell],y,y,block)
    p.oval(court,0,21,"air")

    # Cut stacked arches through each facet. The deep reveals frame the sky.
    def bay(across, depth, width, end=False):
        def face(l,y,d,r,h,e,block):
            a,b = across+l,across+r
            u,v = depth+d*sign,depth+e*sign
            if end:
                s(u,y,a,v,h,b,block)
            else:
                s(a,y,u,b,h,v,block)
        for y in (0,7,14):
            face(-width,y,-4,width,y+3,0,"air")
            face(1-width,y+4,-4,width-1,y+4,0,"air")
            face(0,y+5,0,0,y+5,1,LIGHT)
            face(width+1,y,1,width+1,y+4,1,WHITE)
            face(width,y+4,1,width+1,y+4,1,TRIM)
            if y:
                face(-width,y,0,width,y,0,"stone_brick_wall")
        face(0,21,0,0,22,0,GOLD)
        face(0,23,0,0,23,0,LIGHT)

    for sign in SIDES:
        for x in (-12,-6,0,6,12):
            bay(x,sign*33,2)
        for z in (-5,0,5):
            bay(z,sign*41,1,True)
        for side in SIDES:
            for x,z in ((19,31),(25,28),(30,24)):
                bay(side*x,sign*z,1)
            for x,z in ((36,16),(39,10)):
                bay(side*z,sign*x,1,True)
        # Gilded standards and a projecting triumphal portal.
        for side in SIDES:
            x = side*3
            s(x,0,sign*34,x,20,sign*34,WHITE)
            s(x,6,sign*34,x,18,sign*34,RED)
            for y in (6,13,19):
                s(x,y,sign*34,x,y,sign*34,GOLD)
            s(x,21,sign*33,x,26,sign*33,"dark_oak_fence")
            s(x+side,24,sign*33,x+4*side,26,sign*33,RED)
            s(x+side*2,25,sign*33,x+side*3,25,sign*33,GOLD)
        s(-2,6,sign*34,2,6,sign*34,"red_terracotta")
        s(-1,7,sign*34,1,7,sign*34,GOLD)
        s(0,8,sign*34,0,8,sign*34,LIGHT)


def profile(r):
    return [(10,r),(r+2,r-2),(r+5,r-5),(r+7,r-9)]


def terraces(p):
    s = p.span
    rim = [(15,28),(19,26),(23,23),(27,19),(31,14),(34,8)]
    p.oval(rim,0,13,TRIM)
    p.oval(rim,0,4,"air")
    p.oval(profile(15),0,5,STONE)
    p.oval(profile(14),3,3,"sandstone")
    p.oval(profile(14),4,13,"air")
    # Nine nested risers. Carve each successive row back from the sand.
    for y in range(5,14):
        p.oval(profile(y+9),y,y,"air")
        if y in (7,11):
            p.oval(profile(y+10),y,y,"red_terracotta")
            p.oval(profile(y+9),y,y,"air")
    # Upper promenade, edged on the outside.
    p.oval(rim,14,14,"stone_brick_wall")
    p.oval([(x-1,z-1) for x,z in rim],14,14,"air")
    for a in SIDES:
        for b in SIDES:
            for x,z in ((14,21),(20,20),(26,16),(30,10),(33,5)):
                s(a*x,0,b*z,a*x,4,b*z,WHITE)
                s(a*x,2,b*z,a*x,2,b*z,LIGHT)
            # Twin flights from each entry, with full-height side strings.
            for i in range(1,15):
                x = a*i
                s(x,0,b*25,x,13,b*27,"air")
                if i > 1:
                    s(x,0,b*25,x,i-2,b*27,STONE)
                s(x,i-1,b*25,x,i-1,b*27,stairs(0 if a>0 else 1))
                for z in (24,28):
                    s(x,0,b*z,x,i-1,b*z,IVORY)
                    s(x,i,b*z,x,i,b*z,LIGHT if i%4==0 else WHITE)
            s(a,14,b*24,a*12,14,b*24,"stone_brick_wall")
            s(a*14,14,b*24,a*14,14,b*24,"air")
            for x,z in ((5,24),(12,24),(19,26),(23,23),(27,19),(31,14),(34,8)):
                s(a*x,14,b*z,a*x,15,b*z,TRIM)
                s(a*x,16,b*z,a*x,16,b*z,LIGHT)
                s(a*x,17,b*z,a*x,17,b*z,GOLD)
            for x,z in ((5,15),(12,13),(17,10),(20,6)):
                s(a*x,5,b*z,a*x,5,b*z,LIGHT)
            for x,z in ((6,19),(12,20),(22,15),(28,8)):
                s(a*x,5,b*z,a*x,5,b*z,LIGHT)
            # Close the notch where the straight wall turns beside the aisle.
            s(a*11,3,b*14,a*11,5,b*14,STONE)
            for i in range(10):
                s(a*7,4+i,b*(14+i),a*9,4+i,b*(14+i),stairs(2 if b>0 else 3))
            s(a*7,4,b*15,a*9,4,b*15,IVORY)
            # Lit voussoirs around the fighter exits.
            s(a*21,4,b*3,a*21,8,b*3,WHITE)
            s(a*21,6,b*3,a*21,6,b*3,LIGHT)
        s(a*21,8,-2,a*26,8,2,RED)
        s(a*21,8,0,a*21,8,0,GOLD)


def hypogeum(p):
    s = p.span
    s(-19,0,-10,19,2,10,"air")
    s(-2,0,-16,2,2,16,"air")
    for a in SIDES:
        s(-1,-1,a*30,1,-1,a*11,"red_terracotta")
        for x in (-3,3):
            s(x,0,a*16,x,4,a*16,WHITE)
            s(x,2,a*16,x,2,a*16,LIGHT)
        for b in SIDES:
            # Barred cells beside the preparation rooms.
            for x in (4,9,14):
                s(a*x,0,b*4,a*x,2,b*10,STONE)
                s(a*x,2,b*4,a*x,2,b*4,LIGHT)
                if x < 14:
                    s(a*(x+1),0,b*4,a*(x+4),2,b*4,"iron_bars")
                    s(a*(x+2),0,b*4,a*(x+3),1,b*4,"air")
                    s(a*(x+2),0,b*4,a*(x+3),0,b*4,GATE.replace("east","south"))
                    s(a*(x+1),0,b*9,a*(x+3),0,b*9,"spruce_planks")
            for z,block in enumerate(("barrel","smithing_table","crafting_table","anvil","grindstone"),5):
                s(a*19,0,b*z,a*19,0,b*z,block)
            s(a*16,2,b*9,a*18,2,b*9,LIGHT)
            s(a*15,0,b*6,a*15,0,b*6,"fletching_table")
            s(a*15,0,b*7,a*15,0,b*7,"blast_furnace")
            s(a*15,0,b*10,a*18,0,b*10,"barrel")
        for x in (1,7,13,18):
            s(a*x,-1,-2,a*x,-1,2,LIGHT)
        # Rise from the outer concourse into the ring. Leave a level landing
        # on each side of the gates, with a second route to the prep hall.
        s(a*20,0,-2,a*27,7,2,"air")
        s(a*20,0,-2,a*22,3,2,STONE)
        for i in range(4):
            x = a*(26-i)
            if i:
                s(x,0,-2,x,i-1,2,STONE)
            s(x,i,-2,x,i,2,stairs(1 if a>0 else 0))
        s(a*21,4,-2,a*21,4,2,GATE)
        for b in SIDES:
            s(a*21,4,b*2,a*21,7,b*2,"iron_bars")
            s(a*17,0,b*2,a*17,2,b*17,"air")
            s(a*17,-1,b*2,a*17,-1,b*17,"red_terracotta")
            s(a*27,0,b*3,a*27,4,b*3,WHITE)
            s(a*27,2,b*3,a*27,2,b*3,LIGHT)


def honours(p):
    s = p.span
    # Imperial loggia and a carpeted approach from the upper promenade.
    s(-6,9,16,6,13,23,"air")
    s(-6,8,16,6,8,23,WHITE)
    s(-4,8,16,4,8,23,RED)
    for i in range(5):
        s(-2,9+i,19+i,2,9+i,19+i,stairs(2))
    for a in SIDES:
        for z in (16,22):
            s(a*6,9,z,a*6,15,z,WHITE)
            s(a*6,14,z,a*6,15,z,GOLD)
        s(a*5,9,16,a*5,9,22,GOLD)
        s(a*3,9,18,a*3,11,18,GOLD)
        s(a*3,9,17,a*3,9,17,RED)
        s(a*3,12,18,a*3,12,18,LIGHT)
    s(-7,16,15,7,16,23,RED)
    s(-6,17,16,6,17,22,GOLD)
    s(-4,18,17,4,18,21,RED)
    s(-2,19,18,2,19,20,WHITE)
    s(-1,20,19,1,20,19,LIGHT)
    for x in range(-6,7,3):
        s(x,15,15,x,15,15,LIGHT)
    # Winners' dais recessed into the opposite retaining wall.
    s(-4,4,-15,4,5,-15,WHITE)
    s(-4,6,-15,4,6,-15,"stone_brick_wall")
    for x,y,m in ((-3,4,"iron_block"),(0,5,GOLD),(3,4,"copper_block")):
        s(x-1,4,-14,x+1,y,-13,m)
        s(x,4,-12,x,4,-12,stairs(3))


def plans():
    p = Bowl()
    exterior(p)
    terraces(p)
    hypogeum(p)
    honours(p)
    return {"raise": (p.lines, [(0,5,23,GOLD), (0,16,52,RED),
                                (-21,4,37,"dark_oak_fence_gate"), (21,4,37,"dark_oak_fence_gate")])}
