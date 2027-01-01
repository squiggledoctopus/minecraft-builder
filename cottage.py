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

    fill(-9,0,-13,23,22,26,"air")
    fill(-9,-1,-13,23,-1,26,"grass_block")
    fill(-4,-3,5,15,4,22,"stone_bricks")
    fill(-3,-1,6,14,-1,21,"oak_planks")
    fill(-3,0,6,14,4,21,"air")
    for x in (-4,2,6,8,12,15):
        for z in (5,22):
            fill(x,0,z,x,4,z,"spruce_log")
            put(x,0,z,"chiseled_stone_bricks")
    for x in (-2,3,9,13):
        for z in (5,22):
            fill(x,1,z,x+1,4,z,"glass")
    for x in (-4,15):
        for z in (7,11,15,19):
            fill(x,1,z,x,4,z+1,"glass")
            put(x,0,z,"mossy_stone_bricks")
    fill(7,0,5,8,3,5,"air")
    fill(7,3,5,8,3,5,"glass")
    fill(9,0,5,9,4,5,"spruce_log")

    fill(6,4,5,9,4,5,BEAM)

    # Jettied sleeping wing and recessed library. The gallery joins both.
    for left,right,front in ((-3,8,3),(8,17,6)):
        fill(left,5,front,right,5,23,"spruce_planks")
        fill(left,6,front,right,10,23,"white_terracotta")
        fill(left+1,6,front+1,right-1,10,22,"air")
        for z in (front,23):
            fill(left,5,z,right,5,z,BEAM)
            fill(left,10,z,right,10,z,BEAM)
            for x in (left,left+4,right-4,right):
                fill(x,6,z,x,9,z,"oak_log")
            for x in (left+1,right-3):
                fill(x,7,z,x+2,8,z,"glass")
                if z == 6 and x == 14:  # Double doorway to the terrace.
                    continue
                outside = z-1 if z == front else z+1
                fill(x,6,outside,x+2,6,outside,"spruce_planks")
                flower(x,7,outside)
                flower(x+2,7,outside,"cornflower")
    fill(8,6,8,8,9,21,"air")
    fill(-5,5,5,-4,5,22,"spruce_planks")
    for x in (-3,17):
        for z in (8,13,18):
            fill(x,6,z,x,9,z,"oak_log")
            fill(x,7,z+1,x,8,z+3,"glass")
        for z in (7,12,17,22):
            outside = x+1 if x>0 else x-2
            fill(outside,-2,z,outside,3,z,"stone_bricks")
            put(outside,4,z,stair(1 if x>0 else 0,"stone_brick",True))
            put(outside,5,z,"oak_log")

    # Steep tiled roofs with swept wooden verges and projecting finials.
    for centre,radius,start,base in ((2,6,1,11),(13,5,4,10)):
        for side in (-1,1):
            for d in range(1,radius+1):
                x = centre+side*d
                y = base+radius-d
                uphill = 0 if side<0 else 1
                fill(x,y-1,start,x,y-1,25,"deepslate_tiles")
                fill(x,y,start,x,y,25,stair(uphill,"dark_oak"))
                for z,wall in ((start,start+2),(25,23)):
                    if y>12:
                        fill(x,11,wall,x,y-2,wall,"white_terracotta")
                    put(x,y,z,stair(uphill))
                    put(x,y-1,z,stair(uphill,"spruce",True))
                    put(x,y-1,wall,"spruce_log")
                    if d==radius:
                        put(x,y,z,"oak_log")
                        put(x,y-1,z,LIGHT)
        peak = base+radius
        fill(centre,peak,start-1,centre,peak,26,"dark_oak_planks")
        for z,wall in ((start-1,start+2),(26,23)):
            fill(centre,10,wall,centre,peak-1,wall,"spruce_log")
            fill(centre,peak+1,z,centre,peak+2,z,"spruce_fence")
            put(centre,peak-1,z,LIGHT)
            for x in (centre-1,centre+1):
                fill(x,11,wall,x,12,wall,"glass")
            fill(centre-2,10,wall,centre+2,10,wall,BEAM)
    # Cross gable over the valley prevents a slot between the two roofs.
    for d in range(-4,5):
        y = 15-abs(d)
        fill(6,10,18+d,10,y,18+d,"deepslate_tiles")
    fill(7,10,15,9,11,21,"air")
    fill(8,10,8,8,10,14,"spruce_log")
    fill(8,10,22,8,10,23,"spruce_log")

    # Wrap the front gallery around a colonnaded porch.
    fill(-3,5,0,8,5,2,"spruce_planks")
    fill(-3,6,0,8,6,0,"spruce_fence")
    for x in (-3,1,5,8):
        fill(x,-2,0,x,0,0,"stone_bricks")
        fill(x,1,0,x,5,0,"oak_log")
        put(x,6,0,"spruce_log")
        put(x,7,0,"lantern")
        for dx in (-1,1):
            put(x+dx,4,0,stair(int(dx>0),"spruce",True))
    for x in (-3,8):
        fill(x,6,1,x,6,2,"spruce_fence")
    fill(1,6,3,2,8,3,"air")
    fill(9,5,3,9,5,6,"oak_log")
    for x in (6,9):
        fill(x,0,4,x,4,4,"oak_log")
        put(x,4,3,LIGHT)
    fill(6,-1,-13,8,-1,5,"cobblestone")
    fill(7,-1,-13,7,-1,5,"andesite")
    fill(-3,-1,0,5,-1,4,"spruce_planks")
    fill(-2,0,3,1,0,3,stair(2))
    put(2,0,3,"barrel")
    flower(2,1,3)
    # Raised east terrace with its own stair and a sheltered return to the hall.
    fill(13,-2,2,21,4,5,"stone_bricks")
    fill(13,5,2,21,5,5,"oak_planks")
    fill(13,6,2,17,6,2,"spruce_fence")
    fill(12,5,2,12,5,5,"spruce_planks")
    put(12,6,2,"spruce_fence")
    fill(12,6,3,12,6,5,"spruce_fence")
    fill(21,6,2,21,6,5,"spruce_fence")
    fill(18,6,5,20,6,5,"spruce_fence")
    fill(14,6,6,15,8,6,"air")
    for i in range(6):
        fill(18,-1,i-4,20,i-1,i-4,"stone_bricks")
        fill(18,i,i-4,20,i,i-4,stair(2,"stone_brick"))
        for x in (17,21):
            fill(x,-1,i-4,x,i,i-4,"stone_bricks")
            put(x,i+1,i-4,"spruce_fence")
    for x in (13,17,21):
        put(x,6,2,"oak_log")
        put(x,7,2,"lantern")

    # Hanging greenery and carved knee braces beneath the eaves.
    for x,z in ((-3,2),(8,2),(8,5),(17,5)):
        put(x,9,z,"oak_log")
        put(x,8,z,stair(2,"spruce",True))
        put(x,7,z,LEAVES)
    for x in (-2,5,15):
        put(x,10,2 if x<8 else 5,BEAM)
    for x,z in ((-3,4),(14,1),(15,1),(16,1),(-1,23),(14,23)):
        put(x,0,z,LEAVES)
    fill(14,1,1,15,1,1,LEAVES)
    for x in (14,16,20):
        fill(x,0,2,x,4,2,"chiseled_stone_bricks")

    # Each opening has a solid lintel and two independently hinged leaves.
    for left, floor, front in ((7,0,5),(1,6,3),(14,6,6)):
        fill(left,floor+2,front,left+1,floor+2,front,BEAM)
        for dx, hinge in enumerate(("right","left")):
            lines.append(f"structure load squiggle:door_{hinge} "+point(left+dx,floor,front))

    # Open the stair hall through both storeys. Dark strings frame pale treads.
    fill(9,5,12,12,5,17,"air")
    for i in range(6):
        z = 12+i
        fill(10,i,z,11,i,z,stair(2))
        if i:
            fill(10,i-1,z,11,i-1,z,stair(3,"dark_oak",True))
        for x in (9,12):
            put(x,i,z,"dark_oak_planks")
            if i:
                put(x,i-1,z,stair(3,"dark_oak",True))
            put(x,i+1,z,"dark_oak_fence")
    for x in (9,12):
        for y,z in ((0,12),(5,17)):
            fill(x,y,z,x,y+1,z,"stripped_spruce_log")
            put(x,y+2,z,"lantern")
    for x in (8,13):
        fill(x,6,11,x,6,17,"spruce_fence")


    fill(9,6,11,12,6,11,"spruce_fence")

    # A suspended brass lantern wheel visible from the vestibule and landing.
    for z in (7,12,17,22):
        fill(-3,10,z,17,10,z,BEAM)
    fill(10,10,12,10,10,17,"spruce_log")
    put(10,9,14,"ochre_froglight")
    for x,z in ((9,14),(11,14),(10,13),(10,15)):
        put(x,9,z,"dark_oak_fence")
        put(x,8,z,LIGHT)
    for x,z in ((0,7),(0,12),(6,12),(14,7),(14,12),(0,17),(6,17),(14,17)):
        put(x,9,z,"spruce_fence")
        put(x,8,z,LIGHT)
    for x,z in ((0,8),(0,14),(6,8),(6,14),(13,8),(10,19),(12,19),(0,19),(14,14)):
        put(x,4,z,LIGHT)

    # Broad inglenook with a recessed fire, low guard and tapered stone hood.
    fill(1,-1,17,7,-1,20,"polished_andesite")
    fill(2,0,18,6,3,20,"stone_bricks")
    fill(3,0,18,5,2,19,"air")
    fill(3,0,20,5,2,20,"brick_block")
    fill(3,0,19,5,0,19,"campfire")
    fill(3,0,18,5,0,18,"iron_bars")
    fill(3,2,18,5,2,18,"stone_bricks")
    fill(2,3,17,6,3,17,BEAM)
    fill(2,4,18,6,4,20,"stone_bricks")
    fill(3,4,17,5,4,17,"brick_block")
    put(4,4,17,"chiseled_stone_bricks")
    for x in (2,6):
        put(x,0,17,"chiseled_stone_bricks")
        fill(x,1,17,x,2,17,"stone_brick_wall")
        put(x,2,18,stair(int(x==2),"stone_brick",True))
        put(x,4,17,stair(int(x==6),"stone_brick"))
    for x in (1,7):
        put(x,3,17,"dark_oak_planks")
        put(x,2,17,LIGHT)
        put(x,0,19,"bookshelf")
        flower(x,1,19)
    fill(3,5,19,5,5,20,"brick_block")
    fill(4,6,19,5,19,20,"brick_block")
    for y in (6,10,16,19):
        fill(4,y,19,5,y,20,"stone_bricks")
    fill(3,20,18,6,20,21,"stone_bricks")
    for x in (4,5):
        put(x,21,19,"campfire")
        put(x,22,19,"stone_brick_slab")

    # Scullery with a tiled floor, copper backsplash and a serving counter.
    fill(-3,-1,7,1,-1,21,"polished_andesite")
    for x in range(-3,2):
        for z in range(7,22):
            if (x+z)%2:
                put(x,-1,z,"smooth_stone")
    fill(-3,0,7,-3,0,21,"spruce_planks")
    fill(-2,0,21,2,0,21,"spruce_planks")
    put(-3,0,11,"smoker")
    put(-3,0,9,"barrel")
    put(-3,0,13,"cauldron")
    put(0,0,21,"furnace"+NORTH)
    put(1,0,21,"crafting_table")
    put(-1,0,21,"chest"+NORTH)
    put(0,1,21,"cut_copper")
    put(0,2,21,stair(2,"stone_brick",True))
    flower(-3,1,7)
    flower(-3,1,20,"cornflower")
    put(-3,1,10,"cake")

    # Fireside seating and woven diamond rug.
    for x in range(2,7):
        for z in range(12,15):
            if (x,z)==(4,13):
                continue
            distance = abs(x-4)+abs(z-13)
            put(x,0,z,("yellow","orange","red","brown")[distance]+"_carpet")
    fill(2,0,11,5,0,11,stair(3,"dark_oak"))
    fill(1,0,12,1,0,14,stair(1,"dark_oak"))
    put(1,0,11,"barrel")
    put(1,1,11,"lantern")
    put(6,0,11,"spruce_slab")
    put(4,0,13,"dark_oak_slab")

    # Trestle ends support a half-thick top. Leave the entire row behind
    # the table open for knees and for walking between the individual chairs.
    for x in (9,13):
        put(x,0,19,stair(int(x==9),"dark_oak",True))
        put(x,1,19,"white_carpet")
    fill(10,0,19,12,0,19,'spruce_slab ["minecraft:vertical_half"="top"]')
    put(10,1,19,"cake")
    flower(11,1,19,"cornflower")
    put(12,1,19,"white_carpet")
    for x in (9,11,13):
        put(x,0,21,stair(2,"dark_oak"))
        put(x,0,20,"green_carpet")
    for x in (8,14):
        put(x,0,21,"barrel")
        put(x,1,21,"lantern")
    put(14,0,15,"cartography_table")
    put(14,0,16,"smithing_table")
    put(14,0,17,"crafting_table")
    put(14,1,16,"brewing_stand")

    # Four-poster suite. A fine border around the fabric canopy, hanging
    # bedside lamps and a pair of pierced timber screens frame the bed.
    fill(4,6,5,5,7,5,"stripped_spruce_log")
    for x in (3,6):
        fill(x,6,5,x,8,5,"oak_log")
        fill(x,6,7,x,8,7,"dark_oak_fence")
        fill(x,9,5,x,9,7,"dark_oak_slab")
    fill(4,9,5,5,9,7,"red_wool")
    for x in (2,7):
        put(x,6,6,"barrel")
        put(x,7,6,"lantern")
    lines.append("structure load squiggle:beds_north "+point(4,6,6))
    for x in range(2,7):
        for z in range(9,12):
            if (x,z)==(6,10):
                continue
            put(x,6,z,"orange_carpet" if x==4 or z==10 else "red_carpet")
    for x in (1,6):
        fill(x,6,10,x,7,10,"bookshelf")
        put(x,8,10,"spruce_fence")
        put(x,9,10,"spruce_log")
    fill(1,10,10,6,10,10,BEAM)
    fill(-2,6,8,-2,6,11,stair(1))
    put(-2,6,12,"jukebox")
    put(-2,6,13,"barrel")
    # Garden conservatory beneath the high gable.
    for x in (-2,2):
        put(x,6,21,"barrel")
        fill(x,7,21,x,8,21,LEAVES)
        put(x,10,21,"spruce_log")
        put(x,9,21,'cave_vines_head_with_berries ["growing_plant_age"=25]')
    fill(-1,6,22,1,6,22,stair(2))
    fill(-1,6,20,1,6,20,"spruce_slab")
    fill(6,6,22,7,6,22,"spruce_planks")
    flower(6,7,22,"cornflower")
    put(7,6,21,stair(3))

    # Moon library. A luminous crescent in a lapis field over the book stacks
    # is the first thing visible as the player comes up through the stairwell.
    put(12,6,21,"barrel")
    fill(9,6,22,16,7,22,"bookshelf")
    for x in (9,16):
        fill(x,8,22,x,9,22,"bookshelf")
        fill(x,6,21,x,7,21,"bookshelf")
        put(x,8,21,"lantern")
    for y,row in enumerate(("..oo..",".oo..*",".o....",".oo..*","..oo.."),7):
        for x,symbol in enumerate(row,10):
            if (x,y)==(10,11):  # Leave the roof lining intact.
                continue
            put(x,y,22,{".":"blue_terracotta","o":"pearlescent_froglight",
                         "*":"ochre_froglight"}[symbol])
    fill(12,12,22,14,12,22,BEAM)
    fill(14,6,15,15,6,18,"cyan_carpet")
    fill(16,6,15,16,6,18,stair(0))
    put(14,6,20,"enchanting_table")
    put(15,6,17,"lectern")


    # Hedged kitchen garden, flowering orchard and approach lamps.
    fill(9,0,1,13,0,4,"spruce_planks")
    fill(10,0,2,12,0,3,'farmland ["moisturized_amount"=7]')
    put(11,0,2,"water")
    fill(10,1,2,10,1,3,"carrots")
    fill(11,1,3,12,1,3,"wheat")
    put(12,1,2,"carrots")
    for x,z in ((-5,-4),(16,-8),(-7,18),(20,20)):
        fill(x,0,z,x,4,z,"oak_log")
        fill(x-2,3,z-1,x+2,4,z+1,LEAVES)
        fill(x-1,3,z-2,x+1,4,z+2,LEAVES)
        fill(x-1,5,z-1,x+1,5,z+1,LEAVES)
        put(x,6,z,LEAVES)
    for x,z in ((1,-3),(12,-4),(-7,5),(21,10),(4,-10),(10,-11),(-1,25)):
        fill(x-2,0,z,x+1,0,z,LEAVES)
        put(x,1,z,LEAVES)
        for dx,plant in enumerate(("poppy","oxeye_daisy","cornflower")):
            put(x+dx-1,0,z-1,plant)
    for z in (-9,-3):
        for x in (5,9):
            put(x,0,z,"stone_bricks")
            put(x,1,z,"spruce_fence")
            put(x,2,z,"lantern")
    # Stock once at construction. Keep most slots available for the player.
    supplies = {
        (2,0,3): (("iron_hoe",1), ("wheat_seeds",8), ("bone_meal",6)),
        (-3,0,9): (("potato",4), ("carrot",4)),
        (-1,0,21): (("bread",4), ("apple",3), ("honey_bottle",2)),
        (1,0,11): (("coal",6), ("torch",8)),
        (8,0,21): (("pumpkin_pie",2),),
        (14,0,21): (("cookie",6),),
        (2,6,6): (("compass",1), ("clock",1)),
        (7,6,6): (("spyglass",1), ("emerald",3)),
        (-2,6,13): (("music_disc_cat",1), ("music_disc_blocks",1)),
        (-2,6,21): (("shears",1), ("flower_pot",2)),
        (2,6,21): (("golden_apple",1),),
        (12,6,21): (("book",3), ("lapis_lazuli",9), ("experience_bottle",3)),
    }
    for position, items in supplies.items():
        for slot, (item, count) in enumerate(items, start=12):
            lines.append(f"replaceitem block {point(*position)} slot.container {slot} minecraft:{item} {count}")
    return lines
