# Stand on a full block level with the water. Highest water blocks at Y -1.
# Displace water with solid blocks before cutting any air spaces.
fill ~3 ~-8 ~11 ~15 ~-3 ~21 minecraft:glass
fill ~7 ~-8 ~4 ~11 ~ ~11 minecraft:stone_bricks
fill ~7 ~1 ~4 ~11 ~4 ~8 minecraft:glass
# Surface dock, raised gold sill and two entrance lights.
fill ~7 ~-1 ~3 ~11 ~-1 ~3 minecraft:oak_planks
fill ~8 ~ ~4 ~10 ~ ~4 minecraft:gold_block
fill ~7 ~1 ~4 ~7 ~3 ~4 minecraft:sea_lantern
fill ~11 ~1 ~4 ~11 ~3 ~4 minecraft:sea_lantern
# Descend south. Keep a solid roof over the transition into the room.
fill ~8 ~1 ~4 ~10 ~3 ~4 minecraft:air
fill ~8 ~ ~5 ~10 ~3 ~5 minecraft:air
fill ~8 ~-1 ~6 ~10 ~2 ~6 minecraft:air
fill ~8 ~-2 ~7 ~10 ~1 ~7 minecraft:air
fill ~8 ~-3 ~8 ~10 ~ ~8 minecraft:air
fill ~8 ~-4 ~9 ~10 ~-1 ~9 minecraft:air
fill ~8 ~-5 ~10 ~10 ~-2 ~10 minecraft:air
fill ~8 ~-6 ~11 ~10 ~-3 ~11 minecraft:air
fill ~4 ~-7 ~12 ~14 ~-4 ~20 minecraft:air
fill ~8 ~-8 ~11 ~10 ~-8 ~20 minecraft:smooth_stone
setblock ~9 ~-8 ~12 minecraft:sea_lantern
setblock ~6 ~-3 ~16 minecraft:sea_lantern
setblock ~12 ~-3 ~16 minecraft:sea_lantern
setblock ~9 ~-8 ~19 minecraft:sea_lantern
say Instant Builds: underwater complete! Step up between the lights onto gold, then head south.
