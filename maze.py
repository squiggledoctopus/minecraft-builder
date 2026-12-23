"""The Living Labyrinth. Origin at the player, sanctuary centred 43 ahead."""
from structure_plan import Plan

LIGHT = "sea_lantern"
DARK = "polished_blackstone_bricks"
TRIM = "waxed_cut_copper"
STONE = "stone_bricks"
MOSS = "moss_block"
LEAVES = 'oak_leaves ["persistent_bit"=true,"update_bit"=false]'
FLOWERS = 'azalea_leaves_flowered ["persistent_bit"=true,"update_bit"=false]'
WARM = "shroomlight"
# Side and depth signs mirror each garden about the sanctuary.
REALMS = [
    (-1, -1, "emerald_block", "mossy_stone_bricks", "mossy_cobblestone", MOSS, WARM),
    (1, -1, "amethyst_block", "deepslate_bricks", "polished_deepslate", "smooth_basalt", "pearlescent_froglight"),
    (-1, 1, "diamond_block", "prismarine_bricks", "prismarine", "dark_prismarine", LIGHT),
    (1, 1, "gold_block", "cut_sandstone", "smooth_sandstone", "red_sandstone", WARM),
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
            p.put(x, h-1, z, WARM)
            p.put(x, h, z, MOSS)
    p.air(-2, 0, 3, 2, 8, 3)
    arch(p, 0, 3, "chiseled_stone_bricks", "gold_block", 10)
    # Pilgrim road between two high walls.
    p.box(-2, -1, 3, 2, -1, 39, "smooth_stone")
    for x in (-6, 6):
        p.box(x-1, 0, 3, x+1, 13, 5, "mossy_stone_bricks")
        p.box(x-1, 8, 3, x+1, 8, 5, TRIM)
        p.box(x, 3, 3, x, 6, 3, LIGHT)
        p.box(x-2, 13, 3, x+2, 13, 6, DARK)
        p.box(x-1, 14, 3, x+1, 14, 5, MOSS)
        p.put(x, 15, 4, "gold_block")
        p.put(x, 16, 4, LIGHT)
    for x in (-4, 4):
        p.box(x, 0, 5, x, 0, 32, MOSS)
        for z in range(5, 33, 5):
            p.box(x, 1, z, x, 4, z, "spruce_log")
            p.box(x-1, 4, z-1, x+1, 6, z+1, FLOWERS if z%2 else LEAVES)
            p.put(x, 3, z, WARM)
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
    if gem == "emerald_block":
        # Broken canopy over the high piers, above the carved lintels.
        for u, v in ((14,14), (19,29), (29,14), (34,24), (24,34)):
            box(u-2, 7, v-1, u+2, 7, v+1, LEAVES)
            box(u-1, 8, v-1, u+1, 8, v+1, FLOWERS)
            p.put(sx*(u+1), 6, 43+sz*(v+1), 'cave_vines_head_with_berries ["growing_plant_age"=25]')
    # The centre of a cell may contain a landmark, never its exits.
    for i, j in [(11, 21), (16, 31), (21, 11), (16, 16), (31, 16), (36, 36)]:
        x, z = sx*i, 43+sz*j
        if gem == "emerald_block":
            p.box(x, 0, z, x, 3, z, "mossy_cobblestone")
            p.put(x, 2, z, WARM)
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

    # Three cache alcoves. The longest detour gets the extra reward.
    for u, v in ((30, 26), (15, 36), (30, 11)):
        p.put(u*sx, 0, 43+v*sz, 'chest ["minecraft:cardinal_direction"="south"]')
        p.put(u*sx, 3, 43+v*sz, light)
        p.put(u*sx, 4, 43+v*sz, accent)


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
                p.put(x, 4, z, WARM)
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
            p.put(x, 3, z, WARM)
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
            p.put(x, 0, z, "redstone_lamp")
            p.put(x, 1, z, "lantern")


def shrine(p, offset, sx, sz, gem, wall, floor, accent, light):
    # A lodestone with a buried signature and a gem one step ahead
    # identifies both the realm and the local forward vector after rotation.
    x, z = offset*sx, 43+31*sz
    p.put(x, -1, z, gem)
    p.put(x, 0, z, "lodestone")
    p.put(x, 1, z, 'lever ["lever_direction"="up_north_south","open_bit"=false]')
    # The marker base identifies the alternate socket even after a reload.
    p.put(x, 0, z+1, "chiseled_stone_bricks" if offset == 21 else accent)
    p.put(x, 1, z+1, gem)
    p.put(x, 2, z+1, "redstone_lamp")
    for dx in (-1, 1):
        p.put(x+dx, -1, z, gem)
        p.put(x+dx, 3, z+1, light)
    p.box(x-1, 4, z, x+1, 4, z+1, wall)
    p.put(x, 5, z, gem)
    p.put(x, 6, z, light)


def vault(p):
    for x in (-8, 8):
        p.box(x, 0, 51, x, 11, 82, DARK)
        p.box(x, 10, 52, x, 10, 82, TRIM)
    p.box(-8, 0, 51, 8, 11, 51, DARK)
    p.box(-1, 0, 51, 1, 4, 51, "iron_block")
    p.put(0, 5, 51, "lodestone")
    arch(p, 0, 50, "chiseled_stone_bricks", "gold_block", 9)
    for x in (-7, -2, 2, 7):
        p.box(x, 0, 50, x, 10, 50, TRIM)
        p.put(x, 10, 50, LIGHT)
    for x in range(-6, 7):
        p.put(x, 6, 50, "redstone_lamp")
    for x, realm in zip((-6, -3, 3, 6), REALMS):
        p.box(x, 0, 50, x, 4, 50, realm[3])
        p.put(x, 1, 50, realm[2])
        p.put(x, 2, 50, "redstone_lamp")
        p.put(x, 3, 50, realm[5])
        p.put(x, -1, 49, realm[2])
    # Treasury and processional stair. The final step meets the deck
    # at Y=12 and rails enclose both sides and the far edge.
    p.box(-7, -1, 52, 7, -1, 82, "smooth_sandstone")
    p.box(-1, -1, 52, 1, -1, 61, "red_wool")
    for x in (-5, 5):
        for z in (54, 60, 67, 73):
            p.box(x, 0, z, x, 7, z, "quartz_pillar")
            p.put(x, 2, z, LIGHT)
            p.put(x, 6, z, "gold_block")
            p.box(x-1, 8, z-1, x+1, 8, z+1, LEAVES)
            p.put(x, 9, z, WARM)
        p.box(x-1, 0, 56, x+1, 0, 58, MOSS)
        p.put(x, 1, 57, "flowering_azalea")
    p.box(-1, 0, 57, 1, 0, 57, "gold_block")
    p.put(0, 1, 57, 'chest ["minecraft:cardinal_direction"="north"]')
    for x in (-1, 1):
        p.put(x, 1, 57, "lantern")
    for y in range(13):
        z = 62+y
        p.box(-2, 0, z, 2, y, z, STONE)
        p.box(-1, y, z, 1, y, z, 'stone_brick_stairs ["weirdo_direction"=2,"upside_down_bit"=false]')
        for x in (-2, 2):
            p.put(x, y, z, LIGHT if y % 3 == 0 else TRIM)
            p.put(x, y+1, z, "oak_fence")
    p.box(-7, 12, 75, 7, 12, 82, "spruce_planks")
    for x in (-7, 7):
        p.box(x, 13, 75, x, 13, 82, "oak_fence")
        p.box(min(x, 2 if x > 0 else -2), 13, 75, max(x, 2 if x > 0 else -2), 13, 75, "oak_fence")
        for z in (75, 82):
            p.box(x, 0, z, x, 13, z, "spruce_log")
            p.put(x, 14, z, "lantern")
    p.box(-6, 13, 82, 6, 13, 82, "oak_fence")
    # All six landing plates share one persistent victory marker.
    p.box(-1, 12, 75, 1, 12, 76, "chiseled_stone_bricks")
    p.put(0, 12, 77, "lodestone")
    p.box(-1, 13, 75, 1, 13, 76, "stone_pressure_plate")
    for i, realm in enumerate(REALMS):
        p.put(-3+2*i, 12, 78, realm[2])


def solar_gates(p, power, checks, sx, sz):
    # A raised sill lifts a player into three clear blocks. The approach
    # steps are half a block below the lowered sill, 1.5 below the raised one.
    day, night = "daylight_detector", "daylight_detector_inverted"
    for u, v, panel, close, illuminate in [(21, 19, "gold_block", night, day),
                                           (26, 29, "amethyst_block", day, night)]:
        z = 43+sz*v
        x = min(sx*u, sx*(u+1))
        p.box(x-1, -2, z, x+2, -2, z, STONE)
        p.air(x, 1, z, x+1, 4, z)
        p.box(x, 5, z, x+1, 5, z, panel)
        p.box(x, 6, z, x+1, 6, z, "redstone_lamp")
        p.box(x, 7, z, x+1, 7, z, illuminate)
        for side in (-1, 1):
            p.box(x, 0, z+side, x+1, 0, z+side, "stone_brick_slab")
        for a in (x, x+1):
            p.put(a, -1, z, 'sticky_piston ["facing_direction"=1]')
            p.put(a, 0, z, panel)
            checks.append((a, 0, z, panel))
        for a, b in ((x-1, x-2), (x+2, x+3)):
            # Enclose the skylight from both approaches. Keep the centre
            # clear above the detector so it still receives full daylight.
            for side in (-1, 1):
                p.box(a, 0, z+side, a, 4, z+side, STONE)
                p.put(a, 2, z+side, panel)
            p.box(a, 0, z, a, 6, z, "glass")
            p.air(a, 7, z, a, 8, z)
            p.box(b, 1, z, b, 7, z, panel)
            p.put(b, 3, z, LIGHT)
            # Power only after the first phase has checked the moving blocks.
            power.put(a, -1, z, close)


def canal(p):
    # Flooded Ruins. Keep a dry bank along each side of the water.
    # The cross walls and intermittent bridge stones interrupt the channel.
    p.box(-37, -2, 53, -36, -2, 81, "dark_prismarine")
    for start in range(53, 82, 5):
        p.box(-37, -1, start, -36, -1, start+3, "water")
        if start % 2:
            p.box(-37, -1, start+1, -36, -1, start+1, "spruce_planks")
        else:
            p.put(-36, -1, start+1, LIGHT)
            p.put(-37, -1, start+2, LIGHT)


def plans():
    walls, finish = Plan(), Plan()
    checks = [(x, 0, z, DARK) for x in (-40, 40) for z in (3, 83)]
    checks += [(18, 0, 41, "bed"), (0, 2, 43, LIGHT)]
    checks += [(0, 0, 51, "iron_block"), (0, 12, 77, "lodestone")]
    checks += [(x, 13, z, "stone_pressure_plate") for x in (-1, 0, 1) for z in (75, 76)]
    ramparts(walls)
    for realm in REALMS:
        garden(walls, *realm)
        solar_gates(walls, finish, checks, *realm[:2])
    canal(walls)
    sanctuary(walls)
    vault(walls)
    plans = {"walls": (walls.lines, checks)}
    finish.box(-22, 0, 40, -21, 0, 45, "wheat")
    finish.box(-19, 0, 40, -18, 0, 45, "carrots")
    # Rotate two nearer and two farther shrines between the four gardens.
    for pattern in range(4):
        shrines = Plan()
        checks = [(-22, 0, 40, "wheat"), (-18, 0, 45, "carrots")]
        for i, realm in enumerate(REALMS):
            offset = 21 if (pattern+i)%4 < 2 else 31
            shrine(shrines, offset, *realm)
            checks.append((offset*realm[0], 1, 43+31*realm[1], "lever"))
        plans[f"finish{pattern}"] = (finish.lines + shrines.lines, checks)
    return plans
