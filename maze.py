"""The Living Labyrinth. Origin at the player, sanctuary centred 43 ahead."""
from structure_plan import Plan

LIGHT = "sea_lantern"
DARK = "polished_blackstone_bricks"
TRIM = "waxed_cut_copper"
STONE = "stone_bricks"
MOSS = "moss_block"
LEAVES = 'oak_leaves ["persistent_bit"=true,"update_bit"=false]'
FLOWERS = 'azalea_leaves_flowered ["persistent_bit"=true,"update_bit"=false]'
SOUL = "shroomlight"
# Side and depth signs mirror each garden about the sanctuary.
REALMS = [
    (-1, -1, "emerald_block", "mossy_stone_bricks", "mossy_cobblestone", MOSS, SOUL),
    (1, -1, "amethyst_block", "deepslate_bricks", "polished_deepslate", "smooth_basalt", "ochre_froglight"),
    (-1, 1, "diamond_block", "prismarine_bricks", "prismarine", "dark_prismarine", LIGHT),
    (1, 1, "gold_block", "cut_sandstone", "smooth_sandstone", "red_sandstone", SOUL),
]


def arch(p, x, z, trim, gem, height):
    for edge in (x-3, x+3):
        p.box(edge, 0, z, edge, height, z, trim)
        p.put(edge, 1, z, LIGHT)
        p.put(edge, height-1, z, gem)
        p.put(edge, height+1, z, TRIM)
    p.box(x-3, height, z, x+3, height, z, trim)
    p.box(x-2, height-1, z, x+2, height-1, z, TRIM)
    p.put(x, height-1, z, gem)
    p.box(x-1, height+1, z, x+1, height+1, z, trim)
    p.put(x, height+2, z, LIGHT)


def ramparts(p):
    for y in range(0, 17, 4):
        p.air(-40, y, 3, 40, min(y+3, 16), 83)
    p.box(-40, -1, 3, 40, -1, 83, "polished_andesite")
    for y, top, material in [(0, 8, STONE), (9, 9, DARK), (10, 10, "mossy_stone_bricks")]:
        for x in (-40, 40):
            p.box(x, y, 3, x, top, 83, material)
        for z in (3, 83):
            p.box(-40, y, z, 40, top, z, material)
    for i in range(-40, 41, 5):
        for x, z in ((i, 3), (i, 83), (-40, i+43), (40, i+43)):
            h = 13 if i % 10 == 0 else 11
            p.box(x, 0, z, x, h, z, DARK)
            p.put(x, 7, z, TRIM)
            p.put(x, h-1, z, SOUL)
            p.put(x, h, z, MOSS)
    p.air(-2, 0, 3, 2, 8, 3)
    arch(p, 0, 3, "chiseled_stone_bricks", "gold_block", 10)
    # Pilgrim road between two high walls.
    p.box(-2, -1, 3, 2, -1, 39, "smooth_stone")
    for x in (-4, 4):
        p.box(x, 0, 5, x, 0, 32, MOSS)
        for z in range(5, 33, 5):
            p.box(x, 1, z, x, 4, z, "spruce_log")
            p.box(x-1, 4, z-1, x+1, 6, z+1, FLOWERS if z%2 else LEAVES)
            p.put(x, 3, z, SOUL)
            p.put(x//2, -1, z, LIGHT)
    arch(p, 0, 34, STONE, "gold_block", 7)


def garden(p, sx, sz, gem, wall, floor, accent, light):
    def box(a, y, b, c, top, d, material):
        x, u = sorted((sx*a, sx*c))
        z, v = sorted((43+sz*b, 43+sz*d))
        p.box(x, y, z, u, top, v, material)

    box(9, -1, 9, 39, -1, 39, floor)
    for i in range(9, 40, 5):
        for y, top, material in [(0, 5, wall), (6, 6, accent)]:
            box(i, y, 9, i, top, 39, material)
            box(9, y, i, 39, top, i, material)
        for j in range(9, 40, 5):
            x, z = sx*i, 43+sz*j
            if (i+j) % 2:
                p.box(x, 0, z, x, 7, z, accent)
                p.put(x, 3, z, light)
                p.put(x, 8, z, FLOWERS if gem == "emerald_block" else wall)
            elif i < 39 and j < 39:
                p.put(x+2*sx, -1, z+2*sz, light)
    # One four-wide opening to cell zero.
    box(10, 0, 9, 13, 5, 9, "air")
    arch(p, sx*12, 43+sz*9, wall, gem, 7)
    box(10, -1, 7, 13, -1, 8, accent)
    p.put(12*sx, -1, 43+sz*8, gem)
    # The centre of a cell may contain a landmark, never its exits.
    for i, j in [(11, 21), (16, 31), (21, 11), (26, 26), (31, 16), (36, 36)]:
        x, z = sx*i, 43+sz*j
        if gem == "emerald_block":
            p.box(x, 0, z, x, 3, z, "mossy_cobblestone")
            p.put(x, 2, z, SOUL)
            box(i, 4, j, i+1, 5, j+1, LEAVES)
            p.put(x+sx, 3, z, 'cave_vines_head_with_berries ["growing_plant_age"=25]')
        elif gem == "amethyst_block":
            p.box(x, 0, z, x, 3, z, "obsidian")
            p.put(x, 2, z, "crying_obsidian")
            p.put(x, 4, z, gem)
            p.put(x+sx, -1, z, LIGHT)
        elif gem == "diamond_block":
            box(i, -2, j, i+1, -2, j+1, LIGHT)
            box(i, -1, j, i+1, -1, j+1, "water")
        else:
            p.box(x, 0, z, x, 5, z, "chiseled_sandstone")
            p.put(x, 1, z, light)
            p.put(x, 4, z, gem)
            box(i, 6, j, i+1, 6, j+1, accent)


def sanctuary(p):
    # Rest gardens in the arms of the cross.
    for side in (-1, 1):
        for x in (19, 30, 37):
            x *= side
            for z in (37, 49):
                p.box(x-1, 0, z-1, x+1, 0, z+1, MOSS)
                p.box(x-1, 1, z-1, x+1, 1, z+1, LEAVES)
                p.box(x, 1, z, x, 5, z, "oak_log")
                p.box(x-2, 5, z-2, x+2, 6, z+2, FLOWERS)
                p.put(x, 4, z, SOUL)
        x = side*17
        p.box(x-1, -1, 38, x+1, -1, 48, "smooth_stone")
        p.put(x, -1, 43, LIGHT)
    p.lines.append("structure load squiggle:beds_north ~18 ~0 ~41")
    p.put(20, 0, 41, "crafting_table")
    p.put(21, 0, 41, 'chest ["minecraft:cardinal_direction"="south"]')
    p.box(17, 4, 40, 23, 4, 45, "spruce_planks")
    for x in (17, 23):
        for z in (40, 45):
            p.box(x, 0, z, x, 3, z, "spruce_log")
            p.put(x, 3, z, SOUL)
    p.box(-22, -2, 40, -18, -2, 45, STONE)
    p.box(-22, -1, 40, -18, -1, 45, 'farmland ["moisturized_amount"=7]')
    p.box(-20, -1, 40, -20, -1, 45, "water")
    for x in (-22, -18):
        p.box(x, 3, 40, x, 3, 45, LIGHT)
    # Enclosed fountain with a luminous central spire.
    p.box(-2, 0, 41, 2, 0, 45, STONE)
    p.box(-1, 0, 42, 1, 0, 44, "water")
    p.box(0, 0, 43, 0, 4, 43, "prismarine_bricks")
    p.put(0, 2, 43, LIGHT)
    p.put(0, 5, 43, "gold_block")
    for x in (-2, 2):
        for z in (41, 45):
            p.put(x, 1, z, "lantern")


def generate():
    p = Plan()
    ramparts(p)
    for realm in REALMS:
        garden(p, *realm)
    sanctuary(p)
    return p.lines


def plans():
    plant = Plan()
    plant.box(-22, 0, 40, -21, 0, 45, "wheat")
    plant.box(-19, 0, 40, -18, 0, 45, "carrots")
    checks = [(x, 0, z, DARK) for x in (-40, 40) for z in (3, 83)]
    checks += [(18, 0, 41, "bed"), (0, 2, 43, LIGHT)]
    return {"walls": (generate(), checks),
            "plant": (plant.lines, [(-22, 0, 40, "wheat"), (-18, 0, 45, "carrots")])}
