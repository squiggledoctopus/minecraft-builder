"""Lantern Cottage. Local +Z leads from the garden into the great hall."""

LEAVES = 'azalea_leaves_flowered ["persistent_bit"=true,"update_bit"=false]'
BEAM = 'oak_log ["pillar_axis"="x"]'
LIGHT = 'lantern ["hanging"=true]'
NORTH = ' ["minecraft:cardinal_direction"="north"]'


def stair(direction, wood="spruce", inverted=False):
    return f'{wood}_stairs ["weirdo_direction"={direction},"upside_down_bit"={str(inverted).lower()}]'


def point(x, y, z):
    return f"~{x+10} ~{y} ~{z+16}"


def generate():
    lines = []

    def put(x, y, z, block):
        lines.append(f"setblock {point(x,y,z)} minecraft:{block}")

    def fill(x, y, z, a, b, c, block):
        lines.append(f"fill {point(x,y,z)} {point(a,b,c)} minecraft:{block}")

    def flower(x, y, z, plant="poppy"):
        lines.append(f"structure load squiggle:pot_{plant} {point(x,y,z)}")

    fill(-9,0,-13,23,20,20,"air")
    fill(-9,-1,-13,23,-1,20,"grass_block")
    fill(-2,-3,5,15,2,16,"stone_bricks")
    fill(-1,-1,6,14,-1,15,"oak_planks")
    fill(-1,0,6,14,2,15,"air")
    for x in (-2,2,6,8,12,15):
        for z in (5,16):
            fill(x,0,z,x,2,z,"spruce_log")
            put(x,0,z,"chiseled_stone_bricks")
    for x in (-1,3,9,13):
        for z in (5,16):
            fill(x,1,z,x+1,2,z,"glass")
    for x in (-2,15):
        for z in (7,11,14):
            fill(x,1,z,x,2,z+1,"glass")
            put(x,0,z,"mossy_stone_bricks")
    fill(7,0,5,7,2,5,"air")

    # Jettied sleeping wing and recessed library. The gallery joins both.
    for left,right,front in ((-3,8,3),(8,17,6)):
        fill(left,3,front,right,3,17,"spruce_planks")
        fill(left,4,front,right,8,17,"white_terracotta")
        fill(left+1,4,front+1,right-1,8,16,"air")
        for z in (front,17):
            fill(left,3,z,right,3,z,BEAM)
            fill(left,8,z,right,8,z,BEAM)
            for x in (left,left+4,right-4,right):
                fill(x,4,z,x,7,z,"oak_log")
            for x in (left+1,right-3):
                fill(x,5,z,x+2,6,z,"glass")
                outside = z-1 if z == front else z+1
                fill(x,4,outside,x+2,4,outside,"spruce_planks")
                flower(x,5,outside)
                flower(x+2,5,outside,"cornflower")
    fill(8,4,8,8,7,15,"air")
    for x in (-3,17):
        for z in (8,13):
            fill(x,4,z,x,7,z,"oak_log")
            fill(x,5,z+1,x,6,z+3,"glass")
        for z in (7,12,16):
            outside = x+1 if x>0 else x-1
            fill(outside,-2,z,outside,1,z,"stone_bricks")
            put(outside,2,z,stair(1 if x>0 else 0,"stone_brick",True))
            put(outside,3,z,"oak_log")
    # Steep tiled roofs with swept wooden verges and projecting finials.
    for centre,radius,start,base in ((2,6,1,9),(13,5,4,8)):
        for side in (-1,1):
            for d in range(1,radius+1):
                x = centre+side*d
                y = base+radius-d
                uphill = 0 if side<0 else 1
                fill(x,y-1,start,x,y-1,19,"deepslate_tiles")
                fill(x,y,start,x,y,19,stair(uphill,"dark_oak"))
                for z,wall in ((start,start+2),(19,17)):
                    if y>10:
                        fill(x,9,wall,x,y-2,wall,"white_terracotta")
                    put(x,y,z,stair(uphill))
                    put(x,y-1,z,stair(uphill,"spruce",True))
                    put(x,y-1,wall,"spruce_log")
                    if d==radius:
                        put(x,y,z,"oak_log")
                        put(x,y-1,z,LIGHT)
        peak = base+radius
        fill(centre,peak,start-1,centre,peak,20,"dark_oak_planks")
        for z,wall in ((start-1,start+2),(20,17)):
            fill(centre,8,wall,centre,peak-1,wall,"spruce_log")
            fill(centre,peak+1,z,centre,peak+2,z,"spruce_fence")
            put(centre,peak-1,z,LIGHT)
            for x in (centre-1,centre+1):
                fill(x,9,wall,x,10,wall,"glass")
            fill(centre-2,8,wall,centre+2,8,wall,BEAM)
    # Cross gable over the valley prevents a slot between the two roofs.
    for d in range(-4,5):
        y = 13-abs(d)
        fill(6,8,12+d,10,y,12+d,"deepslate_tiles")
    fill(7,8,9,9,9,15,"air")
    fill(8,8,8,8,8,8,"spruce_log")
    fill(8,8,16,8,8,17,"spruce_log")

    # Wrap the front gallery around a colonnaded porch.
    fill(-3,3,0,8,3,2,"spruce_planks")
    fill(-3,4,0,8,4,0,"spruce_fence")
    for x in (-3,1,5,8):
        fill(x,-2,0,x,0,0,"stone_bricks")
        fill(x,1,0,x,3,0,"oak_log")
        put(x,4,0,"spruce_log")
        put(x,5,0,"lantern")
        for dx in (-1,1):
            put(x+dx,2,0,stair(int(dx>0),"spruce",True))
    for x in (-3,8):
        fill(x,4,1,x,4,2,"spruce_fence")
    fill(1,4,3,2,6,3,"air")
    for x in (6,8):
        fill(x,0,4,x,2,4,"oak_log")
        put(x,2,3,LIGHT)
    fill(6,-1,-13,8,-1,5,"cobblestone")
    fill(7,-1,-13,7,-1,5,"andesite")
    fill(-3,-1,0,5,-1,4,"spruce_planks")
    fill(-2,0,3,1,0,3,stair(2))
    put(2,0,3,"barrel")
    flower(2,1,3)
    # Raised east terrace with its own stair and a sheltered return to the hall.
    fill(13,-2,2,21,2,5,"stone_bricks")
    fill(13,3,2,21,3,5,"oak_planks")
    fill(13,4,2,17,4,2,"spruce_fence")
    fill(12,3,2,12,3,5,"spruce_planks")
    put(12,4,2,"spruce_fence")
    fill(12,4,3,12,4,5,"spruce_fence")
    fill(21,4,2,21,4,5,"spruce_fence")
    fill(18,4,5,20,4,5,"spruce_fence")
    fill(13,4,6,13,6,6,"air")
    for i in range(4):
        fill(18,-1,i-2,20,i-1,i-2,"stone_bricks")
        fill(18,i,i-2,20,i,i-2,stair(2,"stone_brick"))
        for x in (17,21):
            fill(x,-1,i-2,x,i,i-2,"stone_bricks")
            put(x,i+1,i-2,"spruce_fence")
    for x in (13,17,21):
        put(x,4,2,"oak_log")
        put(x,5,2,"lantern")

    # Hanging greenery and carved knee braces beneath the eaves.
    for x,z in ((-3,2),(8,2),(9,5),(17,5)):
        put(x,7,z,"oak_log")
        put(x,6,z,stair(2,"spruce",True))
        put(x,5,z,LEAVES)
    for x in (-2,5,15):
        put(x,8,2 if x<8 else 5,BEAM)
    for x,z in ((-3,4),(14,1),(15,1),(16,1),(-1,17),(14,17)):
        put(x,0,z,LEAVES)
    fill(14,1,1,15,1,1,LEAVES)
    for x in (14,16,20):
        fill(x,0,2,x,2,2,"chiseled_stone_bricks")

    # Double flight with a railed opening.
    fill(10,3,8,11,3,11,"air")
    for i in range(4):
        fill(10,i,8+i,11,i,8+i,stair(2))
    for x in (9,12):
        fill(x,4,7,x,4,11,"spruce_fence")
    fill(10,4,7,11,4,7,"spruce_fence")
    for z in (7,12,16):
        fill(-3,8,z,17,8,z,BEAM)
        for x in (0,6,14):
            put(x,7,z,"spruce_fence")
            put(x,6,z,LIGHT)
    for x in (0,6,13):
        for z in (8,14):
            put(x,2,z,LIGHT)

    # Brick chimney, limestone belts, corbelled crown and two chimney pots.
    fill(3,0,13,5,3,14,"brick_block")
    fill(4,4,13,5,17,14,"brick_block")
    for y in (4,8,14,17):
        fill(4,y,13,5,y,14,"stone_bricks")
    fill(3,18,12,6,18,15,"stone_bricks")
    for x in (4,5):
        put(x,19,13,"campfire")
        put(x,20,13,"stone_brick_slab")
    fill(4,0,13,4,1,13,"air")
    put(4,-1,13,"stone_bricks")
    put(4,0,13,"campfire")
    fill(4,0,12,4,1,12,"iron_bars")
    fill(3,2,12,5,2,12,"stone_bricks")
    put(3,0,12,"crafting_table")
    put(5,0,12,"chest"+NORTH)
    put(2,0,12,"furnace"+NORTH)
    fill(-1,0,7,-1,0,14,"spruce_planks")
    put(-1,0,11,"smoker")
    put(-1,0,9,"barrel")
    flower(-1,1,7)
    fill(2,0,8,6,0,10,"red_carpet")
    fill(3,0,9,5,0,9,"orange_carpet")
    put(4,0,9,"yellow_carpet")
    fill(2,0,7,5,0,7,stair(3))
    fill(1,0,8,1,0,10,stair(1))
    # Banquet table, pantry and a workshop tucked under the stairs.
    fill(9,0,13,12,0,13,"oak_planks")
    fill(9,1,13,12,1,13,"white_carpet")
    fill(9,0,14,12,0,14,stair(2))
    fill(14,0,12,14,1,15,"barrel")
    fill(12,0,8,12,1,11,"bookshelf")
    put(14,0,9,"cartography_table")
    put(14,0,10,"smithing_table")
    put(14,0,11,"crafting_table")
    fill(9,0,10,9,0,11,"bookshelf")
    # Canopied beds and window seat facing the balcony.
    fill(4,4,5,5,5,5,"spruce_planks")
    for x in (3,6):
        fill(x,4,5,x,6,5,"oak_log")
        fill(x,4,7,x,6,7,"spruce_fence")
    fill(3,7,5,6,7,7,"red_wool")
    lines.append("structure load squiggle:beds_north "+point(4,4,6))
    fill(3,4,9,6,4,10,"red_carpet")
    fill(4,4,9,5,4,9,"orange_carpet")
    fill(-2,4,8,-2,4,11,stair(1))
    fill(-2,4,13,1,6,13,"bookshelf")
    fill(6,4,14,7,4,14,"spruce_planks")
    flower(6,5,14,"cornflower")
    put(7,4,13,stair(3))
    fill(12,4,13,12,5,14,"barrel")
    fill(13,4,16,16,6,16,"bookshelf")
    fill(13,4,9,15,4,12,"cyan_carpet")
    fill(16,4,9,16,4,12,stair(0))
    put(14,4,11,"lectern")
    fill(9,4,16,11,5,16,"bookshelf")

    # Hedged kitchen garden, flowering orchard and approach lamps.
    fill(9,0,1,13,0,4,"spruce_planks")
    fill(10,0,2,12,0,3,'farmland ["moisturized_amount"=7]')
    put(11,0,2,"water")
    fill(10,1,2,10,1,3,"carrots")
    fill(11,1,3,12,1,3,"wheat")
    put(12,1,2,"carrots")
    for x,z in ((-5,-4),(16,-8),(-6,13),(20,15)):
        fill(x,0,z,x,4,z,"oak_log")
        fill(x-2,3,z-1,x+2,4,z+1,LEAVES)
        fill(x-1,3,z-2,x+1,4,z+2,LEAVES)
        fill(x-1,5,z-1,x+1,5,z+1,LEAVES)
        put(x,6,z,LEAVES)
    for x,z in ((1,-3),(12,-4),(-5,5),(21,10),(4,-10),(10,-11),(-1,19)):
        fill(x-2,0,z,x+1,0,z,LEAVES)
        put(x,1,z,LEAVES)
        for dx,plant in enumerate(("poppy","oxeye_daisy","cornflower")):
            put(x+dx-1,0,z-1,plant)
    for z in (-9,-3):
        for x in (5,9):
            put(x,0,z,"stone_bricks")
            put(x,1,z,"spruce_fence")
            put(x,2,z,"lantern")
    return lines
