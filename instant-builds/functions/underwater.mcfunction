# Stand on a flat seabed. Displace water before carving the room.
fill ~3 ~ ~3 ~15 ~4 ~13 minecraft:glass
fill ~3 ~-1 ~3 ~15 ~-1 ~13 minecraft:smooth_stone
# Lit north entrance and ceiling lights.
fill ~8 ~ ~3 ~8 ~2 ~3 minecraft:sea_lantern
fill ~10 ~ ~3 ~10 ~2 ~3 minecraft:sea_lantern
setblock ~6 ~4 ~6 minecraft:sea_lantern
setblock ~12 ~4 ~6 minecraft:sea_lantern
setblock ~6 ~4 ~10 minecraft:sea_lantern
setblock ~12 ~4 ~10 minecraft:sea_lantern
# Replace the two glass blocks directly, then clear the interior.
setblock ~9 ~ ~3 minecraft:wooden_door ["minecraft:cardinal_direction"="south","upper_block_bit"=false,"open_bit"=false,"door_hinge_bit"=false]
setblock ~9 ~1 ~3 minecraft:wooden_door ["minecraft:cardinal_direction"="south","upper_block_bit"=true,"open_bit"=false,"door_hinge_bit"=false]
fill ~4 ~ ~4 ~14 ~3 ~12 minecraft:air
say Instant Builds: underwater complete! Use the wooden door between the lights.
