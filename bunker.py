"""The Last Bunker. Local X points left, Z ahead, Y=0 is the finished floor."""

WALL = "stone_bricks"
DARK = "deepslate_bricks"
TRIM = "waxed_cut_copper"
LIGHT = "sea_lantern"
LAMP = "redstone_lamp"
WOOD = "spruce_planks"
LEVER = 'lever ["lever_direction"="up_north_south","open_bit"=false]'
STAIR = 'stone_brick_stairs ["weirdo_direction"={},"upside_down_bit"=false]'
LEAVES = 'oak_leaves ["persistent_bit"=true,"update_bit"=false]'


def facing(block, direction):
    if block == "barrel":
        code = {"north": 2, "south": 3, "west": 4, "east": 5}[direction]
        return f'barrel ["facing_direction"={code}]'
    return f'{block} ["minecraft:cardinal_direction"="{direction}"]'


class Plan:
    def __init__(self):
        self.lines = []

    @staticmethod
    def point(x, y, z):
        return f"~{x} ~{y} ~{z}"

    def box(self, x, y, z, a, b, c, block):
        assert x <= a and y <= b and z <= c
        assert (a-x+1)*(b-y+1)*(c-z+1) <= 32768
        self.lines.append(f"fill {self.point(x,y,z)} {self.point(a,b,c)} minecraft:{block}")

    def put(self, x, y, z, block):
        self.lines.append(f"setblock {self.point(x,y,z)} minecraft:{block}")

    def air(self, *bounds):
        self.box(*bounds, "air")


def surface(p, layout):
    if layout == "hill":
        # Terraced turf wraps the walls. Bridge dips under the skirt.
        p.box(-18, 0, 3, 18, 0, 41, "grass_block")
        p.air(-18, 1, 3, 18, 8, 41)
        for y in range(1, 8):
            r = 19-y
            p.box(-r, y, 4+y, r, y, 40-y, "grass_block")
            # Cut back the four corners without exposing the rectangular shell.
            if y <= 4:
                for edge in (-1, 1):
                    count = min(3, 5-y)
                    for i in range(count):
                        x = edge*(r-i)
                        p.air(x, y, 4+y, x, y, 4+y+count-1-i)
                        p.air(x, y, 41-y-count+i, x, y, 40-y)
        for side in (-1, 1):
            for i, z in enumerate((12, 17, 24, 30, 34)):
                y = 2+i%3
                x = side*(19-y)
                p.box(x, y+1, z, x, y+1, z+1, LEAVES)
                p.put(x, y+1, z-1, "poppy" if i%2 else "dandelion")
            for z in (14, 28):
                p.box(side*9, 8, z, side*9, 8, z+2, LEAVES)
                p.put(side*8, 8, z, "cornflower")
            for z in (16, 24, 30):
                p.box(side*6, 8, z, side*6, 8, z+1, "dandelion")
            for z in (19, 26):
                p.put(side*2, 7, z, TRIM)
                p.put(side*2, 8, z, "iron_bars")
        for z in (15, 23, 29):
            p.box(-3, 7, z, 3, 7, z, "moss_block")
        # Reinforce and hollow two tunnels. Keep both approaches level.
        p.box(-2, 0, 5, 2, 4, 10, DARK)
        p.air(-1, 1, 5, 1, 3, 10)
        p.box(-1, 0, 3, 1, 0, 10, "smooth_stone")
        p.box(7, 0, 34, 9, 3, 39, WALL)
        p.air(8, 1, 34, 8, 2, 39)
        p.box(8, 0, 34, 8, 0, 41, "moss_block")
        p.put(8, 3, 36, LIGHT)
        for x in (-2, 2):
            p.box(x, 1, 5, x, 3, 5, TRIM)
            p.put(x, 2, 5, LIGHT)
        p.put(0, 4, 8, LIGHT)
        p.box(-2, 5, 5, 2, 5, 9, "grass_block")
        p.box(7, 4, 37, 9, 4, 39, "grass_block")
        for x in (7, 9):
            p.box(x, 1, 40, x, 2, 40, LEAVES)
        for x in (-2, 2):
            p.put(x, 1, 4, "moss_block")
            p.put(x, 2, 4, "lantern")
        return

    p.box(-12, 7, 11, 12, 7, 33, "grass_block")
    # Seven steps down from the surface at Y=7. Enclose both shafts,
    # including overhead clearance on each change of level.
    for x, start, step, width, facing in [(0, 3, 1, 1, 3), (8, 41, -1, 0, 2)]:
        a, b = x-width-1, x+width+1
        front, back = sorted((start, start+7*step))
        p.box(a, 0, front, b, 7, back, WALL)
        p.air(a, 8, front, b, 11, back)
        p.box(a, 8, front+1, b, 10, back-1, DARK)
        p.box(a, 11, front+1, b, 11, back-1, "grass_block")
        for i in range(8):
            z, h = start+i*step, 8-i
            p.air(a+1, h if not i else h+1, z, b-1, min(10, h+4), z)
            if i:
                p.box(a+1, h, z, b-1, h, z, STAIR.format(facing))
            if i in (1, 4, 6):
                p.put(a, h+2, z, LIGHT)
                p.put(b, h+2, z, LIGHT)
        # Seal the high end of the roof over the low end of the stair.
        p.box(a, 8, start+7*step, b, 10, start+7*step, WALL)
        for edge in (a, b):
            p.box(edge, 8, start+step, edge, 10, start+step, TRIM if not x else LEAVES)
        p.put(x, 7, start, "smooth_stone" if not x else "moss_block")
        if not x:
            for post in (a, b):
                p.put(post, 8, start, WALL)
                p.put(post, 9, start, "lantern")
            p.put(0, 11, 4, TRIM)


def shell(p):
    p.box(-12, 0, 11, 12, 6, 33, WALL)
    p.air(-11, 1, 12, 11, 5, 32)
    p.box(-11, 0, 12, 11, 0, 32, "smooth_stone")
    p.air(-1, 1, 11, 1, 4, 11)
    p.air(8, 1, 33, 8, 3, 33)
    for side in (-1, 1):
        x = side*5
        p.box(x, 1, 12, x, 5, 32, DARK)
        p.box(min(x, side*11), 1, 22, max(x, side*11), 5, 22, WALL)
        for z, colour in ((18, "blue_concrete" if side < 0 else WOOD),
                          (26, TRIM if side < 0 else "green_concrete")):
            p.box(x, 1, z-2, x, 4, z+2, colour)
            p.air(x, 1, z-1, x, 3, z+1)
            p.put(x, 4, z, LIGHT)
        for z in (15, 21, 27):
            p.put(x, 5, z, TRIM)
            p.box(side*3, 5, z, side*3, 5, z+1, LIGHT)
        for z in (14, 20, 24, 30):
            p.box(side*8, 5, z, side*8, 5, z+1, LIGHT)
        p.box(side*2, 0, 14, side*2, 0, 27, TRIM)
    # A maintenance corridor behind the shelves leads to the second stair.
    p.box(3, 1, 31, 11, 5, 31, DARK)
    p.air(3, 1, 31, 3, 3, 31)
    p.air(5, 1, 32, 5, 3, 32)
    p.put(6, 4, 32, LIGHT)
    p.put(3, 0, 30, "moss_block")
    p.box(4, 1, 29, 4, 3, 30, "bookshelf")
    p.box(3, 1, 27, 3, 3, 27, "bookshelf")
    p.put(2, 1, 32, "lantern")


def security(p):
    # Shared control through the wall, as in the pyramid's concealed door.
    # The inverter normally pushes the iron lintel down into the passage.
    p.box(-4, 1, 13, 4, 5, 13, DARK)
    p.air(0, 1, 13, 0, 2, 13)
    for x in (-1, 1):
        p.box(x, 1, 13, x, 4, 13, TRIM)
        p.put(x, 5, 13, LIGHT)
    p.put(0, 4, 13, 'sticky_piston ["facing_direction"=0]')
    p.put(0, 3, 13, "iron_block")
    p.put(-3, 2, 13, "gold_block")
    p.put(-3, 3, 13, LEVER)
    p.put(-4, 2, 13, LAMP)
    p.put(-2, 2, 13, 'unpowered_repeater ["minecraft:cardinal_direction"="west","repeater_delay"=0]')
    p.put(-2, 3, 13, "glass")
    p.put(-1, 3, 13, 'redstone_torch ["torch_facing_direction"="top"]')
    p.put(0, 5, 12, LIGHT)
    p.put(0, 5, 14, LIGHT)
    for z in (12, 14):
        p.box(-3, 0, z, 0, 0, z, "yellow_concrete")
        p.put(-1, 0, z, DARK)


def command(p):
    # Tactical display with a relief map and a separately switched desk light.
    p.box(-2, 1, 23, 2, 4, 23, DARK)
    p.box(-1, 2, 23, 1, 3, 23, "blue_concrete")
    for x, y in ((-1, 3), (0, 3), (0, 2)):
        p.put(x, y, 23, "lime_concrete")
    p.put(1, 2, 23, LIGHT)
    p.box(-2, 1, 21, 2, 1, 21, WOOD)
    p.put(-2, 1, 21, "cartography_table")
    p.put(0, 1, 21, LAMP)
    p.put(1, 1, 21, TRIM)
    p.put(1, 2, 21, LEVER)
    p.put(2, 2, 21, "lantern")
    for x in (-1, 1):
        p.put(x, 1, 19, 'spruce_stairs ["weirdo_direction"=3,"upside_down_bit"=false]')
    p.box(-2, 5, 18, 2, 5, 18, "iron_block")


def quarters(p):
    p.box(6, 0, 12, 11, 0, 21, WOOD)
    p.box(6, 1, 12, 11, 3, 12, "bookshelf")
    for x in (6, 9):
        p.lines.append(f"structure load squiggle:beds_north {p.point(x, 1, 13)}")
        p.put(x+2, 1, 13, WOOD)
        p.put(x+2, 2, 13, "lantern")
    for x, block in enumerate(("barrel", "furnace", "smoker", "crafting_table", "chest"), 7):
        p.put(x, 1, 21, block if block == "crafting_table" else facing(block, "north"))
    p.box(9, 0, 16, 10, 0, 18, "red_wool")
    p.put(11, 1, 17, facing("chest", "west"))
    p.box(11, 3, 15, 11, 3, 19, WOOD)

    for z, block in enumerate(("chest", "barrel", "anvil", "smithing_table",
                               "crafting_table", "fletching_table", "barrel", "chest"), 13):
        if block in ("chest", "barrel", "anvil"):
            block = facing(block, "east")
        p.put(-11, 1, z, block)
    for x in (-10, -8, -6):
        p.box(x, 1, 21, x, 3, 21, facing("barrel", "north"))
        p.put(x, 4, 21, TRIM)
    p.box(-10, 1, 12, -6, 1, 12, "iron_block")
    p.put(-8, 2, 12, "lantern")
    p.put(-7, 1, 15, facing("blast_furnace", "south"))


def farm(p):
    p.box(6, 1, 23, 11, 1, 30, WOOD)
    p.air(6, 1, 24, 6, 1, 29)
    p.box(7, 1, 24, 10, 1, 29, 'farmland ["moisturized_amount"=7]')
    p.box(9, 4, 24, 9, 4, 29, LIGHT)
    p.box(7, 4, 24, 7, 4, 29, LIGHT)
    p.box(9, 2, 24, 9, 2, 29, "glass")
    p.box(9, 1, 24, 9, 1, 29, "water")
    p.put(11, 2, 30, facing("barrel", "north"))


def power(p):
    for x in (-10, -7):
        for z in (24, 27):
            p.box(x, 1, z, x, 4, z, TRIM)
            p.put(x, 2, z, LIGHT)
            p.put(x, 4, z, "iron_block")
        p.box(x, 5, 24, x, 5, 27, TRIM)
    # Generator output passes through the wall into the command display.
    p.box(-9, 1, 29, 2, 3, 29, DARK)
    p.box(-9, 1, 30, 2, 3, 30, "glass")
    p.box(-7, 2, 28, 2, 2, 28, "glass")
    p.box(-7, 1, 28, 2, 1, 28, TRIM)
    p.put(-8, 2, 29, "gold_block")
    p.put(-9, 2, 29, LAMP)
    for x in (-7, -5, -3, -1, 1, 2):
        p.put(x, 1, 29, LAMP)
        p.put(x, 1, 28, "glass")
    p.box(-7, 2, 29, 2, 2, 29, "redstone_wire")
    p.put(-8, 3, 29, LEVER)
    for x in (-4, 0):
        p.put(x, 3, 29, "iron_block")
    # Keep permanent path lights distinct from the switched amber bank.
    p.put(3, 4, 28, LIGHT)
    p.put(-8, 5, 28, LIGHT)


def approach(front, rise):
    """Continue the buried flight up to an open landing. World-relative Z
    starts seven blocks before the translated room template."""
    p = Plan()
    x, start, step, length, direction = (0, 9, -1, 7, 3) if front else (8, 49, 1, 9, 2)
    for i in range(length):
        z = start + i*step
        h = 7 + min(i+1, rise)
        p.box(x-1, 7, z, x+1, h, z, "grass_block")
        p.air(x-1, h+1, z, x+1, 19, z)
        if i < rise:
            p.put(x, h, z, STAIR.format(direction))
        else:
            p.put(x, h, z, "smooth_stone" if front else "moss_block")
    return p.lines


def planting():
    p = Plan()
    p.box(7, 2, 24, 8, 2, 29, "wheat")
    p.box(10, 2, 24, 10, 2, 29, "carrots")
    return p.lines


def generate(layout):
    p = Plan()
    surface(p, layout)
    shell(p)
    security(p)
    command(p)
    quarters(p)
    farm(p)
    power(p)
    return p.lines

def checks(layout):
    y = 7 if layout == "deep" else 0
    return [(0, y, 3, "smooth_stone"), (8, y, 41, "moss_block"),
            (0, 4, 13, "sticky_piston"), (9, 1, 26, "water"),
            (-8, 3, 29, "lever"), (6, 1, 13, "bed")]
