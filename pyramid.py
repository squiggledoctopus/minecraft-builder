"""The Lost Pyramid. Coordinates relative to the shaft, Y measured from player feet."""

CASING = "smooth_sandstone"
STONE = "cut_sandstone"
GLYPH = "chiseled_sandstone"
BLUE = "lapis_block"
GOLD = "gold_block"
DARK = "polished_blackstone"
LIGHT = "shroomlight"
COPPER = "waxed_cut_copper"
GEM = "amethyst_block"


class Plan:
    def __init__(self):
        self.lines = []

    def box(self, x, y, z, end_x, end_y, end_z, material):
        start, end = (x, y, z), (end_x, end_y, end_z)
        assert all(a <= b for a, b in zip(start, end))
        kind = "setblock" if start == end else "fill"
        coords = " ".join(f"~{a+34} ~{b} ~{c+36}" for a, b, c in
                          ([start] if start == end else [start, end]))
        self.lines.append(f"{kind} {coords} minecraft:{material}")

    def put(self, x, y, z, material):
        self.box(x, y, z, x, y, z, material)

    def air(self, *bounds):
        self.box(*bounds, "air")

    def steps(self, x, y, z, direction, width=1):
        block = f'sandstone_stairs ["weirdo_direction"={direction},"upside_down_bit"=false]'
        self.box(x, y, z, x+(width-1 if direction >= 2 else 0), y,
                 z+(width-1 if direction < 2 else 0), block)


def monument(p):
    # Keep the far edge within 63 blocks. Tile the large fills so a missing
    # chunk at one edge cannot cancel a whole course or expose the gallery.
    def course(radius, front, back, bottom, top, material):
        for x in range(-radius, radius+1, 16):
            for z in range(front, back+1, 16):
                p.box(x, bottom, z, min(x+15, radius), top, min(z+15, back), material)

    course(30, -33, 27, 0, 37, "air")
    course(30, -33, 27, -1, -1, "sandstone")
    for y in range(29):
        # Steepen the lower courses, retaining the original upper casing.
        r = min(27 - y//2, 30 - 4*y//5)
        course(r, -r, r, y, y, STONE if y in (0, 1, 9, 18, 27) else CASING)
    p.box(-7, 29, -7, 7, 29, 7, STONE)
    for y in range(31, 38):
        r = max(1, (37-y)//2)
        p.box(-r, y, -r, r, y, r, GOLD)
    p.box(-3, 30, -3, 3, 30, 3, GLYPH)
    for side in (-1, 1):
        p.box(7*side, 30, -7, 7*side, 30, 7, "oak_fence")
        p.box(-7, 30, 7*side, 7, 30, 7*side, "oak_fence")
        for x in (-7, 7):
            p.put(x, 30, 7*side, GOLD)
            p.put(x, 31, 7*side, "lantern")

    # Raised processional stair and winged sun lintel.
    for i in range(7):
        p.box(-5, 0, -33+i, 5, i, -33+i, STONE)
        p.steps(-3, i, -33+i, 2, 7)
        for x in (-4, 4):
            p.put(x, i+1, -33+i, GLYPH)
    p.box(-6, 0, -26, 6, 10, -16, STONE)
    p.box(-5, 7, -26, 5, 10, -26, DARK)
    p.box(-6, 11, -26, 6, 11, -17, CASING)
    p.box(-5, 11, -26, 5, 11, -26, BLUE)
    p.box(-3, 10, -26, 3, 10, -26, BLUE)
    p.box(-1, 10, -26, 1, 11, -26, GOLD)
    for side in (-1, 1):
        # Jackal sentinels with upright ears, gold eyes, collars and long paws.
        x = side*9
        p.box(x-2, 0, -33, x+2, 1, -25, GLYPH)
        p.box(x-2, 2, -29, x+2, 5, -25, DARK)
        p.box(x-1, 4, -30, x+1, 10, -28, DARK)
        p.box(x-1, 7, -30, x+1, 7, -28, GOLD)
        p.box(x, 8, -32, x, 8, -30, DARK)
        p.put(x, 6, -30, BLUE)
        for a in (x-1, x+1):
            p.box(a, 2, -32, a, 3, -29, DARK)
            p.box(a, 11, -29, a, 12, -28, DARK)
            p.put(a, 9, -30, GOLD)
            p.put(a, 2, -32, LIGHT)
        for a in (side*15, side*21, side*27):
            for y, h, r, block in [(0, 1, 2, STONE), (2, 8, 1, CASING), (3, 3, 1, GLYPH),
                                    (8, 8, 1, BLUE), (9, 9, 1, GOLD), (10, 10, 2, STONE)]:
                p.box(a-r, y, -29-r, a+r, h, -29+r, block)
            p.put(a, 11, -29, "lantern")


def descent(p):
    p.air(-2, 7, -26, 2, 9, -25)
    for i in range(6):
        z = -24+i
        p.air(-2, 7-i, z, 2, 10-i, z)
        p.steps(-2, 6-i, z, 3, 5)
        if i % 2 == 0:
            p.put(-3, 8-i, z, LIGHT)
    p.box(-6, 0, -18, 16, 5, -11, "cobblestone")
    p.air(-5, 1, -17, 15, 4, -12)
    p.air(-2, 1, -18, 2, 4, -18)
    for x, z, h in [(-4,-16,2), (-4,-13,4), (4,-13,1), (6,-16,3), (9,-13,2), (14,-16,4)]:
        p.box(x, 1, z, x, h, z, "mossy_cobblestone")
        p.put(x, 0, z+1, "gravel")
        if h < 4:
            p.put(x, h+1, z, "lantern")
    for x in (-5, 5, 10):
        p.put(x, 4, -12, "web")
        p.put(x, 1, -12, "hardened_clay")
        p.put(x, 2, -12, "flower_pot")
    p.box(1, 1, -11, 10, 1, -11, COPPER)
    p.box(6, 1, -11, 8, 1, -11, "mossy_cobblestone")
    p.put(-5, 1, -15, "barrel")
    p.put(-5, 2, -15, "lantern")


def gallery(p):
    # Stagger the corbels with the rise so the ceiling follows the stairs.
    for z in range(-11, 9):
        y = min(10, max(0, z+10))
        p.air(9, y+1, z, 15, y+5, z)
        p.air(10, y+6, z, 14, y+6, z)
        p.air(11, y+7, z, 13, y+7, z)
        p.box(9, y, z, 15, y, z, STONE)
        if -10 < z <= 0:
            p.steps(10, y, z, 2, 5)
        else:
            p.put(12, y, z, BLUE)
        if z % 3 == 0:
            for x in (9, 15):
                p.box(x, y+1, z, x, y+5, z, GLYPH)
                p.put(x, y+3, z, LIGHT)
            p.box(11, y+7, z, 13, y+7, z, GOLD)
            p.put(12, y+7, z, LIGHT)


def chambers(p):
    # The small sanctuary and its mirrored geode.
    p.air(9, 11, 9, 16, 15, 16)
    p.air(11, 16, 10, 14, 17, 14)
    p.box(11, 11, 15, 13, 14, 15, GEM)
    p.put(12, 14, 15, "sea_lantern")
    for x in (10, 14):
        p.box(x, 11, 15, x, 13, 15, "smooth_quartz")
        p.put(x, 14, 15, LIGHT)
        p.put(x, 10, 12, GOLD)
    p.air(6, 11, 11, 9, 14, 13)

    # Royal hall, sun disk, inlaid processional carpet and stone coffin.
    p.box(-7, 10, 9, 6, 16, 17, "red_sandstone")
    p.air(-6, 11, 10, 5, 15, 16)
    p.air(6, 11, 11, 6, 14, 13)
    p.box(-4, 10, 12, 5, 10, 14, "red_wool")
    p.box(-2, 11, 13, 1, 11, 14, DARK)
    p.box(-2, 12, 13, 1, 12, 14, GOLD)
    p.box(-1, 12, 13, 0, 12, 14, BLUE)
    for x in (-5, 4):
        for z in (11, 15):
            p.box(x, 11, z, x, 15, z, "polished_granite")
            p.put(x, 14, z, GOLD)
            p.put(x, 15, z, LIGHT)
    for z in (11, 13, 15):
        p.put(-6, 11, z, "chest")
        p.put(-7, 13, z, GOLD)
    p.box(-4, 14, 17, 3, 14, 17, BLUE)
    p.box(-1, 13, 17, 0, 15, 17, GOLD)


def shrine_commands():
    """Run at the shrine lever. Check the actual beam and summit shutters."""
    for dx, dz in ((0, 1), (-1, 0), (0, -1), (1, 0)):
        def pos(x, y, z):
            x, z = x-12, z-14
            return f"~{dz*x+dx*z} ~{y-12} ~{dz*z-dx*x}"

        checks = [(12, 11, 14, GEM), (12, 14, 15, "sea_lantern"),
                  (15, 13, 17, GEM), (15, 11, 17, GLYPH), (15, 12, 17, GLYPH),
                  (0, 10, 0, "beacon"), (0, 12, 0, "air"), (-1, 12, 0, GOLD),
                  (4, 14, 5, "air")]
        conditions = " ".join(f"if block {pos(x,y,z)} minecraft:{block}"
                              for x, y, z, block in checks)
        guard = f"execute if entity @s[type=player,tag=sq_shrine] {conditions} run "
        yield guard + f"playsound tile.piston.in @s {pos(15, 12, 17)} 1 0.6"
        yield guard + f"fill {pos(15, 11, 17)} {pos(15, 12, 17)} minecraft:air"


def tomb(p):
    # A violet stone under the sun, then three descending gold steps.
    # Repeat the motif over the sealed entrance behind the Queen's shrine.
    for x, y, z in [(-6, 3, -15), (15, 13, 17)]:
        p.put(x, y, z, GEM)
        p.put(x, y+1, z, LIGHT)
    for i in range(3):
        p.put(-6, 3-i, -14+i, GOLD)
        p.put(14-i, 15-i, 17, GOLD)

    # The dogleg hides the descent from the gallery even after discovery.
    p.box(15, 11, 17, 15, 12, 17, GLYPH)
    p.air(15, 11, 18, 15, 13, 18)
    for i in range(10):
        x, y = 14-i, 10-i
        p.air(x, y+1, 18, x, y+4, 18)
        p.steps(x, y, 18, 0)
        if i in (1, 4, 7):
            p.put(x, y+2, 19, LIGHT)
            p.put(x, y+1, 19, GLYPH)
    p.air(3, 1, 18, 4, 4, 18)

    # Hall of the setting sun. The vault stays below the royal floor at Y=10.
    emerald = "emerald_block"
    p.box(-17, 0, 12, 2, 5, 24, DARK)
    p.box(-17, 6, 13, 2, 7, 23, DARK)
    p.air(-16, 1, 13, 1, 5, 23)
    p.air(-15, 6, 14, 0, 6, 22)
    p.air(-14, 7, 15, -1, 7, 21)
    p.box(-14, 8, 15, -1, 8, 21, BLUE)
    p.air(2, 1, 18, 2, 3, 18)
    p.put(2, 0, 18, emerald)
    p.put(2, 1, 18, "polished_blackstone_pressure_plate")
    p.put(2, 4, 18, GEM)
    p.box(-15, 0, 17, 1, 0, 19, "red_wool")
    for z in (16, 20):
        p.box(-15, 0, z, 1, 0, z, GOLD)
    for x in (-14, -10, -6, -2):
        for z in (14, 22):
            p.box(x, 1, z, x, 6, z, GLYPH)
            for y, block in ((1, GOLD), (4, LIGHT), (5, BLUE), (6, GOLD)):
                p.put(x, y, z, block)
        p.box(x, 8, 15, x, 8, 21, GOLD)
        p.put(x, 8, 18, "sea_lantern")

    # Twin jackals look down the aisle, with gold collars and emerald eyes.
    for z in (15, 21):
        p.box(-13, 1, z-1, -9, 1, z+1, STONE)
        p.box(-13, 2, z-1, -11, 3, z+1, DARK)
        p.box(-11, 4, z-1, -11, 4, z+1, GOLD)
        p.box(-12, 5, z-1, -11, 5, z+1, DARK)
        p.put(-10, 5, z, DARK)
        for side in (-1, 1):
            p.box(-10, 2, z+side, -9, 2, z+side, DARK)
            p.put(-11, 5, z+side, emerald)
            p.put(-12, 6, z+side, DARK)

    # Sunburst, striped headdress and raised sarcophagus.
    for z in range(15, 22):
        half = min(2, 3-abs(z-18))
        p.box(-16, 4-half, z, -16, 4+half, z, GOLD)
    p.put(-16, 4, 18, LIGHT)
    p.box(-15, 1, 17, -8, 1, 19, BLUE)
    p.box(-12, 2, 17, -9, 2, 19, GOLD)
    p.box(-12, 3, 17, -12, 3, 19, BLUE)
    p.box(-11, 3, 18, -9, 3, 18, GOLD)
    p.put(-11, 3, 18, emerald)
    p.put(-14, 2, 18, "chest")
    for x in (-15, -7, -3):
        for z in (12, 24):
            p.box(x, 1, z, x, 4, z, BLUE)
            p.put(x, 2, z, emerald)
            p.put(x, 3, z, "sea_lantern")


def void(p):
    # Keep one full wall between the machine and the ascending gallery.
    p.box(-18, 10, -8, 8, 10, 8, DARK)
    p.air(-18, 11, -8, 7, 14, 8)
    p.air(-16, 15, -7, 7, 16, 7)
    p.air(-13, 17, -6, 6, 18, 6)
    p.air(-9, 19, -5, 5, 20, 5)
    for x in range(-16, 8, 4):
        for z in (-8, 8):
            if z == 8 and x in (0, 4):
                continue
            p.box(x, 11, z, x, 14, z, COPPER)
            p.put(x, 13, z, "sea_lantern")
            p.put(x, 14, z, GEM)
        p.box(x, 10, -7, x, 10, -4, COPPER)
    for x in (-12, -6, 0, 5):
        p.box(x, 18, -6, x, 18, 6, COPPER)
        p.put(x, 18, -4, "sea_lantern")
    # Flush open channels in a continuous stone bed. Fill after lining.
    for x1, x2 in ((-15, -2), (1, 5)):
        p.box(x1, 9, -6, x2, 9, -6, "prismarine")
        for a in range(x1, x2+1, 3):
            p.put(a, 9, -6, "sea_lantern")
        p.box(x1, 10, -6, x2, 10, -6, "water")
    for x, z in [(-14, 4), (-11, 3), (-8, 4), (3, -4)]:
        for i, h in enumerate((2, 4, 1)):
            p.box(x+i, 11, z, x+i, 10+h, z, GEM)
        p.put(x+1, 11, z, "sea_lantern")
    # Face both sides of the mechanism. Leave the two-block passage and
    # the neighbouring amethyst recess open, including the lever sightline.
    for z in (8, 10):
        p.box(-2, 13, z, 2, 14, z, "red_sandstone")
        for x in (-2, 2):
            p.box(x, 11, z, x, 13, z, "chiseled_red_sandstone")
            p.put(x, 14, z, GOLD)
        p.box(-1, 14, z, 1, 14, z, BLUE)
        p.put(0, 14, z, GOLD)
        p.put(3, 10, z, GEM)
        p.put(0, 10, z, COPPER)

    p.box(-1, 11, 9, 1, 13, 9, "red_sandstone")
    p.air(0, 11, 9, 0, 12, 9)
    p.put(3, 12, 9, GEM)
    p.put(3, 13, 9, "air")
    p.put(3, 14, 9, COPPER)


def summit(p):
    # Raised approach to the shutter, isolated from the lower return route.
    for i in range(3):
        p.box(6, 10, i+1, 7, 10+i, i+1, STONE)
        p.steps(6, 11+i, i+1, 2, 2)
    p.box(4, 10, 4, 7, 13, 4, STONE)
    p.box(4, 10, 5, 4, 13, 7, STONE)
    # Carry the jambs down to the floor and close the open side of the
    # approach. The splash chute is accessible only beyond the shutter.
    for x in (3, 5):
        p.box(x, 11, 5, x, 16, 5, DARK)
        p.put(x, 16, 5, GLYPH)
    p.box(6, 11, 5, 7, 16, 5, STONE)
    p.box(6, 14, 5, 7, 14, 5, GLYPH)
    p.put(6, 15, 5, LIGHT)
    p.air(4, 14, 5, 4, 15, 5)
    p.box(3, 14, 4, 3, 14, 4, "oak_fence")
    p.box(5, 14, 1, 5, 14, 3, "glass")
    p.box(5, 11, 1, 5, 13, 3, COPPER)
    p.box(5, 10, 6, 6, 10, 6, "water")
    p.put(5, 9, 6, "sea_lantern")
    # A one-way splash landing beside the first turn allows return after reset.
    p.box(4, 13, 8, 5, 13, 8, STONE)
    p.box(5, 11, 7, 5, 13, 7, "prismarine")
    p.put(5, 12, 7, "sea_lantern")
    p.put(3, 13, 4, COPPER)
    p.put(5, 14, 7, "oak_fence")
    p.box(4, 14, 8, 5, 14, 8, "oak_fence")
    for i in range(10):
        x, y = 3-i, 14+i
        p.box(x, y-1, 7, x, y+3, 7, STONE)
        p.air(x, y+1, 7, x, y+3, 7)
        p.steps(x, y, 7, 1)
        for z in (6, 8):
            p.box(x, y, z, x, y+3, z, STONE)
            if i % 3 == 1:
                p.put(x, y+2, z, LIGHT)
    # Turn at X -6. Rise six more blocks inside the cap perimeter.
    for z in range(6, 0, -1):
        y = 30-z
        p.box(-6, y-1, z, -6, y, z, STONE)
        p.air(-6, y+1, z, -6, y+3, z)
        p.steps(-6, y, z, 3)
        if z in (3, 6):
            p.put(-5, y+1, z, LIGHT)
    p.box(-5, 30, 2, -5, 30, 6, "oak_fence")
    p.put(-6, 30, 6, "oak_fence")


LEVER = 'lever ["lever_direction"="up_north_south","open_bit"=false]'
TORCH = 'redstone_torch ["torch_facing_direction"="top"]'
PISTON = 'sticky_piston ["facing_direction"={}]'
# A repeater's cardinal state names its INPUT side.
EAST = 'unpowered_repeater ["minecraft:cardinal_direction"="west","repeater_delay"=0]'
SOUTH = 'unpowered_repeater ["minecraft:cardinal_direction"="north","repeater_delay"=0]'
WEST = 'unpowered_repeater ["minecraft:cardinal_direction"="east","repeater_delay"=0]'
STATIONS = [(-16, GEM, "gold_block"), (-12, COPPER, "iron_block"),
            (-8, "prismarine", "packed_ice"), (-4, GOLD, "emerald_block")]


def secret(p):
    # A shared lever in a narrow recess is reachable from either room.
    p.put(0, 14, 9, PISTON.format(0))
    p.put(0, 13, 9, "red_sandstone")
    p.put(3, 13, 9, LEVER)
    p.put(2, 11, 9, STONE)
    p.put(2, 12, 9, WEST)
    p.put(1, 13, 9, TORCH)


def station(p, x, z, material, instrument):
    # The lever strongly powers its plinth, driving the adjacent lamp and note.
    p.put(x, 11, z, material)
    p.put(x-1, 11, z, "redstone_lamp")
    p.put(x+1, 10, z, instrument)
    p.put(x+1, 11, z, "noteblock")
    p.put(x, 12, z, LEVER)


def interlock(p):
    for x, material, instrument in STATIONS:
        station(p, x, -3, material, instrument)
        p.put(x, 10, -2, STONE)
        p.put(x, 11, -1, material)
        p.put(x, 11, -2, SOUTH)
        p.put(x, 12, -2, "glass")
    # Any OFF switch feeds the inhibit bus. A repeater isolates the gold
    # switch so it cannot affect the ready lamp between blue and gold.
    p.box(-16, 11, 0, -3, 11, 0, DARK)
    p.box(-16, 12, 0, -8, 12, 0, "redstone_wire")
    p.put(-7, 12, 0, EAST)
    p.put(-6, 12, 0, GOLD)
    p.put(-5, 12, 0, EAST)
    p.box(-4, 12, 0, -3, 12, 0, "redstone_wire")
    p.put(-6, 13, -1, "redstone_lamp")
    p.put(-6, 13, 0, "unlit_" + TORCH)
    for x, _, _ in STATIONS:
        p.put(x, 12, -1, TORCH)


def finale(p):
    # The lamp cascade taps the inverse of the same line that holds both
    # shutters closed. A repeater restores strength before the exit piston.
    p.box(-4, 11, 1, -4, 11, 4, DARK)
    p.box(-4, 11, 4, 4, 11, 4, DARK)
    p.put(-4, 12, 2, STONE)
    p.put(-4, 12, 3, SOUTH)
    p.box(-4, 12, 4, 2, 12, 4, "redstone_wire")
    p.put(3, 12, 4, EAST)
    p.put(4, 12, 4, STONE)
    p.put(4, 12, 5, PISTON.format(1))
    p.put(-4, 12, 1, SOUTH)
    for x, instrument in [(-2, "packed_ice"), (0, "gold_block"), (2, "emerald_block")]:
        p.put(x-1, 12, 2, DARK)
        p.put(x-1, 13, 2, EAST.replace("=0]", "=3]"))
        p.put(x, 13, 2, instrument)
        p.put(x, 13, 1, "redstone_lamp")
        p.put(x, 14, 2, "noteblock")
        p.put(x, 15, 2, "air")
    p.put(-4, 13, 2, "unlit_" + TORCH)
    # Opaque shutter slides into the otherwise transparent axis.
    p.box(-1, 9, -1, 1, 9, 1, "iron_block")
    p.air(0, 11, 0, 0, 37, 0)
    p.put(0, 11, 0, "glass")
    p.box(0, 13, 0, 0, 37, 0, "yellow_stained_glass")
    p.put(-1, 12, 0, GOLD)
    p.put(-2, 12, 0, PISTON.format(4))


def machine_housing(p):
    # The three sigils mirror their switches. Glass keeps the water captive
    # and separates the player from the timing controls.
    for x, material, _ in STATIONS:
        p.box(x-1, 11, -8, x+1, 14, -8, material)
        p.put(x, 13, -8, "sea_lantern")
        p.put(x, 10, -5, material)
        p.put(x, 10, -4, material)
        p.box(x, 13, -1, x, 14, -1, "glass")
    for x in (-17, -15):
        p.box(x, 11, -7, x, 12, -7, GEM)
    p.box(-16, 11, -7, -16, 14, -7, GEM)
    for x in (-13, -11):
        p.box(x, 11, -7, x, 13, -7, COPPER)
    p.box(-13, 14, -7, -11, 14, -7, COPPER)
    p.box(-9, 11, -8, -7, 14, -7, "glass")
    p.box(-8, 11, -8, -8, 13, -8, "water")
    # Keep a transparent window over the inverted signals and isolate them
    # from the player's path. No blocks over the eight sounding surfaces.
    p.box(-17, 11, 1, -5, 13, 1, "glass")
    p.box(-17, 11, 0, -17, 13, 0, COPPER)
    p.box(-16, 13, 0, -3, 13, 0, "glass")
    p.box(-16, 14, 0, -3, 14, 0, COPPER)
    for x in (-15, -13, -11, -9, -7, -5, -3):
        p.box(x, 11, -1, x, 13, -1, "glass")
    p.box(-4, 13, 4, 2, 13, 4, "glass")
    p.box(-4, 11, 5, 2, 13, 5, "glass")
    p.box(-4, 14, 5, 2, 14, 5, COPPER)
    for x in (-3, -1, 1):
        p.put(x, 14, 2, "glass")
        p.box(x, 11, 3, x, 14, 3, "glass")
    # Concentric copper collars and luminous ribs around the central tube.
    for y in (16, 19):
        p.box(-2, y, -2, 2, y, 2, COPPER)
        p.air(-1, y, -1, 1, y, 1)
        for x in (-2, 2):
            for z in (-2, 2):
                p.put(x, y, z, "sea_lantern")
    for x in (-2, 2):
        p.box(x, 13, -2, x, 18, -2, GEM)
        p.box(x, 11, -2, x, 12, -2, COPPER)
        p.put(x, 15, -2, "sea_lantern")
    p.box(-1, 11, -1, 1, 11, -1, "glass")
    p.box(-1, 12, -1, 1, 12, -1, "glass")
    p.box(1, 11, 0, 1, 13, 0, "glass")
    p.box(-1, 11, 1, 1, 12, 1, "glass")
    p.put(-1, 11, 0, COPPER)
    p.put(4, 16, 5, GOLD)


def mechanisms(p):
    station(p, 12, 14, GEM, GOLD)
    secret(p)
    machine_housing(p)
    finale(p)
    interlock(p)
    # Install the beacon only after its blocker and control line exist.
    p.put(0, 10, 0, "beacon")


def generate():
    plan = Plan()
    monument(plan)
    descent(plan)
    gallery(plan)
    chambers(plan)
    void(plan)
    summit(plan)
    tomb(plan)
    mechanisms(plan)
    return plan.lines
