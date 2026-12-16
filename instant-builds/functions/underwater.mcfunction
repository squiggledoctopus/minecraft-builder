# Displace water first. Keep the entrance capped until the room is finished.
fill ~3 ~-8 ~19 ~15 ~-3 ~29 minecraft:glass
fill ~7 ~-8 ~4 ~11 ~5 ~13 minecraft:glass
fill ~7 ~-8 ~14 ~11 ~2 ~19 minecraft:stone_bricks
fill ~7 ~-1 ~3 ~11 ~-1 ~3 minecraft:oak_planks
fill ~8 ~ ~4 ~10 ~ ~4 minecraft:gold_block
fill ~7 ~1 ~4 ~7 ~3 ~4 minecraft:sea_lantern
fill ~11 ~1 ~4 ~11 ~3 ~4 minecraft:sea_lantern
# Lit room and inner stairs. The room floor remains eight blocks down.
fill ~8 ~-8 ~20 ~10 ~-8 ~28 minecraft:smooth_stone
setblock ~9 ~-8 ~20 minecraft:sea_lantern
setblock ~6 ~-3 ~24 minecraft:sea_lantern
setblock ~12 ~-3 ~24 minecraft:sea_lantern
setblock ~9 ~-8 ~27 minecraft:sea_lantern
fill ~4 ~-7 ~20 ~14 ~-4 ~28 minecraft:air
fill ~8 ~-6 ~19 ~10 ~-4 ~19 minecraft:air
fill ~8 ~-5 ~18 ~10 ~-3 ~18 minecraft:air
fill ~8 ~-4 ~17 ~10 ~-2 ~17 minecraft:air
fill ~8 ~-3 ~16 ~10 ~-1 ~16 minecraft:air
fill ~8 ~-2 ~15 ~10 ~ ~15 minecraft:air
fill ~8 ~-1 ~14 ~10 ~1 ~14 minecraft:air
fill ~8 ~ ~13 ~10 ~2 ~13 minecraft:air
fill ~8 ~1 ~12 ~10 ~3 ~12 minecraft:air
# S-bend. The lowest ceiling leaves air only up to Y 0 at Z 7.
# Crossing the lit crest at Z 11 requires rising to Y 2.
fill ~8 ~1 ~11 ~10 ~1 ~11 minecraft:sea_lantern
fill ~8 ~2 ~11 ~10 ~4 ~11 minecraft:air
fill ~8 ~1 ~10 ~10 ~3 ~10 minecraft:air
fill ~8 ~ ~9 ~10 ~2 ~9 minecraft:air
fill ~8 ~-1 ~8 ~10 ~1 ~8 minecraft:air
fill ~8 ~-2 ~7 ~10 ~ ~7 minecraft:air
fill ~8 ~-1 ~6 ~10 ~1 ~6 minecraft:air
fill ~8 ~ ~5 ~10 ~2 ~5 minecraft:air
fill ~8 ~1 ~4 ~10 ~3 ~4 minecraft:air
say Instant Builds: underwater complete! Go south through the dip, up to the lights and down to the room.
