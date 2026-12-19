# Sky Circuit. Three rising runs above a one-deep, lined recovery pool.
fill ~3 ~ ~-5 ~35 ~11 ~41 minecraft:air
fill ~3 ~12 ~-5 ~35 ~23 ~41 minecraft:air
fill ~3 ~-2 ~-5 ~35 ~-1 ~41 minecraft:dark_prismarine
# Inset lights trace the three runs on the pool floor.
fill ~6 ~-2 ~5 ~26 ~-2 ~5 minecraft:sea_lantern
fill ~26 ~-2 ~6 ~26 ~-2 ~15 minecraft:sea_lantern
fill ~9 ~-2 ~15 ~25 ~-2 ~15 minecraft:sea_lantern
fill ~9 ~-2 ~16 ~9 ~-2 ~24 minecraft:sea_lantern
fill ~10 ~-2 ~24 ~27 ~-2 ~24 minecraft:sea_lantern
fill ~27 ~-2 ~25 ~27 ~-2 ~33 minecraft:sea_lantern
fill ~4 ~-1 ~-4 ~34 ~-1 ~40 minecraft:water

# 1. Emerald launch and broad timber steps. Close low crawl spaces.
fill ~3 ~-1 ~4 ~5 ~ ~6 minecraft:emerald_block
fill ~7 ~-1 ~4 ~8 ~ ~6 minecraft:oak_planks
fill ~10 ~-1 ~4 ~11 ~1 ~6 minecraft:oak_planks
fill ~13 ~-1 ~4 ~14 ~1 ~6 minecraft:oak_planks
fill ~16 ~2 ~4 ~17 ~2 ~6 minecraft:oak_planks

# 2. Narrowing prismarine ascent. Follow the lanterns around the bend.
fill ~19 ~3 ~4 ~20 ~3 ~6 minecraft:prismarine
fill ~22 ~4 ~5 ~23 ~4 ~6 minecraft:prismarine
fill ~25 ~4 ~4 ~27 ~4 ~6 minecraft:sea_lantern
fill ~25 ~5 ~8 ~26 ~5 ~9 minecraft:prismarine
fill ~25 ~6 ~11 ~26 ~6 ~12 minecraft:prismarine
fill ~25 ~6 ~14 ~27 ~6 ~16 minecraft:quartz_block
setblock ~26 ~6 ~15 minecraft:sea_lantern

# 3. Purple balance beams. Run back towards the start.
fill ~21 ~7 ~15 ~23 ~7 ~15 minecraft:purpur_block
fill ~17 ~8 ~15 ~19 ~8 ~15 minecraft:purpur_block
fill ~14 ~9 ~15 ~15 ~9 ~15 minecraft:purpur_block
fill ~11 ~9 ~15 ~12 ~9 ~15 minecraft:purpur_block
fill ~8 ~10 ~14 ~9 ~10 ~16 minecraft:sea_lantern

# 4. Ember bend. Decorative heat only, with a second white checkpoint.
fill ~8 ~10 ~18 ~9 ~10 ~19 minecraft:orange_terracotta
fill ~8 ~11 ~21 ~9 ~11 ~21 minecraft:shroomlight
fill ~8 ~11 ~23 ~10 ~11 ~25 minecraft:quartz_block
setblock ~9 ~11 ~24 minecraft:sea_lantern
fill ~12 ~12 ~24 ~13 ~12 ~25 minecraft:red_sandstone
fill ~15 ~13 ~24 ~16 ~13 ~25 minecraft:shroomlight
fill ~18 ~14 ~24 ~19 ~14 ~24 minecraft:orange_terracotta

# 5. One-block diamond ascent into the last lighted turn.
setblock ~21 ~15 ~24 minecraft:diamond_block
setblock ~23 ~16 ~24 minecraft:diamond_block
setblock ~25 ~16 ~24 minecraft:diamond_block
setblock ~27 ~17 ~24 minecraft:sea_lantern

# 6. Amethyst sky walk. A longer level leap before the gold arch.
setblock ~27 ~17 ~26 minecraft:amethyst_block
setblock ~27 ~17 ~29 minecraft:amethyst_block
setblock ~27 ~18 ~31 minecraft:amethyst_block
fill ~25 ~18 ~33 ~29 ~18 ~36 minecraft:gold_block
fill ~25 ~19 ~36 ~25 ~22 ~36 minecraft:gold_block
fill ~29 ~19 ~36 ~29 ~22 ~36 minecraft:gold_block
fill ~25 ~22 ~36 ~29 ~22 ~36 minecraft:glowstone
# Walk off the lit edge into open water above the glowing landing target.
fill ~29 ~18 ~34 ~29 ~18 ~35 minecraft:sea_lantern
fill ~30 ~-2 ~32 ~33 ~-2 ~37 minecraft:sea_lantern
fill ~31 ~-2 ~33 ~32 ~-2 ~36 minecraft:prismarine

# Wide solid stairs descend away from each checkpoint to a flush pool step.
fill ~28 ~-1 ~14 ~28 ~5 ~16 minecraft:quartz_block
fill ~29 ~-1 ~14 ~29 ~4 ~16 minecraft:quartz_block
fill ~30 ~-1 ~14 ~30 ~3 ~16 minecraft:quartz_block
fill ~31 ~-1 ~14 ~31 ~2 ~16 minecraft:quartz_block
fill ~32 ~-1 ~14 ~32 ~1 ~16 minecraft:quartz_block
fill ~33 ~-1 ~14 ~33 ~0 ~16 minecraft:quartz_block
fill ~34 ~-1 ~14 ~34 ~-1 ~16 minecraft:quartz_block
fill ~8 ~-1 ~26 ~10 ~10 ~26 minecraft:quartz_block
fill ~8 ~-1 ~27 ~10 ~9 ~27 minecraft:quartz_block
fill ~8 ~-1 ~28 ~10 ~8 ~28 minecraft:quartz_block
fill ~8 ~-1 ~29 ~10 ~7 ~29 minecraft:quartz_block
fill ~8 ~-1 ~30 ~10 ~6 ~30 minecraft:quartz_block
fill ~8 ~-1 ~31 ~10 ~5 ~31 minecraft:quartz_block
fill ~8 ~-1 ~32 ~10 ~4 ~32 minecraft:quartz_block
fill ~8 ~-1 ~33 ~10 ~3 ~33 minecraft:quartz_block
fill ~8 ~-1 ~34 ~10 ~2 ~34 minecraft:quartz_block
fill ~8 ~-1 ~35 ~10 ~1 ~35 minecraft:quartz_block
fill ~8 ~-1 ~36 ~10 ~0 ~36 minecraft:quartz_block
fill ~8 ~-1 ~37 ~10 ~-1 ~37 minecraft:quartz_block

# Independent grandstand on the left, with a glass front and side entry stairs.
fill ~12 ~-1 ~-4 ~20 ~4 ~-2 minecraft:stone_bricks
fill ~12 ~5 ~-2 ~20 ~5 ~-2 minecraft:glass
fill ~13 ~5 ~-4 ~20 ~5 ~-4 minecraft:glass
fill ~20 ~5 ~-3 ~20 ~5 ~-3 minecraft:glass
fill ~7 ~-1 ~-4 ~7 ~-1 ~-3 minecraft:stone_bricks
fill ~8 ~-1 ~-4 ~8 ~ ~-3 minecraft:stone_bricks
fill ~9 ~-1 ~-4 ~9 ~1 ~-3 minecraft:stone_bricks
fill ~10 ~-1 ~-4 ~10 ~2 ~-3 minecraft:stone_bricks
fill ~11 ~-1 ~-4 ~11 ~3 ~-3 minecraft:stone_bricks
say Squiggle Builds: parkour complete! Emerald to gold, 29 jumps. White stairs restart. Walk off the lit gold edge into water.
