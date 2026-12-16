# Four cottages facing north on two connected streets.
fill ~3 ~ ~3 ~25 ~5 ~26 minecraft:air
fill ~3 ~-1 ~3 ~25 ~-1 ~26 minecraft:grass_block
fill ~7 ~-1 ~3 ~21 ~-1 ~4 minecraft:smooth_stone
fill ~7 ~-1 ~18 ~21 ~-1 ~19 minecraft:smooth_stone
fill ~12 ~-1 ~3 ~12 ~-1 ~19 minecraft:smooth_stone
fill ~16 ~-1 ~3 ~16 ~-1 ~19 minecraft:smooth_stone
fill ~12 ~-1 ~11 ~16 ~-1 ~15 minecraft:smooth_stone
execute positioned ~4 ~ ~5 run function internal/house
execute positioned ~18 ~ ~5 run function internal/house
execute positioned ~4 ~ ~20 run function internal/house
execute positioned ~18 ~ ~20 run function internal/house
# Lined well with a raised rim.
fill ~13 ~-2 ~12 ~15 ~ ~14 minecraft:stone_bricks
fill ~14 ~-1 ~13 ~14 ~ ~13 minecraft:water
# Irrigated wheat beds with a solid base beneath the water.
fill ~18 ~-2 ~13 ~24 ~-2 ~16 minecraft:dirt
fill ~21 ~-1 ~13 ~21 ~-1 ~16 minecraft:water
fill ~18 ~-1 ~13 ~20 ~-1 ~16 minecraft:farmland
fill ~22 ~-1 ~13 ~24 ~-1 ~16 minecraft:farmland
fill ~18 ~ ~13 ~20 ~ ~16 minecraft:wheat
fill ~22 ~ ~13 ~24 ~ ~16 minecraft:wheat
say Squiggle Builds: village complete! Explore the cottages and farm.
