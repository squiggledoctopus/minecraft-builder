# Lantern Cottage only. The village keeps the shared house as built.
# Stone threshold, gravel shoulders and a bench among the daisies.
fill ~6 ~-1 ~0 ~8 ~-1 ~1 minecraft:cobblestone
setblock ~6 ~-1 ~0 minecraft:andesite
setblock ~7 ~-1 ~1 minecraft:stone_bricks
setblock ~8 ~-1 ~1 minecraft:andesite
fill ~2 ~0 ~3 ~3 ~0 ~3 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
structure load squiggle:pot_cornflower ~4 ~1 ~3
setblock ~2 ~1 ~1 minecraft:oxeye_daisy
setblock ~3 ~1 ~1 minecraft:cornflower
setblock ~4 ~0 ~1 minecraft:poppy
setblock ~6 ~2 ~3 minecraft:lantern ["hanging"=true]
setblock ~8 ~2 ~3 minecraft:lantern ["hanging"=true]
fill ~5 ~3 ~1 ~9 ~3 ~1 minecraft:spruce_slab
# Irrigated kitchen garden. The raised trough is sealed before planting.
fill ~10 ~0 ~1 ~12 ~0 ~1 minecraft:spruce_planks
fill ~10 ~0 ~2 ~12 ~0 ~3 minecraft:farmland ["moisturized_amount"=7]
setblock ~11 ~0 ~2 minecraft:water
setblock ~12 ~1 ~1 minecraft:lantern
structure load squiggle:pot_poppy ~10 ~1 ~1
setblock ~10 ~1 ~2 minecraft:carrots
setblock ~12 ~1 ~2 minecraft:carrots
fill ~10 ~1 ~3 ~12 ~1 ~3 minecraft:wheat
# Paired shutters, herb boxes and a projecting timber gable.
fill ~2 ~4 ~4 ~2 ~5 ~4 minecraft:spruce_planks
fill ~4 ~4 ~4 ~4 ~5 ~4 minecraft:spruce_planks
fill ~10 ~4 ~4 ~10 ~5 ~4 minecraft:spruce_planks
fill ~12 ~4 ~4 ~12 ~5 ~4 minecraft:spruce_planks
structure load squiggle:pot_poppy ~3 ~4 ~4
structure load squiggle:pot_cornflower ~11 ~4 ~4
fill ~5 ~7 ~4 ~9 ~7 ~4 minecraft:oak_log ["pillar_axis"="x"]
fill ~5 ~8 ~4 ~5 ~10 ~4 minecraft:spruce_log
fill ~9 ~8 ~4 ~9 ~10 ~4 minecraft:spruce_log
fill ~6 ~10 ~4 ~8 ~10 ~4 minecraft:oak_log ["pillar_axis"="x"]
fill ~7 ~11 ~4 ~7 ~12 ~4 minecraft:spruce_log
setblock ~7 ~6 ~4 minecraft:lantern ["hanging"=true]
fill ~0 ~6 ~5 ~0 ~6 ~15 minecraft:spruce_slab
fill ~14 ~6 ~5 ~14 ~6 ~15 minecraft:spruce_slab
fill ~0 ~6 ~5 ~1 ~6 ~5 minecraft:oak_log ["pillar_axis"="x"]
fill ~13 ~6 ~5 ~14 ~6 ~5 minecraft:oak_log ["pillar_axis"="x"]
fill ~0 ~6 ~10 ~1 ~6 ~10 minecraft:oak_log ["pillar_axis"="x"]
fill ~13 ~6 ~10 ~14 ~6 ~10 minecraft:oak_log ["pillar_axis"="x"]
fill ~0 ~6 ~15 ~1 ~6 ~15 minecraft:oak_log ["pillar_axis"="x"]
fill ~13 ~6 ~15 ~14 ~6 ~15 minecraft:oak_log ["pillar_axis"="x"]
# Brick firebox, iron screen and stone mantel. A separate flue gives a smoke plume.
fill ~3 ~0 ~13 ~5 ~2 ~14 minecraft:brick_block
fill ~4 ~0 ~13 ~4 ~1 ~13 minecraft:air
setblock ~4 ~-1 ~13 minecraft:stone_bricks
setblock ~4 ~0 ~13 minecraft:campfire
fill ~4 ~0 ~12 ~4 ~1 ~12 minecraft:iron_bars
fill ~3 ~2 ~12 ~5 ~2 ~12 minecraft:stone_bricks
setblock ~3 ~1 ~12 minecraft:lantern
fill ~3 ~13 ~13 ~5 ~13 ~13 minecraft:stone_bricks
setblock ~4 ~14 ~13 minecraft:campfire
setblock ~4 ~15 ~13 minecraft:stone_brick_slab
# Kitchen counter wraps around the window. Keep the lid of the chest free.
setblock ~2 ~0 ~12 minecraft:furnace ["minecraft:cardinal_direction"="north"]
setblock ~2 ~0 ~10 minecraft:smoker ["minecraft:cardinal_direction"="east"]
setblock ~2 ~0 ~9 minecraft:barrel
structure load squiggle:pot_cornflower ~2 ~1 ~9
setblock ~2 ~1 ~7 minecraft:bookshelf
fill ~2 ~3 ~8 ~9 ~3 ~8 minecraft:oak_log ["pillar_axis"="x"]
fill ~2 ~3 ~13 ~12 ~3 ~13 minecraft:oak_log ["pillar_axis"="x"]
setblock ~6 ~2 ~8 minecraft:lantern ["hanging"=true]
setblock ~7 ~2 ~13 minecraft:lantern ["hanging"=true]
# Fireside settle and woven rug. Leave a clear centre aisle and work strip.
fill ~3 ~0 ~8 ~5 ~0 ~10 minecraft:red_carpet
fill ~4 ~0 ~8 ~4 ~0 ~10 minecraft:orange_carpet
setblock ~4 ~0 ~9 minecraft:yellow_carpet
setblock ~3 ~0 ~7 minecraft:bookshelf
structure load squiggle:pot_poppy ~3 ~1 ~7
setblock ~6 ~0 ~7 minecraft:spruce_slab
# Dining nook under the rear windows beside the stair.
fill ~9 ~0 ~13 ~10 ~0 ~13 minecraft:oak_planks
fill ~9 ~1 ~13 ~10 ~1 ~13 minecraft:white_carpet
fill ~9 ~0 ~14 ~10 ~0 ~14 minecraft:spruce_stairs ["weirdo_direction"=2,"upside_down_bit"=false]
setblock ~11 ~0 ~13 minecraft:spruce_stairs ["weirdo_direction"=0,"upside_down_bit"=false]
setblock ~9 ~2 ~13 minecraft:lantern ["hanging"=true]
setblock ~12 ~0 ~14 minecraft:barrel
structure load squiggle:pot_poppy ~12 ~1 ~14
fill ~9 ~0 ~10 ~9 ~0 ~11 minecraft:bookshelf
# Loft trusses and suspended lighting clear of the stair opening.
fill ~2 ~7 ~7 ~12 ~7 ~7 minecraft:oak_log ["pillar_axis"="x"]
fill ~2 ~7 ~12 ~12 ~7 ~12 minecraft:oak_log ["pillar_axis"="x"]
fill ~7 ~8 ~7 ~7 ~12 ~7 minecraft:spruce_log
fill ~7 ~8 ~12 ~7 ~12 ~12 minecraft:spruce_log
setblock ~7 ~6 ~7 minecraft:lantern ["hanging"=true]
setblock ~10 ~6 ~12 minecraft:lantern ["hanging"=true]
setblock ~5 ~6 ~12 minecraft:lantern ["hanging"=true]
# Headboard, bedside storage and a rug at the foot of the beds.
fill ~4 ~4 ~5 ~5 ~5 ~5 minecraft:spruce_planks
fill ~3 ~6 ~5 ~6 ~6 ~5 minecraft:bookshelf
setblock ~6 ~4 ~6 minecraft:barrel
fill ~3 ~4 ~8 ~6 ~4 ~9 minecraft:red_carpet
fill ~4 ~4 ~9 ~5 ~4 ~9 minecraft:orange_carpet
fill ~2 ~4 ~10 ~2 ~5 ~10 minecraft:bookshelf
setblock ~3 ~4 ~11 minecraft:spruce_stairs ["weirdo_direction"=1,"upside_down_bit"=false]
setblock ~3 ~4 ~12 minecraft:spruce_slab
# Writing desk, wardrobe and a reading chair by the landing.
fill ~6 ~4 ~14 ~7 ~4 ~14 minecraft:spruce_planks
structure load squiggle:pot_cornflower ~6 ~5 ~14
setblock ~7 ~5 ~14 minecraft:bookshelf
setblock ~7 ~4 ~13 minecraft:spruce_stairs ["weirdo_direction"=3,"upside_down_bit"=false]
fill ~12 ~4 ~13 ~12 ~5 ~14 minecraft:barrel
structure load squiggle:pot_poppy ~12 ~6 ~14
# Framed sunset over the hills, inset in the rear gable above the desk.
fill ~5 ~7 ~14 ~9 ~10 ~14 minecraft:dark_oak_planks
fill ~6 ~8 ~14 ~8 ~9 ~14 minecraft:orange_terracotta
setblock ~7 ~9 ~14 minecraft:ochre_froglight
setblock ~6 ~8 ~14 minecraft:green_terracotta
setblock ~8 ~8 ~14 minecraft:green_terracotta
