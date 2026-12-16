# Feet at Y 0, water surface blocks at Y -1. Seal both volumes before carving.
fill ~3 ~-8 ~11 ~15 ~-3 ~21 minecraft:glass
fill ~7 ~-8 ~3 ~11 ~ ~11 minecraft:glass
# Open landing above the waterline. Walk south down the dry staircase.
fill ~8 ~ ~3 ~10 ~ ~4 minecraft:air
fill ~8 ~-1 ~5 ~10 ~ ~5 minecraft:air
fill ~8 ~-2 ~6 ~10 ~ ~6 minecraft:air
fill ~8 ~-3 ~7 ~10 ~-1 ~7 minecraft:air
fill ~8 ~-4 ~8 ~10 ~-2 ~8 minecraft:air
fill ~8 ~-5 ~9 ~10 ~-3 ~9 minecraft:air
fill ~8 ~-6 ~10 ~10 ~-4 ~10 minecraft:air
fill ~8 ~-7 ~11 ~10 ~-4 ~11 minecraft:air
fill ~4 ~-7 ~12 ~14 ~-4 ~20 minecraft:air
fill ~8 ~-8 ~11 ~10 ~-8 ~20 minecraft:smooth_stone
setblock ~9 ~-8 ~12 minecraft:sea_lantern
setblock ~6 ~-3 ~16 minecraft:sea_lantern
setblock ~12 ~-3 ~16 minecraft:sea_lantern
setblock ~9 ~-8 ~19 minecraft:sea_lantern
say Instant Builds: underwater complete! Use the surface stairs.
