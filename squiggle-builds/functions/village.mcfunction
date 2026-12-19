# Two streets across the front gardens, linked around the green.
fill ~3 ~ ~3 ~43 ~15 ~40 minecraft:air
fill ~3 ~-1 ~3 ~43 ~-1 ~40 minecraft:grass_block
fill ~9 ~-1 ~3 ~37 ~-1 ~4 minecraft:smooth_stone
fill ~9 ~-1 ~22 ~37 ~-1 ~23 minecraft:smooth_stone
fill ~19 ~-1 ~5 ~19 ~-1 ~35 minecraft:smooth_stone
fill ~27 ~-1 ~5 ~27 ~-1 ~35 minecraft:smooth_stone
fill ~20 ~-1 ~5 ~26 ~-1 ~15 minecraft:smooth_stone
fill ~20 ~-1 ~27 ~26 ~-1 ~27 minecraft:smooth_stone
fill ~20 ~-1 ~35 ~26 ~-1 ~35 minecraft:smooth_stone
execute positioned ~3 ~ ~5 run function internal/house
execute positioned ~29 ~ ~5 run function internal/house
execute positioned ~3 ~ ~24 run function internal/house
execute positioned ~29 ~ ~24 run function internal/house
# Lined well with a raised rim.
fill ~22 ~-2 ~10 ~24 ~ ~12 minecraft:stone_bricks
fill ~23 ~-1 ~11 ~23 ~ ~11 minecraft:water
# Irrigated wheat beds.
fill ~20 ~-2 ~28 ~26 ~-2 ~34 minecraft:dirt
fill ~23 ~-1 ~28 ~23 ~-1 ~34 minecraft:water
fill ~20 ~-1 ~28 ~22 ~-1 ~34 minecraft:farmland
fill ~24 ~-1 ~28 ~26 ~-1 ~34 minecraft:farmland
fill ~20 ~ ~28 ~22 ~ ~34 minecraft:wheat
fill ~24 ~ ~28 ~26 ~ ~34 minecraft:wheat
say Squiggle Builds: village complete! Explore four two-storey cottages, the well and the farm.
