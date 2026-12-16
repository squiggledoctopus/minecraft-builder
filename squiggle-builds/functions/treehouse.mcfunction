# Trunk, enclosed cabin and persistent canopy.
fill ~3 ~ ~3 ~17 ~15 ~20 minecraft:air
fill ~3 ~-1 ~3 ~17 ~-1 ~20 minecraft:grass_block
fill ~9 ~ ~13 ~11 ~5 ~15 minecraft:oak_log
fill ~6 ~6 ~10 ~14 ~10 ~18 minecraft:oak_planks
fill ~7 ~7 ~11 ~13 ~9 ~17 minecraft:air
fill ~10 ~7 ~10 ~10 ~8 ~10 minecraft:air
fill ~6 ~8 ~13 ~6 ~9 ~15 minecraft:glass
fill ~14 ~8 ~13 ~14 ~9 ~15 minecraft:glass
setblock ~10 ~10 ~14 minecraft:sea_lantern
fill ~4 ~11 ~8 ~16 ~12 ~20 minecraft:azalea_leaves ["persistent_bit"=true]
fill ~6 ~13 ~10 ~14 ~14 ~18 minecraft:azalea_leaves ["persistent_bit"=true]
fill ~8 ~15 ~12 ~12 ~15 ~16 minecraft:azalea_leaves ["persistent_bit"=true]
# Walk south up the steps to the cabin.
setblock ~10 ~ ~3 minecraft:oak_planks
setblock ~10 ~1 ~4 minecraft:oak_planks
setblock ~10 ~2 ~5 minecraft:oak_planks
setblock ~10 ~3 ~6 minecraft:oak_planks
setblock ~10 ~4 ~7 minecraft:oak_planks
setblock ~10 ~5 ~8 minecraft:oak_planks
setblock ~10 ~6 ~9 minecraft:oak_planks
# West lookout with a single opening into the cabin.
fill ~3 ~6 ~11 ~5 ~6 ~17 minecraft:oak_planks
fill ~3 ~7 ~11 ~3 ~7 ~17 minecraft:oak_fence
fill ~4 ~7 ~11 ~5 ~7 ~11 minecraft:oak_fence
fill ~4 ~7 ~17 ~5 ~7 ~17 minecraft:oak_fence
fill ~6 ~7 ~12 ~6 ~8 ~12 minecraft:air
say Squiggle Builds: treehouse complete! Climb the wooden steps.
