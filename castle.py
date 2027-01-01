"""Crownwater Castle. +Z from the causeway, feet at Y=0, ramparts at Y=10."""
from structure_plan import Plan

STONE = "stone_bricks"
TRIM = "polished_andesite"
CARVED = "chiseled_stone_bricks"
DARK = "deepslate_bricks"
LIGHT = "ochre_froglight"
TEAL = "dark_prismarine"
GOLD = "gold_block"
WOOD = "spruce_planks"
GATE = 'dark_oak_fence_gate ["minecraft:cardinal_direction"="south"]'
LEAVES = 'azalea_leaves_flowered ["persistent_bit"=true,"update_bit"=false]'


def stair(direction, material="stone_brick", inverted=False):
    return f'{material}_stairs ["weirdo_direction"={direction},"upside_down_bit"={str(inverted).lower()}]'


def chest(p,x,y,z,*items,facing="north"):
    p.put(x,y,z,f'chest ["minecraft:cardinal_direction"="{facing}"]')
    for slot,(item,count) in enumerate(items):
        p.lines.append(f"replaceitem block {p.point(x,y,z)} slot.container {slot} minecraft:{item} {count}")


def grounds(p):
    for y in range(0,45,5):
        p.air(-30,y,3,30,y+4,89)
    p.box(-30,-4,3,30,-2,89,STONE)
    p.box(-30,-1,3,30,-1,89,"grass_block")
    p.box(-27,-1,35,27,-1,86,TRIM)
    p.box(-21,-1,42,21,-1,80,STONE)
    p.box(-9,-1,42,9,-1,63,"smooth_stone")
    p.box(-4,-1,3,4,-1,43,STONE)
    p.box(-2,-1,3,2,-1,43,"smooth_stone")
    for s in (-1,1):
        a,b = sorted((5*s,29*s))
        p.box(a,-3,23,b,-1,32,"water")
        p.box(4*s,0,22,4*s,0,33,"stone_brick_wall")
        for z in range(12,33,5):
            p.put(3*s,-1,z,LIGHT)
            p.box(5*s,0,z,5*s,1,z,CARVED)
            p.put(5*s,2,z,"lantern")
        for z in (6,13,20):
            p.box(7*s,0,z-2,7*s,0,z+2,LEAVES)
            p.box(18*s,0,z,18*s,2,z,"spruce_log")
            p.box(18*s-1,3,z-1,18*s+1,5,z+1,LEAVES)
            p.box(18*s,6,z,18*s,7,z,LEAVES)
        for z in (47,54,61):
            p.box(12*s-2,-1,z-2,12*s+2,-1,z+2,"grass_block")
            p.box(12*s-1,0,z,12*s+1,0,z,LEAVES)
            p.box(12*s,0,z,12*s,1,z,CARVED)
            p.put(12*s,2,z,LIGHT)
        for x in (4,9,16,20):
            for z in range(44,81,6):
                p.put(s*x,-1,z,LIGHT)
    # A low, lined basin with four blocks of promenade on either side.
    p.box(-3,0,50,3,0,56,"quartz_block")
    p.box(-2,0,51,2,0,55,"water")
    for s in (-1,1):
        for d in (-1,1):
            p.put(3*s,0,53+3*d,LIGHT)
            p.put(3*s,1,53+3*d,"stone_brick_wall")
    # A raised cross spills into a prefilled pool even on slow fluid ticks.
    for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
        p.put(a,2,53+b,"quartz_block")
    p.box(0,0,53,0,1,53,TEAL)
    p.put(0,2,53,LIGHT)
    p.put(0,3,53,"water")


def curtains(p):
    # Draw one parapet section in local coordinates on each of four walls.
    for cx,cz,nx,nz in ((0,39,0,-1),(0,83,0,1),(24,61,1,0),(-24,61,-1,0)):
        def strip(a,y,d,b,h,e,block):
            x,u = sorted((cx+a*nz+d*nx,cx+b*nz+e*nx))
            z,v = sorted((cz+a*nx+d*nz,cz+b*nx+e*nz))
            p.box(x,y,z,u,h,v,block)
        strip(-20,0,-2,20,9,2,STONE)
        strip(-20,0,2,20,1,2,DARK)
        strip(-20,7,2,20,7,2,TEAL)
        strip(-20,9,2,20,10,2,TRIM)
        strip(-20,10,-2,20,10,-2,"stone_brick_wall")
        for i in range(-18,19,3):
            strip(i,11,2,i,11,2,STONE)
            if i%6 == 0:
                strip(i,9,0,i,9,0,LIGHT)
                strip(i,0,3,i,8,3,TRIM)
                strip(i,6,3,i,6,3,LIGHT)
                strip(i,8,3,i,8,3,CARVED)
                strip(i,2,-2,i,2,-2,LIGHT)
    for s in (-1,1):
        # Three-wide flights rise towards the rear, with a solid inner cheek.
        for i in range(10):
            z = 48+i
            p.box(19*s-2,0,z,19*s+2,i,z,STONE)
            p.box(19*s-1,i,z,19*s+1,i,z,stair(2))
            p.put(17*s,i+1,z,"stone_brick_wall")
            if i%3==0:
                p.put(17*s,i,z,LIGHT)
        p.box(19*s-2,0,58,19*s+2,9,61,STONE)
        p.box(17*s,10,58,17*s,10,61,"stone_brick_wall")
        p.box(19*s-1,10,61,19*s+2,10,61,"stone_brick_wall")
        p.air(22*s,10,58,22*s,10,60)
        chest(p,23*s,10,53,("arrow",12))


def tower(p,x,z,rear):
    # Octagons made of intersecting strips, including the projecting gallery.
    def drum(r,y,h,block):
        cut = (r+1)//3
        for i in range(cut+1):
            a,b = r-i,r-cut+i
            p.box(x-a,y,z-b,x+a,h,z+b,block)
    crown = 23 if rear else 20
    drum(5,0,8,STONE)
    drum(5,0,1,DARK)
    drum(5,7,7,TEAL)
    drum(6,9,10,TRIM)
    drum(5,10,10,"air")
    drum(4,0,7,"air")
    drum(5,15,crown,STONE)
    drum(4,15,15,WOOD)
    drum(4,16,crown-1,"air")
    drum(5,crown,crown,GOLD)
    for s in (-1,1):
        for swap in (True,False):
            def face(a,y,d,b,h,e,block):
                u,v = sorted((s*d,s*e))
                if swap:
                    p.box(x+u,y,z+a,x+v,h,z+b,block)
                else:
                    p.box(x+a,y,z+u,x+b,h,z+v,block)
            for i in (-3,3):
                face(i,0,5,i,14,5,TRIM)
                face(i,8,5,i,8,5,CARVED)
                face(i,13,5,i,13,5,LIGHT)
                face(i,11,6,i,11,6,STONE)
            face(0,11,6,0,11,6,STONE)
            face(-1,17,5,1,crown-1,5,"glass")
            face(0,16,5,0,16,5,LIGHT)
            outside = (x if swap else z-61)*s > 0
            if outside:
                face(-1,2,5,1,5,5,"glass")
                face(0,1,5,0,1,5,LIGHT)
            else:
                face(-1,0,5,1,4,5,"air")
                face(-1,10,5,1,11,6,"air")
    # Both wall passages bend inward and meet at the court corner.
    sx,sz = (1 if x>0 else -1),(1 if rear else -1)
    for a,b in ((2,8),(8,2)):
        p.air(min(x-a*sx,x+sx),0,min(z-b*sz,z+sz),
              max(x-a*sx,x+sx),4,max(z-b*sz,z+sz))
    p.put(x-5*sx,5,z,LIGHT)
    p.put(x,5,z-5*sz,LIGHT)
    p.box(x-3,-1,z-3,x+3,-1,z+3,WOOD)
    # A central ladder column leaves the perimeter open for shooting.
    for y in (0,10,16):
        p.put(x,y-1,z,LIGHT)
        p.put(x+2,y-1,z,LIGHT)
    p.box(x,10,z+1,x,crown-1,z+1,"spruce_log")
    p.box(x,10,z,x,16,z,'ladder ["facing_direction"=2]')
    p.put(x,7,z,LIGHT)
    p.put(x,14,z-2,LIGHT)
    p.put(x,crown-1,z+1,LIGHT)
    chest(p,x-3,10,z+2,("arrow",8))
    if rear:
        # Keep the sleeping alcove across the room from both entrances.
        p.lines.append("structure load squiggle:beds_north "+p.point(x-2,0,z+2))
        for dx in (-3,1):
            p.put(x+dx,0,z+3,"barrel")
            p.put(x+dx,1,z+3,"lantern")
            p.box(x+dx,0,z+2,x+dx,4,z+2,"dark_oak_log")
        p.box(x-3,4,z+2,x+1,4,z+3,"red_wool")
        p.box(x-2,4,z+2,x,4,z+2,GOLD)
        p.box(x-2,0,z,x+1,0,z+1,"red_carpet")
        # A reading room and treasury occupy the high rear turrets.
        for dx in (-3,3):
            p.box(x+dx,16,z-3,x+dx,18,z-2,"bookshelf" if x<0 else "barrel")
            p.box(x+dx,16,z+2,x+dx,18,z+3,"bookshelf" if x<0 else CARVED)
            p.put(x+dx,19,z+2,"lantern")
        if x<0:
            p.put(x,16,z-3,"lectern")
            p.put(x-3,16,z,stair(1,"spruce"))
            p.put(x+3,16,z,stair(0,"spruce"))
        else:
            chest(p,x,16,z+3,("emerald",3),("gold_ingot",2))
            p.box(x-1,16,z-3,x+1,16,z-3,"barrel")
            p.put(x,17,z-3,"lantern")
        p.box(x+3,0,z-2,x+3,0,z+2,"bookshelf" if x<0 else "barrel")
        p.put(x-3,0,z-2,"crafting_table")
    else:
        p.put(x-3,16,z-3,"fletching_table")
        p.put(x+3,16,z-3,"cartography_table")
        p.box(x-2,16,z+3,x+2,16,z+3,stair(2,"spruce"))
        p.put(x-3,0,z-2,"smithing_table")
        p.put(x-3,0,z+2,"anvil")
        p.put(x+3,0,z+2,"blast_furnace")
        p.put(x+3,0,z-2,"crafting_table")
        p.put(x+3,0,z+3,"furnace")
        stock = (("bow",1),("arrow",24),("shield",1),("stone_sword",1),
                 ("bread",6),("torch",12),("iron_chestplate" if x>0 else "iron_helmet",1))
        chest(p,x,0,z-3,*stock,facing="south")
    # Flared eaves, alternating copper-coloured courses and a needle tip.
    for i,r in enumerate((6,6,5,4,4,3,3,2,2,2,1,1,1,0,0)):
        y = crown+1+i
        drum(r,y,y,TEAL if i in (0,3,6,9,12) else "warped_planks")
        if i in (1,4,7,10):
            for s in (-1,1):
                p.box(x-r//2,y,z+r*s,x+r//2,y,z+r*s,stair(2 if s<0 else 3,"dark_prismarine"))
                p.box(x+r*s,y,z-r//2,x+r*s,y,z+r//2,stair(0 if s<0 else 1,"dark_prismarine"))
    p.box(x,crown+16,z,x,crown+17,z,GOLD)
    p.put(x,crown+18,z,LIGHT)
    p.put(x,crown+19,z,"lightning_rod")


def gatehouse(p):
    p.box(-8,0,35,8,9,42,STONE)
    p.box(-7,10,35,7,10,36,TRIM)
    p.box(-8,10,42,8,10,42,"stone_brick_wall")
    p.air(-9,10,38,9,12,40)
    for s in (-1,1):
        x = 7*s
        p.box(x-1,0,33,x+1,17,37,STONE)
        for y in (1,9,14,17):
            p.box(x-1,y,33,x+1,y,37,GOLD if y==14 else TRIM)
        p.box(x,3,33,x,8,33,"cyan_wool")
        p.put(x,5,33,GOLD)
        p.box(x,11,33,x,13,33,LIGHT)
        p.box(x-2,18,32,x+2,18,38,TEAL)
        p.box(x-1,19,33,x+1,21,37,"warped_planks")
        p.box(x,22,34,x,23,36,TEAL)
        p.put(x,24,35,GOLD)
        p.put(x,25,35,"lantern")
        p.box(5*s,0,34,5*s,7,34,TRIM)
        p.box(4*s,0,34,4*s,6,34,GOLD)
        p.put(5*s,4,34,LIGHT)
        p.put(3*s,7,34,GOLD)
        p.put(4*s,7,34,GOLD)
        p.put(2*s,8,34,GOLD)
        p.put(3*s,8,34,GOLD)
        p.box(3*s,5,35,3*s,5,42,stair(0 if s>0 else 1,inverted=True))
        for z in (36,41):
            p.put(4*s,3,z,LIGHT)
        p.put(4*s,9,39,LIGHT)
    p.box(-1,9,34,1,9,34,GOLD)
    for w,h in ((3,4),(2,5),(1,6)):
        p.air(-w,0,35,w,h,42)
    # A full-height grille above the three independently operable leaves.
    p.box(-3,0,38,3,4,38,"iron_bars")
    p.box(-2,5,38,2,5,38,"iron_bars")
    p.put(0,6,38,"iron_bars")
    for x in (-2,2):
        p.box(x,0,38,x,4,38,"dark_oak_log")
        p.put(x,2,38,LIGHT)
    p.box(-1,0,38,1,0,38,GATE)
    p.air(-1,1,38,1,1,38)
    p.box(-1,2,38,1,2,38,"dark_oak_log")
    # Crown relief above the arch, with a roofed passage behind.
    p.box(-5,10,35,5,15,36,STONE)
    p.box(-4,10,34,4,15,34,TEAL)
    p.box(-2,11,34,2,12,34,GOLD)
    for x in (-2,0,2):
        p.put(x,13,34,GOLD)
        p.put(x,14,34,LIGHT)
    for i in range(5):
        p.box(-5,16+i,33+i,5,16+i,43-i,TEAL if i%2==0 else "warped_planks")
    p.box(-5,21,38,5,21,38,GOLD)
    p.box(-5,10,42,5,15,42,STONE)
    p.box(-3,12,42,3,14,42,"glass")
    p.put(0,15,39,LIGHT)


def hall(p):
    p.box(-13,0,64,13,14,78,STONE)
    p.air(-12,0,65,12,13,77)
    p.box(-12,-1,65,12,-1,77,WOOD)
    for w,h in ((4,5),(3,6),(2,7),(1,8)):
        p.air(-w,0,64,w,h,64)
        p.box(-w,h+1,63,w,h+1,63,GOLD)
    for s in (-1,1):
        p.box(5*s,0,63,5*s,6,63,GOLD)
        p.box(6*s,0,62,6*s,13,63,TRIM)
        p.box(6*s,4,62,6*s,10,62,"cyan_wool")
        p.put(6*s,6,62,GOLD)
        for x in (8,11):
            p.box(x*s,2,64,x*s,11,64,"glass")
            p.put(x*s,1,64,LIGHT)
        for z in (65,71,77):
            p.box(min(13*s,14*s),0,z,max(13*s,14*s),13,z,TRIM)
            p.box(9*s,0,z,9*s,13,z,"dark_oak_log")
            p.box(9*s,0,z,9*s,1,z,CARVED)
            p.box(9*s,10,z,9*s,12,z,GOLD)
            p.box(-9,13,z,9,13,z,"dark_oak_log")
            p.put(9*s,2,z,LIGHT)
        for z in (68,74):
            p.box(13*s,2,z-1,13*s,10,z+1,"glass")
            p.box(13*s,1,z-1,13*s,1,z+1,LIGHT)
            p.box(11*s,0,z-1,11*s,0,z+1,stair(0 if s>0 else 1,"spruce"))
            p.box(6*s,0,z-1,6*s,0,z+1,stair(0 if s>0 else 1,"dark_oak"))
            p.box(4*s,-1,z-1,4*s,-1,z+1,LIGHT)
            p.box(4*s,0,z-1,4*s,0,z+1,"white_carpet")
        p.box(7*s,1,78,7*s,11,78,"glass")
        p.box(4*s,4,77,4*s,11,77,"red_wool")
        p.put(4*s,5,77,GOLD)
        p.box(2*s,-1,60,2*s,-1,73,GOLD)
        for z in (65,71,77):
            p.put(2*s,-1,z,LIGHT)
        for z in (64,70,76):
            p.put(15*s,15,z,LIGHT)
        for x in (3,10):
            for z in (62,80):
                p.put(x*s,15,z,LIGHT)
    p.box(-1,0,60,1,0,73,"red_carpet")
    p.box(-4,0,74,4,0,77,"quartz_block")
    p.box(-3,0,73,3,0,73,stair(2))
    p.box(-2,1,76,2,6,76,GOLD)
    p.box(-1,1,76,1,6,76,"red_wool")
    p.box(-1,1,75,1,1,75,stair(2,"dark_oak"))
    for x in (-2,2):
        p.put(x,1,75,GOLD)
        p.put(x,2,75,"lantern")
        p.put(x,7,76,LIGHT)
    p.put(0,7,76,GOLD)
    p.put(0,8,76,LIGHT)
    for z in (67,72):
        p.box(0,10,z,0,13,z,"dark_oak_fence")
        p.box(-3,9,z,3,9,z,GOLD)
        p.box(0,9,z-2,0,9,z+2,GOLD)
        for x,d in ((-3,0),(3,0),(0,2),(0,-2),(0,0)):
            p.put(x,8,z+d,LIGHT)
            p.put(x,7,z+d,'lantern ["hanging"=true]')
    # Steep, hipped great roof and central lantern.
    for i in range(10):
        w = 15-i
        p.box(-w,15+i,62+i,w,15+i,80-i,TEAL if i%3==0 else "warped_planks")
        for s in (-1,1):
            p.box(w*s,15+i,62+i,w*s,15+i,80-i,GOLD)
    p.box(-3,22,68,3,28,74,STONE)
    for s in (-1,1):
        p.box(-1,25,71+3*s,1,27,71+3*s,LIGHT)
        p.box(3*s,25,70,3*s,27,72,LIGHT)
    for i,w in enumerate((4,3,3,2,2,1,1)):
        p.box(-w,29+i,71-w,w,29+i,71+w,TEAL if i%2==0 else "warped_planks")
    p.box(0,36,71,0,40,71,GOLD)
    p.box(1,38,71,5,40,71,"cyan_wool")
    p.put(3,39,71,GOLD)


def plans():
    p = Plan()
    grounds(p)
    curtains(p)
    for x in (-24,24):
        for z in (39,83):
            tower(p,x,z,z==83)
    gatehouse(p)
    hall(p)
    return {"raise": (p.lines, [(0,40,71,GOLD),(0,0,38,"dark_oak_fence_gate"),
                                (-24,0,36,"chest"),(24,40,83,GOLD),(0,1,75,"dark_oak_stairs")])}
