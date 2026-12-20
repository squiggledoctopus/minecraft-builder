# Canopy Retreat. The two-wide trail leads into the first clockwise bend.
fill ~3 ~ ~3 ~27 ~27 ~27 minecraft:air
fill ~3 ~-1 ~3 ~27 ~-1 ~27 minecraft:grass_block
fill ~10 ~-1 ~3 ~11 ~-1 ~10 minecraft:coarse_dirt

# Shallow spring under the east bough. A flush stone rim gives a one-block exit.
fill ~19 ~-2 ~6 ~26 ~-1 ~13 minecraft:mossy_cobblestone
fill ~20 ~-1 ~8 ~25 ~-1 ~11 minecraft:water
fill ~21 ~-1 ~7 ~23 ~-1 ~7 minecraft:water
fill ~22 ~-1 ~12 ~24 ~-1 ~12 minecraft:water
setblock ~18 ~ ~6 minecraft:flowering_azalea
setblock ~26 ~ ~14 minecraft:flowering_azalea
setblock ~7 ~ ~7 minecraft:flowering_azalea
setblock ~8 ~ ~9 minecraft:flowering_azalea
setblock ~12 ~ ~5 minecraft:flowering_azalea
setblock ~21 ~ ~15 minecraft:flowering_azalea
setblock ~17 ~ ~8 minecraft:flowering_azalea
setblock ~5 ~ ~13 minecraft:flowering_azalea
setblock ~9 ~ ~20 minecraft:flowering_azalea
setblock ~11 ~ ~24 minecraft:flowering_azalea
setblock ~9 ~ ~4 minecraft:poppy
setblock ~12 ~ ~7 minecraft:poppy
setblock ~6 ~ ~9 minecraft:poppy
setblock ~16 ~ ~6 minecraft:poppy
setblock ~18 ~ ~9 minecraft:poppy
setblock ~21 ~ ~14 minecraft:poppy
setblock ~24 ~ ~15 minecraft:poppy
setblock ~13 ~ ~22 minecraft:poppy
setblock ~8 ~ ~21 minecraft:poppy
setblock ~9 ~ ~8 minecraft:mossy_cobblestone
setblock ~9 ~1 ~8 minecraft:lantern
setblock ~12 ~ ~8 minecraft:mossy_cobblestone
setblock ~12 ~1 ~8 minecraft:lantern

# Layer the crowns before running the limbs through them.
execute positioned ~6 ~12 ~10 run function internal/bough
execute positioned ~7 ~15 ~14 run function internal/bough
execute positioned ~10 ~18 ~16 run function internal/bough
execute positioned ~7 ~19 ~19 run function internal/bough
execute positioned ~10 ~21 ~19 run function internal/bough
execute positioned ~13 ~20 ~16 run function internal/bough
execute positioned ~16 ~21 ~17 run function internal/bough
execute positioned ~14 ~18 ~20 run function internal/bough
execute positioned ~19 ~18 ~19 run function internal/bough
execute positioned ~21 ~15 ~18 run function internal/bough
execute positioned ~24 ~14 ~13 run function internal/bough
execute positioned ~22 ~18 ~12 run function internal/bough
execute positioned ~21 ~20 ~15 run function internal/bough
execute positioned ~19 ~17 ~9 run function internal/bough
execute positioned ~7 ~10 ~22 run function internal/bough
execute positioned ~17 ~12 ~24 run function internal/bough
execute positioned ~21 ~9 ~21 run function internal/bough
execute positioned ~6 ~8 ~16 run function internal/bough
execute positioned ~23 ~11 ~8 run function internal/bough
execute positioned ~15 ~19 ~13 run function internal/bough

# Buttress roots radiate from a broad, tapering, crooked trunk.
fill ~13 ~ ~13 ~17 ~5 ~16 minecraft:oak_log
fill ~14 ~ ~12 ~16 ~7 ~17 minecraft:oak_log
fill ~13 ~3 ~14 ~16 ~12 ~16 minecraft:oak_log
fill ~14 ~8 ~13 ~16 ~17 ~15 minecraft:oak_log
fill ~13 ~14 ~15 ~15 ~21 ~16 minecraft:oak_log
fill ~13 ~ ~13 ~13 ~9 ~13 minecraft:spruce_log
fill ~16 ~1 ~16 ~16 ~13 ~16 minecraft:spruce_log
fill ~15 ~ ~12 ~15 ~6 ~12 minecraft:spruce_log
fill ~12 ~ ~14 ~12 ~3 ~14 minecraft:spruce_log
fill ~17 ~ ~15 ~17 ~8 ~15 minecraft:oak_log
fill ~13 ~1 ~10 ~14 ~1 ~13 minecraft:oak_log ["pillar_axis"="z"]
fill ~13 ~ ~8 ~13 ~ ~11 minecraft:oak_log ["pillar_axis"="z"]
fill ~15 ~ ~9 ~16 ~ ~12 minecraft:oak_log ["pillar_axis"="z"]
fill ~16 ~ ~10 ~17 ~ ~10 minecraft:oak_log ["pillar_axis"="x"]
fill ~17 ~1 ~14 ~20 ~1 ~15 minecraft:oak_log ["pillar_axis"="x"]
fill ~19 ~ ~14 ~20 ~ ~14 minecraft:oak_log ["pillar_axis"="x"]
fill ~20 ~ ~15 ~23 ~ ~15 minecraft:oak_log ["pillar_axis"="x"]
fill ~14 ~ ~17 ~15 ~ ~21 minecraft:oak_log ["pillar_axis"="z"]
fill ~15 ~1 ~17 ~15 ~1 ~19 minecraft:oak_log ["pillar_axis"="z"]
fill ~12 ~ ~21 ~14 ~ ~21 minecraft:oak_log ["pillar_axis"="x"]
fill ~11 ~ ~17 ~14 ~ ~17 minecraft:oak_log ["pillar_axis"="x"]
fill ~8 ~ ~16 ~11 ~ ~16 minecraft:oak_log ["pillar_axis"="x"]
fill ~7 ~ ~14 ~7 ~ ~16 minecraft:oak_log ["pillar_axis"="z"]

# Forked limbs, cabin bearers and hanging lights beneath the porch.
fill ~13 ~6 ~11 ~16 ~6 ~13 minecraft:oak_log ["pillar_axis"="z"]
fill ~12 ~7 ~8 ~15 ~7 ~11 minecraft:oak_log ["pillar_axis"="z"]
fill ~9 ~8 ~8 ~17 ~8 ~9 minecraft:oak_log ["pillar_axis"="x"]
fill ~9 ~8 ~12 ~17 ~8 ~12 minecraft:oak_log ["pillar_axis"="x"]
fill ~9 ~9 ~5 ~9 ~9 ~13 minecraft:oak_log ["pillar_axis"="z"]
fill ~17 ~9 ~5 ~17 ~9 ~13 minecraft:oak_log ["pillar_axis"="z"]
fill ~10 ~9 ~6 ~16 ~9 ~6 minecraft:oak_log ["pillar_axis"="x"]
setblock ~9 ~8 ~6 minecraft:lantern ["hanging"=true]
setblock ~17 ~8 ~6 minecraft:lantern ["hanging"=true]
fill ~17 ~6 ~15 ~20 ~6 ~16 minecraft:oak_log ["pillar_axis"="x"]
fill ~19 ~7 ~14 ~22 ~7 ~15 minecraft:oak_log ["pillar_axis"="x"]
fill ~21 ~8 ~12 ~24 ~8 ~14 minecraft:oak_log ["pillar_axis"="x"]
fill ~23 ~9 ~9 ~23 ~9 ~15 minecraft:oak_log ["pillar_axis"="z"]
fill ~23 ~9 ~9 ~23 ~12 ~9 minecraft:oak_log
setblock ~23 ~8 ~10 minecraft:lantern ["hanging"=true]
fill ~15 ~7 ~16 ~15 ~7 ~20 minecraft:oak_log ["pillar_axis"="z"]
fill ~14 ~8 ~19 ~20 ~8 ~19 minecraft:oak_log ["pillar_axis"="x"]
fill ~15 ~9 ~19 ~15 ~9 ~23 minecraft:oak_log ["pillar_axis"="z"]
fill ~16 ~9 ~20 ~20 ~9 ~20 minecraft:oak_log ["pillar_axis"="x"]
fill ~20 ~9 ~20 ~20 ~10 ~20 minecraft:oak_log
fill ~13 ~13 ~15 ~15 ~13 ~19 minecraft:oak_log ["pillar_axis"="z"]
fill ~10 ~14 ~18 ~14 ~14 ~18 minecraft:oak_log ["pillar_axis"="x"]
fill ~8 ~15 ~17 ~11 ~15 ~17 minecraft:oak_log ["pillar_axis"="x"]
fill ~7 ~16 ~12 ~8 ~16 ~17 minecraft:oak_log ["pillar_axis"="z"]
fill ~8 ~16 ~13 ~8 ~24 ~13 minecraft:oak_log
fill ~6 ~24 ~12 ~10 ~24 ~12 minecraft:oak_log ["pillar_axis"="x"]
fill ~6 ~24 ~15 ~10 ~24 ~15 minecraft:oak_log ["pillar_axis"="x"]
fill ~9 ~16 ~15 ~9 ~24 ~15 minecraft:spruce_log
fill ~8 ~17 ~15 ~14 ~17 ~15 minecraft:oak_log ["pillar_axis"="x"]
fill ~15 ~15 ~14 ~19 ~15 ~14 minecraft:oak_log ["pillar_axis"="x"]
fill ~18 ~16 ~13 ~22 ~16 ~13 minecraft:oak_log ["pillar_axis"="x"]
fill ~20 ~17 ~11 ~20 ~17 ~14 minecraft:oak_log ["pillar_axis"="z"]
fill ~16 ~17 ~16 ~19 ~17 ~16 minecraft:oak_log ["pillar_axis"="x"]
fill ~15 ~18 ~16 ~16 ~18 ~16 minecraft:oak_log ["pillar_axis"="x"]
fill ~16 ~18 ~17 ~16 ~18 ~20 minecraft:oak_log ["pillar_axis"="z"]
fill ~8 ~6 ~15 ~13 ~6 ~15 minecraft:oak_log ["pillar_axis"="x"]
fill ~8 ~6 ~15 ~8 ~10 ~15 minecraft:oak_log
fill ~7 ~10 ~10 ~8 ~10 ~15 minecraft:oak_log ["pillar_axis"="z"]
fill ~7 ~10 ~10 ~7 ~12 ~10 minecraft:oak_log
fill ~16 ~9 ~21 ~16 ~9 ~24 minecraft:oak_log ["pillar_axis"="z"]
fill ~16 ~8 ~21 ~16 ~9 ~21 minecraft:oak_log
fill ~16 ~9 ~21 ~20 ~9 ~21 minecraft:oak_log ["pillar_axis"="x"]
fill ~8 ~9 ~19 ~8 ~9 ~22 minecraft:oak_log ["pillar_axis"="z"]
fill ~8 ~9 ~19 ~14 ~9 ~19 minecraft:oak_log ["pillar_axis"="x"]

# Canted forks carry the high switchback and its landings.
fill ~13 ~12 ~17 ~13 ~12 ~22 minecraft:oak_log ["pillar_axis"="z"]
fill ~13 ~12 ~22 ~16 ~12 ~23 minecraft:oak_log ["pillar_axis"="x"]
fill ~9 ~16 ~18 ~9 ~16 ~21 minecraft:oak_log ["pillar_axis"="z"]
fill ~8 ~17 ~21 ~9 ~17 ~23 minecraft:oak_log ["pillar_axis"="z"]
fill ~7 ~18 ~23 ~9 ~18 ~24 minecraft:oak_log ["pillar_axis"="x"]
fill ~6 ~18 ~16 ~6 ~18 ~21 minecraft:oak_log ["pillar_axis"="z"]
fill ~6 ~16 ~16 ~6 ~18 ~16 minecraft:oak_log
fill ~6 ~16 ~16 ~8 ~16 ~16 minecraft:oak_log ["pillar_axis"="x"]

# Short, mature glow vines hang clear of the stairway.
setblock ~6 ~11 ~10 minecraft:oak_log
setblock ~6 ~10 ~10 minecraft:cave_vines_head_with_berries ["growing_plant_age"=25]
setblock ~22 ~17 ~12 minecraft:oak_log
setblock ~22 ~16 ~12 minecraft:cave_vines_head_with_berries ["growing_plant_age"=25]
setblock ~21 ~8 ~21 minecraft:oak_log
setblock ~21 ~7 ~21 minecraft:cave_vines_head_with_berries ["growing_plant_age"=25]
setblock ~6 ~7 ~16 minecraft:oak_log
setblock ~6 ~6 ~16 minecraft:cave_vines_head_with_berries ["growing_plant_age"=25]
setblock ~23 ~10 ~8 minecraft:oak_log
setblock ~23 ~9 ~8 minecraft:cave_vines_head_with_berries ["growing_plant_age"=25]
setblock ~7 ~9 ~22 minecraft:oak_log
setblock ~7 ~8 ~22 minecraft:cave_vines_head_with_berries ["growing_plant_age"=25]

# Cabin and porches. Front and side doorways join a loop around the windows.
fill ~8 ~10 ~4 ~18 ~20 ~14 minecraft:air
fill ~9 ~10 ~5 ~17 ~10 ~13 minecraft:oak_planks
fill ~9 ~11 ~7 ~17 ~14 ~13 minecraft:spruce_planks
fill ~10 ~11 ~8 ~16 ~14 ~12 minecraft:air
fill ~9 ~11 ~7 ~9 ~15 ~7 minecraft:spruce_log
fill ~9 ~11 ~13 ~9 ~15 ~13 minecraft:spruce_log
fill ~17 ~11 ~7 ~17 ~15 ~7 minecraft:spruce_log
fill ~17 ~11 ~13 ~17 ~15 ~13 minecraft:spruce_log
fill ~10 ~12 ~7 ~12 ~13 ~7 minecraft:glass
fill ~14 ~12 ~7 ~16 ~13 ~7 minecraft:glass
fill ~9 ~12 ~9 ~9 ~13 ~11 minecraft:glass
fill ~11 ~12 ~13 ~15 ~13 ~13 minecraft:glass
fill ~17 ~12 ~8 ~17 ~13 ~9 minecraft:glass
fill ~13 ~11 ~7 ~13 ~13 ~7 minecraft:air
fill ~17 ~11 ~10 ~17 ~13 ~10 minecraft:air
fill ~9 ~11 ~5 ~9 ~14 ~5 minecraft:spruce_log
setblock ~9 ~13 ~6 minecraft:lantern ["hanging"=true]
fill ~17 ~11 ~5 ~17 ~14 ~5 minecraft:spruce_log
setblock ~17 ~13 ~6 minecraft:lantern ["hanging"=true]
fill ~9 ~14 ~5 ~17 ~14 ~6 minecraft:spruce_planks
fill ~8 ~15 ~6 ~8 ~15 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=0,"upside_down_bit"=false]
fill ~18 ~15 ~6 ~18 ~15 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
fill ~9 ~15 ~6 ~17 ~15 ~14 minecraft:oak_planks
fill ~9 ~16 ~6 ~9 ~16 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=0,"upside_down_bit"=false]
fill ~17 ~16 ~6 ~17 ~16 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
fill ~10 ~16 ~6 ~16 ~16 ~14 minecraft:oak_planks
fill ~10 ~17 ~6 ~10 ~17 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=0,"upside_down_bit"=false]
fill ~16 ~17 ~6 ~16 ~17 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
fill ~11 ~17 ~6 ~15 ~17 ~14 minecraft:oak_planks
fill ~11 ~18 ~6 ~11 ~18 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=0,"upside_down_bit"=false]
fill ~15 ~18 ~6 ~15 ~18 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
fill ~12 ~18 ~6 ~14 ~18 ~14 minecraft:oak_planks
fill ~12 ~19 ~6 ~12 ~19 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=0,"upside_down_bit"=false]
fill ~14 ~19 ~6 ~14 ~19 ~14 minecraft:dark_oak_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
fill ~13 ~19 ~6 ~13 ~19 ~14 minecraft:oak_planks
fill ~13 ~20 ~6 ~13 ~20 ~14 minecraft:dark_oak_planks
setblock ~13 ~17 ~6 minecraft:sea_lantern
setblock ~13 ~15 ~10 minecraft:sea_lantern
setblock ~10 ~11 ~8 minecraft:crafting_table
setblock ~11 ~11 ~8 minecraft:chest ["minecraft:cardinal_direction"="south"]
setblock ~10 ~11 ~11 minecraft:bed ["direction"=0,"head_piece_bit"=false,"occupied_bit"=false]
setblock ~10 ~11 ~12 minecraft:bed ["direction"=0,"head_piece_bit"=true,"occupied_bit"=false]
setblock ~11 ~11 ~11 minecraft:bed ["direction"=0,"head_piece_bit"=false,"occupied_bit"=false]
setblock ~11 ~11 ~12 minecraft:bed ["direction"=0,"head_piece_bit"=true,"occupied_bit"=false]
fill ~10 ~11 ~9 ~11 ~11 ~9 minecraft:green_carpet
fill ~15 ~11 ~8 ~16 ~11 ~8 minecraft:dark_oak_stairs ["weirdo_direction"=3,"upside_down_bit"=false]
setblock ~15 ~11 ~12 minecraft:bookshelf
setblock ~15 ~12 ~12 minecraft:lantern
fill ~9 ~10 ~4 ~21 ~10 ~4 minecraft:oak_log ["pillar_axis"="x"]
fill ~9 ~11 ~4 ~20 ~11 ~4 minecraft:oak_fence
fill ~9 ~11 ~5 ~9 ~11 ~6 minecraft:oak_fence

# Branch boardwalk and pond balcony. Leave three blocks of headroom.
fill ~19 ~11 ~5 ~21 ~14 ~19 minecraft:air
fill ~18 ~11 ~5 ~18 ~13 ~13 minecraft:air
fill ~15 ~11 ~17 ~20 ~13 ~20 minecraft:air
fill ~21 ~11 ~10 ~26 ~13 ~15 minecraft:air
fill ~18 ~10 ~5 ~20 ~10 ~13 minecraft:oak_planks
fill ~19 ~10 ~14 ~20 ~10 ~19 minecraft:oak_planks
fill ~15 ~10 ~18 ~18 ~10 ~19 minecraft:oak_planks
fill ~21 ~10 ~10 ~26 ~10 ~15 minecraft:oak_planks
fill ~21 ~10 ~5 ~21 ~10 ~19 minecraft:oak_log ["pillar_axis"="z"]
fill ~18 ~10 ~14 ~18 ~10 ~17 minecraft:oak_log ["pillar_axis"="z"]
fill ~15 ~10 ~17 ~17 ~10 ~17 minecraft:oak_log ["pillar_axis"="x"]
fill ~17 ~10 ~20 ~21 ~10 ~20 minecraft:oak_log ["pillar_axis"="x"]
fill ~21 ~11 ~4 ~21 ~11 ~10 minecraft:oak_fence
fill ~21 ~11 ~15 ~21 ~11 ~20 minecraft:oak_fence
fill ~22 ~11 ~10 ~26 ~11 ~10 minecraft:oak_fence
fill ~22 ~11 ~15 ~26 ~11 ~15 minecraft:oak_fence
fill ~26 ~11 ~11 ~26 ~11 ~14 minecraft:oak_fence
fill ~18 ~11 ~14 ~18 ~11 ~17 minecraft:oak_fence
fill ~15 ~11 ~17 ~17 ~11 ~17 minecraft:oak_fence
fill ~17 ~11 ~20 ~20 ~11 ~20 minecraft:oak_fence
setblock ~26 ~11 ~10 minecraft:spruce_log
setblock ~26 ~12 ~10 minecraft:lantern
setblock ~26 ~11 ~15 minecraft:spruce_log
setblock ~26 ~12 ~15 minecraft:lantern
setblock ~20 ~11 ~4 minecraft:spruce_log
setblock ~20 ~12 ~4 minecraft:lantern
setblock ~9 ~11 ~4 minecraft:spruce_log
setblock ~9 ~12 ~4 minecraft:lantern
setblock ~21 ~11 ~19 minecraft:spruce_log
setblock ~21 ~12 ~19 minecraft:lantern

# Winding twin-width stairs. Side fences follow every tread.
fill ~10 ~1 ~10 ~11 ~3 ~10 minecraft:air
fill ~10 ~ ~10 ~11 ~ ~10 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~9 ~ ~10 minecraft:spruce_log
setblock ~9 ~1 ~10 minecraft:oak_fence
setblock ~12 ~ ~10 minecraft:spruce_log
setblock ~12 ~1 ~10 minecraft:oak_fence
fill ~10 ~2 ~11 ~11 ~4 ~11 minecraft:air
fill ~10 ~1 ~11 ~11 ~1 ~11 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~9 ~1 ~11 minecraft:spruce_log
setblock ~9 ~2 ~11 minecraft:oak_fence
setblock ~12 ~1 ~11 minecraft:spruce_log
setblock ~12 ~2 ~11 minecraft:oak_fence
fill ~10 ~3 ~12 ~11 ~5 ~12 minecraft:air
fill ~10 ~2 ~12 ~11 ~2 ~12 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~9 ~2 ~12 minecraft:spruce_log
setblock ~9 ~3 ~12 minecraft:oak_fence
setblock ~12 ~2 ~12 minecraft:spruce_log
setblock ~12 ~3 ~12 minecraft:oak_fence
fill ~10 ~4 ~13 ~11 ~6 ~13 minecraft:air
fill ~10 ~3 ~13 ~11 ~3 ~13 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~9 ~3 ~13 minecraft:spruce_log
setblock ~9 ~4 ~13 minecraft:oak_fence
setblock ~12 ~3 ~13 minecraft:spruce_log
setblock ~12 ~4 ~13 minecraft:oak_fence
fill ~10 ~5 ~14 ~11 ~7 ~14 minecraft:air
fill ~10 ~4 ~14 ~11 ~4 ~14 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~9 ~4 ~14 minecraft:spruce_log
setblock ~9 ~5 ~14 minecraft:oak_fence
setblock ~12 ~4 ~14 minecraft:spruce_log
setblock ~12 ~5 ~14 minecraft:oak_fence
fill ~10 ~6 ~15 ~11 ~8 ~15 minecraft:air
fill ~10 ~5 ~15 ~11 ~5 ~15 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~9 ~5 ~15 minecraft:spruce_log
setblock ~9 ~6 ~15 minecraft:oak_fence
setblock ~12 ~5 ~15 minecraft:spruce_log
setblock ~12 ~6 ~15 minecraft:oak_fence
fill ~10 ~7 ~16 ~11 ~9 ~16 minecraft:air
fill ~10 ~6 ~16 ~11 ~6 ~16 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~9 ~6 ~16 minecraft:spruce_log
setblock ~9 ~7 ~16 minecraft:oak_fence
setblock ~12 ~6 ~16 minecraft:spruce_log
setblock ~12 ~7 ~16 minecraft:oak_fence
fill ~10 ~8 ~17 ~11 ~10 ~17 minecraft:air
fill ~10 ~7 ~17 ~11 ~7 ~17 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~9 ~7 ~17 minecraft:spruce_log
setblock ~9 ~8 ~17 minecraft:oak_fence
setblock ~12 ~7 ~17 minecraft:spruce_log
setblock ~12 ~8 ~17 minecraft:oak_fence
fill ~10 ~8 ~18 ~11 ~10 ~19 minecraft:air
fill ~10 ~7 ~18 ~11 ~7 ~19 minecraft:oak_planks
fill ~9 ~7 ~18 ~9 ~7 ~20 minecraft:oak_log ["pillar_axis"="z"]
fill ~10 ~7 ~20 ~11 ~7 ~20 minecraft:oak_log ["pillar_axis"="x"]
fill ~9 ~8 ~18 ~9 ~8 ~20 minecraft:oak_fence
fill ~10 ~8 ~20 ~11 ~8 ~20 minecraft:oak_fence
fill ~12 ~9 ~18 ~12 ~11 ~19 minecraft:air
fill ~12 ~8 ~18 ~12 ~8 ~19 minecraft:spruce_stairs ["weirdo_direction"=0,"upside_down_bit"=false]
setblock ~12 ~8 ~17 minecraft:spruce_log
setblock ~12 ~9 ~17 minecraft:oak_fence
setblock ~12 ~8 ~20 minecraft:spruce_log
setblock ~12 ~9 ~20 minecraft:oak_fence
fill ~13 ~10 ~18 ~13 ~12 ~19 minecraft:air
fill ~13 ~9 ~18 ~13 ~9 ~19 minecraft:spruce_stairs ["weirdo_direction"=0,"upside_down_bit"=false]
setblock ~13 ~9 ~17 minecraft:spruce_log
setblock ~13 ~10 ~17 minecraft:oak_fence
setblock ~13 ~9 ~20 minecraft:spruce_log
setblock ~13 ~10 ~20 minecraft:oak_fence
fill ~14 ~11 ~18 ~14 ~13 ~19 minecraft:air
fill ~14 ~10 ~18 ~14 ~10 ~19 minecraft:spruce_stairs ["weirdo_direction"=0,"upside_down_bit"=false]
setblock ~14 ~10 ~17 minecraft:spruce_log
setblock ~14 ~11 ~17 minecraft:oak_fence
setblock ~14 ~10 ~20 minecraft:spruce_log
setblock ~14 ~11 ~20 minecraft:oak_fence
fill ~15 ~12 ~20 ~16 ~14 ~20 minecraft:air
fill ~15 ~11 ~20 ~16 ~11 ~20 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~14 ~11 ~20 minecraft:spruce_log
setblock ~14 ~12 ~20 minecraft:oak_fence
setblock ~17 ~11 ~20 minecraft:spruce_log
setblock ~17 ~12 ~20 minecraft:oak_fence
fill ~15 ~13 ~21 ~16 ~15 ~21 minecraft:air
fill ~15 ~12 ~21 ~16 ~12 ~21 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~14 ~12 ~21 minecraft:spruce_log
setblock ~14 ~13 ~21 minecraft:oak_fence
setblock ~17 ~12 ~21 minecraft:spruce_log
setblock ~17 ~13 ~21 minecraft:oak_fence
fill ~15 ~14 ~22 ~16 ~16 ~22 minecraft:air
fill ~15 ~13 ~22 ~16 ~13 ~22 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~14 ~13 ~22 minecraft:spruce_log
setblock ~14 ~14 ~22 minecraft:oak_fence
setblock ~17 ~13 ~22 minecraft:spruce_log
setblock ~17 ~14 ~22 minecraft:oak_fence
fill ~15 ~14 ~23 ~16 ~16 ~24 minecraft:air
fill ~15 ~13 ~23 ~16 ~13 ~24 minecraft:oak_planks
fill ~17 ~13 ~23 ~17 ~13 ~25 minecraft:oak_log ["pillar_axis"="z"]
fill ~15 ~13 ~25 ~16 ~13 ~25 minecraft:oak_log ["pillar_axis"="x"]
fill ~17 ~14 ~23 ~17 ~14 ~25 minecraft:oak_fence
fill ~15 ~14 ~25 ~16 ~14 ~25 minecraft:oak_fence
fill ~14 ~15 ~23 ~14 ~17 ~24 minecraft:air
fill ~14 ~14 ~23 ~14 ~14 ~24 minecraft:spruce_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
setblock ~14 ~14 ~22 minecraft:spruce_log
setblock ~14 ~15 ~22 minecraft:oak_fence
setblock ~14 ~14 ~25 minecraft:spruce_log
setblock ~14 ~15 ~25 minecraft:oak_fence
fill ~13 ~16 ~23 ~13 ~18 ~24 minecraft:air
fill ~13 ~15 ~23 ~13 ~15 ~24 minecraft:spruce_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
setblock ~13 ~15 ~22 minecraft:spruce_log
setblock ~13 ~16 ~22 minecraft:oak_fence
setblock ~13 ~15 ~25 minecraft:spruce_log
setblock ~13 ~16 ~25 minecraft:oak_fence
fill ~12 ~17 ~23 ~12 ~19 ~24 minecraft:air
fill ~12 ~16 ~23 ~12 ~16 ~24 minecraft:spruce_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
setblock ~12 ~16 ~22 minecraft:spruce_log
setblock ~12 ~17 ~22 minecraft:oak_fence
setblock ~12 ~16 ~25 minecraft:spruce_log
setblock ~12 ~17 ~25 minecraft:oak_fence
fill ~11 ~18 ~23 ~11 ~20 ~24 minecraft:air
fill ~11 ~17 ~23 ~11 ~17 ~24 minecraft:spruce_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
setblock ~11 ~17 ~22 minecraft:spruce_log
setblock ~11 ~18 ~22 minecraft:oak_fence
setblock ~11 ~17 ~25 minecraft:spruce_log
setblock ~11 ~18 ~25 minecraft:oak_fence
fill ~10 ~19 ~23 ~10 ~21 ~24 minecraft:air
fill ~10 ~18 ~23 ~10 ~18 ~24 minecraft:spruce_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
setblock ~10 ~18 ~22 minecraft:spruce_log
setblock ~10 ~19 ~22 minecraft:oak_fence
setblock ~10 ~18 ~25 minecraft:spruce_log
setblock ~10 ~19 ~25 minecraft:oak_fence
fill ~9 ~20 ~23 ~9 ~22 ~24 minecraft:air
fill ~9 ~19 ~23 ~9 ~19 ~24 minecraft:spruce_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
setblock ~9 ~19 ~22 minecraft:spruce_log
setblock ~9 ~20 ~22 minecraft:oak_fence
setblock ~9 ~19 ~25 minecraft:spruce_log
setblock ~9 ~20 ~25 minecraft:oak_fence
fill ~7 ~20 ~23 ~8 ~22 ~24 minecraft:air
fill ~7 ~19 ~23 ~8 ~19 ~24 minecraft:oak_planks
fill ~6 ~19 ~23 ~6 ~19 ~25 minecraft:oak_log ["pillar_axis"="z"]
fill ~7 ~19 ~25 ~8 ~19 ~25 minecraft:oak_log ["pillar_axis"="x"]
fill ~6 ~20 ~23 ~6 ~20 ~25 minecraft:oak_fence
fill ~7 ~20 ~25 ~8 ~20 ~25 minecraft:oak_fence
fill ~7 ~21 ~22 ~8 ~23 ~22 minecraft:air
fill ~7 ~20 ~22 ~8 ~20 ~22 minecraft:spruce_stairs ["weirdo_direction"=3,"upside_down_bit"=false]
setblock ~6 ~20 ~22 minecraft:spruce_log
setblock ~6 ~21 ~22 minecraft:oak_fence
setblock ~9 ~20 ~22 minecraft:spruce_log
setblock ~9 ~21 ~22 minecraft:oak_fence
fill ~7 ~22 ~21 ~8 ~24 ~21 minecraft:air
fill ~7 ~21 ~21 ~8 ~21 ~21 minecraft:spruce_stairs ["weirdo_direction"=3,"upside_down_bit"=false]
setblock ~6 ~21 ~21 minecraft:spruce_log
setblock ~6 ~22 ~21 minecraft:oak_fence
setblock ~9 ~21 ~21 minecraft:spruce_log
setblock ~9 ~22 ~21 minecraft:oak_fence
fill ~7 ~23 ~20 ~8 ~25 ~20 minecraft:air
fill ~7 ~22 ~20 ~8 ~22 ~20 minecraft:spruce_stairs ["weirdo_direction"=3,"upside_down_bit"=false]
setblock ~6 ~22 ~20 minecraft:spruce_log
setblock ~6 ~23 ~20 minecraft:oak_fence
setblock ~9 ~22 ~20 minecraft:spruce_log
setblock ~9 ~23 ~20 minecraft:oak_fence
fill ~7 ~24 ~19 ~8 ~26 ~19 minecraft:air
fill ~7 ~23 ~19 ~8 ~23 ~19 minecraft:spruce_stairs ["weirdo_direction"=3,"upside_down_bit"=false]
setblock ~6 ~23 ~19 minecraft:spruce_log
setblock ~6 ~24 ~19 minecraft:oak_fence
setblock ~9 ~23 ~19 minecraft:spruce_log
setblock ~9 ~24 ~19 minecraft:oak_fence
fill ~7 ~25 ~18 ~8 ~27 ~18 minecraft:air
fill ~7 ~24 ~18 ~8 ~24 ~18 minecraft:spruce_stairs ["weirdo_direction"=3,"upside_down_bit"=false]
setblock ~6 ~24 ~18 minecraft:spruce_log
setblock ~6 ~25 ~18 minecraft:oak_fence
setblock ~9 ~24 ~18 minecraft:spruce_log
setblock ~9 ~25 ~18 minecraft:oak_fence
fill ~7 ~26 ~17 ~8 ~27 ~17 minecraft:air
fill ~7 ~25 ~17 ~8 ~25 ~17 minecraft:spruce_stairs ["weirdo_direction"=3,"upside_down_bit"=false]
setblock ~6 ~25 ~17 minecraft:spruce_log
setblock ~6 ~26 ~17 minecraft:oak_fence
setblock ~9 ~25 ~17 minecraft:spruce_log
setblock ~9 ~26 ~17 minecraft:oak_fence

# Lookout above the crown, with a guarded stair opening.
fill ~5 ~26 ~10 ~11 ~27 ~16 minecraft:air
fill ~5 ~25 ~10 ~11 ~25 ~16 minecraft:oak_planks
fill ~5 ~26 ~10 ~5 ~26 ~16 minecraft:oak_fence
fill ~11 ~26 ~10 ~11 ~26 ~16 minecraft:oak_fence
fill ~6 ~26 ~10 ~10 ~26 ~10 minecraft:oak_fence
setblock ~6 ~26 ~16 minecraft:oak_fence
fill ~9 ~26 ~16 ~10 ~26 ~16 minecraft:oak_fence
setblock ~5 ~26 ~10 minecraft:spruce_log
setblock ~5 ~27 ~10 minecraft:lantern
setblock ~5 ~26 ~16 minecraft:spruce_log
setblock ~5 ~27 ~16 minecraft:lantern
setblock ~11 ~26 ~10 minecraft:spruce_log
setblock ~11 ~27 ~10 minecraft:lantern
setblock ~11 ~26 ~16 minecraft:spruce_log
setblock ~11 ~27 ~16 minecraft:lantern
say Squiggle Builds: treehouse complete! Follow the lantern path. Turn onto the branch walk for the cabin or keep climbing to the lookout.
