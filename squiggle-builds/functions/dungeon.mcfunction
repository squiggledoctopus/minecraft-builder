# Solid shell, then carve four halls and narrow links.
fill ~3 ~-1 ~3 ~23 ~4 ~23 minecraft:stone_bricks
fill ~4 ~ ~4 ~10 ~3 ~10 minecraft:air
fill ~16 ~ ~4 ~22 ~3 ~10 minecraft:air
fill ~16 ~ ~16 ~22 ~3 ~22 minecraft:air
fill ~4 ~ ~16 ~10 ~3 ~22 minecraft:air
fill ~7 ~ ~3 ~7 ~2 ~3 minecraft:air
fill ~11 ~ ~7 ~15 ~2 ~7 minecraft:air
fill ~19 ~ ~11 ~19 ~2 ~15 minecraft:air
fill ~11 ~ ~19 ~15 ~2 ~19 minecraft:air
fill ~7 ~ ~23 ~7 ~2 ~23 minecraft:air
# A dogleg behind the east hall's pillar hides the treasure room.
fill ~12 ~ ~11 ~14 ~2 ~15 minecraft:air
fill ~14 ~ ~9 ~16 ~1 ~9 minecraft:air
fill ~14 ~ ~10 ~14 ~1 ~10 minecraft:air
fill ~17 ~ ~8 ~17 ~3 ~10 minecraft:stone_bricks
setblock ~12 ~ ~14 minecraft:chest
setblock ~13 ~3 ~13 minecraft:sea_lantern
setblock ~7 ~4 ~7 minecraft:sea_lantern
setblock ~19 ~4 ~7 minecraft:sea_lantern
setblock ~19 ~4 ~19 minecraft:sea_lantern
setblock ~7 ~4 ~19 minecraft:sea_lantern
setblock ~13 ~3 ~7 minecraft:sea_lantern
setblock ~19 ~3 ~13 minecraft:sea_lantern
setblock ~13 ~3 ~19 minecraft:sea_lantern
say Squiggle Builds: dungeon complete! Look for a secret passage.
