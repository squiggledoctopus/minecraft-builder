# Flat reset lane. All landings are one block above the grass.
fill ~3 ~ ~3 ~24 ~5 ~13 minecraft:air
fill ~3 ~-1 ~3 ~24 ~-1 ~13 minecraft:grass_block
# Start on emerald. Head east across broad pads with one-block gaps.
fill ~3 ~ ~4 ~5 ~ ~6 minecraft:emerald_block
fill ~7 ~ ~4 ~8 ~ ~6 minecraft:oak_planks
fill ~10 ~ ~4 ~11 ~ ~6 minecraft:oak_planks
fill ~13 ~ ~4 ~14 ~ ~6 minecraft:oak_planks
fill ~16 ~ ~4 ~17 ~ ~6 minecraft:oak_planks
# Narrow to two blocks. Turn south at the lantern strip.
fill ~19 ~ ~4 ~20 ~ ~5 minecraft:glass
fill ~22 ~ ~4 ~23 ~ ~5 minecraft:sea_lantern
fill ~22 ~ ~7 ~23 ~ ~8 minecraft:sea_lantern
fill ~22 ~ ~10 ~23 ~ ~11 minecraft:sea_lantern
# Head west across single blocks with two-block gaps.
setblock ~19 ~ ~11 minecraft:diamond_block
setblock ~16 ~ ~11 minecraft:diamond_block
setblock ~13 ~ ~11 minecraft:diamond_block
setblock ~10 ~ ~11 minecraft:diamond_block
setblock ~7 ~ ~11 minecraft:diamond_block
fill ~3 ~ ~10 ~4 ~ ~12 minecraft:gold_block
say Squiggle Builds: parkour complete! Start on emerald, turn at the lights and finish on gold.
