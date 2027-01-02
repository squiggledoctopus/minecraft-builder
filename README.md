# Minecraft Builder

[Open Minecraft Builder](https://squiggledoctopus.github.io/minecraft-builder/) · [Download Squiggle Builds](https://squiggledoctopus.github.io/minecraft-builder/downloads/SquiggleBuilds.mcpack) · [Architecture](ARCHITECTURE.md) · [Build and test](DEVELOPMENT.md)

Choose **Squiggle Builds** for 16 ready-made structures in Minecraft Bedrock, or use the [Command Generator](#command-generator) in your browser for custom fills. The generator works without installing the pack. Both tools are unofficial SquiggleDoctopus projects, unaffiliated with Mojang or Microsoft.

## Squiggle Builds 1.1.0

Requires Minecraft Bedrock 26.10 or later for the whole pack. Leave experiments off.
You can install on Android and Fire tablets. On PS5, join a Realm with the pack enabled and operator permissions. Consoles cannot import the pack directly. Windows and iOS are unverified.

### Before installing

Back up your worlds. **Updating from Squiggle Builds 1.0?** Try the import on a copy of your world first. Import the new file without removing the old pack. Existing worlds may keep using 1.0.3. In each world you want to update, open **Behaviour Packs → My Packs**, activate **Squiggle Builds 1.1.0** and check `/function help` in chat. Both versions may appear in the list. Existing structures keep their original designs. Try the new commands away from anything you want to keep.

If you have an older development pack, avoid duplicate
commands by deactivating Instant Builds or PaulCraft in each world’s
**Behaviour Packs**, then remove those packs under **Settings → Storage → Behaviour Packs**.
Removing a pack leaves existing structures in place.

### Install

1. Open the downloaded `.mcpack` with Minecraft Bedrock and wait for the import result.
2. Create a disposable Creative world. In its settings, open **Behaviour Packs → My Packs**, select **Squiggle Builds 1.1.0** and activate it. Check the active packs before entering the world.
3. Enable cheats in your Creative world and make sure you have command permissions. Cheats may disable achievements.
4. Type `/function help` in player chat, then try `/function castle` in a clear area. Commands can overwrite builds, clear terrain and leave partial structures if they fail.

Check that help shows the version you activated and all 16 builds. If you see an older version, check which packs are active in that world.

For Atlantis, swim at the surface of deep, open water. For a bridge, stand on the bank and face across.

### Placement

You can run all 16 build commands in the Overworld, Nether or End. Stay there until construction finishes. **Beds explode when used in the Nether or the End.** For daylight gates and beacons, choose an open site in the Overworld. Check water landings and bubble lifts before using them.

**Stand, face, build.** In player chat, run a function while facing the site.
The nearest cardinal direction wins, even when looking up or down. Exact SE
and SW ties go south, NE goes east and NW goes west. This applies only to
Squiggle Builds. The browser generator still uses world axes.

For The King’s Crossing, stand on the last solid block of the bank and face across. Use level banks with a firm riverbed no more than five blocks below your feet at the piers (8 and 18 blocks ahead).
The deck starts on the next block at ground level (Y −1), centred on your
path. It extends 25 blocks with fixed supports. Check the span and headroom.
The bunker path also starts one block ahead. All other builds start three blocks ahead.

**Builds overwrite blocks.** Use level, clear terrain. Check overhead and
underground, especially for the bunker. Avoid other players, falling blocks
and fluids except under the bridge or around Atlantis. The maze checks for bedrock. Other obstacles can be overwritten. Stay within world height limits. Check the finished build before using lifts, pools or high walkways. A completion message cannot guarantee every block was placed.

Inclusive offsets from your feet after snapping. Across is negative to your
left and positive to your right. Y is vertical. Bounds include air and supports.
Your starting column is never targeted.

| Command | Width × height × depth | Across | Y | Ahead |
| --- | --- | --- | --- | --- |
| `/function castle` | 61 × 49 × 87 | −30…30 | −4…44 | 3…89 |
| `/function maze` | 81 × 19 × 81 | −40…40 | −2…16 | 3…83 |
| `/function pyramid` | 61 × 39 × 61 | −30…30 | −1…37 | 3…63 |
| `/function bunker` | 37 × 11 × 40 | −18…18 | normally −8…2 | 1…40 |
| `/function bridge` | 7 × 15 × 25 | −3…3 | −5…9 | 1…25 |
| `/function skyscraper` | 21 × 59 × 21 | −10…10 | −3…55 | 3…23 |
| `/function parkour` | 71 × 59 × 100 | −35…35 | −3…55 | 3…102 |
| `/function dungeon` | 49 × 51 × 98 | −24…24 | −41…9 or −1…49 raised | 3…100 |
| `/function atlantis` | 57 × 24 × 58 | −28…28 | −17…6 from surface or −3…20 on land | 3…60 |
| `/function treehouse` | 57 × 51 × 57 | −28…28 | −2…48 | 3…59 |
| `/function rollercoaster` | 97 × 67 × 103 | −48…48 | −1…65 | 3…105 |
| `/function ufo` | 65 × 127 × 83 | −32…32 | −2…124 or −2…72 | 3…85 |
| `/function volcano` | 81 × 51 × 81 | −40…40 | −1…49 | 3…83 |
| `/function arena` | 85 × 28 × 69 | −42…42 | −1…26 | 3…71 |
| `/function house` | 33 × 26 × 40 | −16…16 | −3…22 | 3…42 |
| `/function village` | 87 × 42 × 88 | −43…43 | −2…39 | 3…90 |

Most builds are centred.
Parkour, castle, village, rollercoaster, UFO, volcano, arena, Atlantis, bunker, dungeon, maze, pyramid and treehouse use temporary chunk loading. Keep everyone clear until the completion message. For the other builds, keep the whole site loaded yourself. See [construction and diagnostics](DEVELOPMENT.md#construction-and-diagnostics) for loading limits.

<details>
<summary>Build guides and puzzle hints (spoilers)</summary>

### The Sky Serpent · `/function rollercoaster`

Flip the station lever to board. Stay seated until the cart stops back at the station.

### The Fallen Star · `/function ufo`

Choose clear land. The build replaces the entire marked area, including the sky above it. Look for a breach in the wreck.

### The Sleeping Giant · `/function volcano`

Leave room for a mountain. Follow the lanterns into an abandoned mine
and discover what stirs beneath the crater. Leave the lava channels intact.

### Grand Colosseum · `/function arena`

Face a clear site with 85 blocks across and room through block 71 ahead.
The oval starts three blocks ahead. Construction clears the full rectangle
above ground and lays a level base one block below your feet. Uneven edges
may overhang slopes. The raised sand keeps the hypogeum above bedrock even
on shallow flat worlds.

Take the stairs inside either main arch to the stands. Four aisles lead down to the sand. The royal box
overlooks the winners’ podium. Follow the red paving beneath the stands to
the cells and workstations. Side passages lead out to the concourse and
the two opposing stair tunnels. Tap the wooden gates from either side.
Bring your own competitors and equipment. Normal spawning rules apply.

### The Descent · Prison of the Forgotten King · `/function dungeon`

Face a dry site and leave 24 blocks on each side, 3–100 ahead.
Construction can overwrite this area. Normally the ruin replaces the ground
layer and extends 40 more layers down. Allow ten blocks above ground. With
fewer than 41 replaceable layers above the world bottom, the fortress rises
from the block underfoot. A long stair leads up to the ruin. Leave 50 blocks
above ground and avoid water or falling terrain around the approach.

Follow the blue lights into the spiral. Search the guardroom for supplies
and check the backs of the open cells. Beyond the prison, violet stone leads
to the altar. Throw its lever, cross under the three heads and enter the
throne room. The lever on gilded blackstone calls the King. You can always
retreat through the low arch. Look behind the pillars for a pale lever and
a hidden stair to the ruined tower. The fight is optional.

Peaceful keeps the cells and throne quiet. Inspect the treasury through the
window behind the throne. In Creative you can explore freely or challenge
the King with hostiles enabled. The vault opens on his death. If he disappears,
return to the loaded throne room and try the gilded lever again.

### Atlantis · The Forgotten City · `/function atlantis`

For the best views, swim at the surface in deep, open ocean away from shore. Facing water from dry land uses the land layout. The dock starts three
blocks ahead. Climb the front ladders and step into the blue-marked shaft
for a water landing. Return on green once you see bubbles. The middle
ladder works both ways. Explore the residences, workshop, greenhouse and
observation lounge. Look beyond the bookshelves for older stonework.

For an ocean swim, dive through the lit floor pool behind the green lift.
Follow the lights under the glass into the conduit garden. Return the same
way. Check for Conduit Power before staying underwater. Avoid freezing water.

The dock sits one block above the top water block in your column when
swimming or hovering up to three blocks above water. The habitat floor
is 16 blocks below the dock. Shallow lakes can leave windows and the swim
exit buried. On land the floor replaces the block underfoot. Near the world
bottom the floor rises to leave the bottom layer intact. Short piers can
hang above deep or uneven ground. Only the local chambers, connections and
outpost replace terrain within the bounds above.

### The Living Labyrinth · `/function maze`

Face a flat, dry site under open sky. Allow 40 blocks each side,
3–83 ahead, 17 blocks above the ground and two ground layers that can be
replaced. Keep players outside until the completion message. Leave space
between adventures. If loading capacity is busy, try again later.

Follow the lanterns to the fountain. Rest, gather supplies and head through
the four gateways. Light the emerald, amethyst, diamond and gold seals in
any order. Look for matching lights back at the sanctuary. Watch for gold
shortcuts by day and amethyst by night. When the wall drops, walk up the
steps to cross. There’s always another way around and the entrance stays open.
After lighting all four seals, climb the final staircase for a victory
celebration. Build on a fresh site to try another layout. Building over an old maze
replaces its progress.

### The Last Bunker · `/function bunker`

Face the site and allow 18 blocks each side and 40 ahead. Keep players
clear until construction finishes. Follow the lanterns and use the lever
on the gold doorframe. The lamp lights when the iron door opens. Use the same
lever from inside to close it. The single entrance serves the command desk, workshop,
four beds, kitchen, irrigated farm and generator.

The floor sits eight blocks below your feet, raised near the world bottom
or lowered near the ceiling to fit the build. The staircase shortens on
shallow worlds. Stepped turf covers the walls and roof even on exposed sites.

**Choose somewhere expendable.** There is no terrain survey. Trees, ores,
containers, builds and bedrock above the lowest world layer may be replaced.
Water can flood the entrance. Extreme sites can leave the hill suspended
or the path difficult to reach.

### The Lost Pyramid · `/function pyramid`

Choose a large, flat, dry site with open sky. Allow 30
blocks on either side, 3–63 ahead and 38 clear above the surface. The build
replaces one ground layer and clears the whole rectangle, including the
forecourt. Stand outside the site while the pack loads it automatically.
Enter between the guardians. Leave room between separate builds.

### The Lost Canopy · `/function treehouse`

Choose a flat, dry, frost-free site. Leave 28 blocks on each
side, 3–59 ahead, 49 blocks of clear height and two ground layers to spare.
The pack loads the site automatically. Stay outside until construction ends.

Follow the lanterns between the roots to the hidden workshop. Enter the
glass lift at the emerald tile once you see bubbles. Face back towards the
entrance and move out at a lit opening. Each stop leads to a different
home or the open lookout. Use the enclosed stairs at the back for a dry
route both ways. Cross the hanging bridges to find beds, books, storage
and crafting tables. Look for the waterfall beside the deck at sunset.

### Squiggle Tower · `/function skyscraper`

Face a flat, dry site in a non-freezing area. Allow **21 × 21 blocks**, ten to
either side and 3–23 ahead. The tower clears **56 layers** from foot level
through the illuminated crown and replaces up to three ground layers for
the lift. It overwrites blocks without checking the terrain.

Follow the gold floor markers to the two-wide wooden stairs. Turn at the
glass landing, then cross back to the next gold marker. The nine levels are
reception, offices, conference suite, reading lounge, café, garden gallery,
apartment, penthouse and the roof deck. Enjoy the shallow 5 × 4 rooftop pool
and the view through the glass rail. Use the same stairs to return.

**Express lift.** Look for emerald steps and two
lights beside the glass column in the lobby. The steps lead down to a pair
of wall signs intended to keep water in the shaft. Check for rising bubbles
and leaks before entering. Walk through the signs into the column, then
turn back towards the emerald tile to step out on the roof. There are no
intermediate stops. If the water is still, frozen or leaking, stay out and
use the stairs.

### Crownwater Castle · `/function castle`

Choose dry, level ground with 30 blocks free either side and a clear view ahead.
The castle replaces four ground layers and clears 45 above ground across
61 × 87 blocks, starting three blocks ahead. Keep everyone outside until it finishes.
Use a backup. Steep banks, overhangs and existing mobs can compromise the defences.

Cross the causeway and tap a dark oak gate under the crown. Close it behind
you from inside. There are no pressure plates. The walls deter walking mobs,
but cannot stop explosions, flying or teleporting enemies.

Find gear in the front towers and beds at the rear. Take either side stair
to the battlements, then climb the tower ladders. Supplies are placed once.
Follow the red runner past the fountain to the throne.

### Lantern Cottage · `/function house`

Use level, dry land with 23 clear blocks above ground for the cottage. Its stone foundations reach three layers down.
Builds overwrite terrain and existing structures without checking for obstacles.

Rest by the fire, browse the upstairs library or step onto a balcony above the garden. Take the indoor staircase to the canopy beds or climb the outside steps to the terrace.

### Lantern Hollow · `/function village`

Choose a broad, dry, level site. The town replaces two ground layers and needs 40 clear blocks above ground. Keep everyone outside the site until the welcome message.

Browse the market stalls, stay at the inn or climb the clock tower for a view over the rooftops.

### Sky Trials · `/function parkour`

Face a broad, dry, level site in the Overworld. Allow 35 blocks either side,
from 3 to 102 ahead. The build replaces three ground layers and clears 56
above ground. Avoid freezing biomes, overhangs and nearby fluids. Back up
first and keep everyone clear until construction finishes. Check the pool for ice or missing water before jumping.

Follow green to the starting island. Turn at each emerald island to keep
the mountain on your right as you climb 36 blocks in 48 jumps. Aim for the
lit edges and slow down on the ice. Sprint across the three-block gaps in
Inferno and on both final jumps into the temple. Follow cyan around the lake
to watch from the open decks.

Walk over the wooden plates on the green route to join. If you land in
the lake, you’ll automatically return to the start facing the next jump.
Flip a blue switch on a floating island to return there instead.
Only your last save counts. Saves are personal and reset when the world
reloads, the course is rebuilt or you claim victory.

At the temple, flip the victory lever for fireworks. Follow the gold path
behind it and dive straight off the end into the lake for a swim.
Victory stops automatic recovery immediately. Death also stops automatic recovery
but keeps your save for this session. Cross the start plates to join again.
Your normal Survival respawn point stays unchanged.

</details>

## Command Generator

Open the [generator](https://squiggledoctopus.github.io/minecraft-builder/#builder) or open `index.html` locally.

Try a separate Creative world or a backup. Commands need cheats and appropriate permissions. Enabling cheats may disable achievements. Fills can overwrite builds, excavate terrain or clear a house interior.

Check the area, follow the standing instructions and paste each command separately into Bedrock chat in order. Stay still between commands. If clipboard access fails, copy the selected text manually.

### Limits

- Coordinates are relative to the player. Width extends east, length south and height up regardless of facing. Holes extend down.
- Each fill is limited to 32,768 blocks including hollow interiors. The count describes the first fill region, not materials consumed. There is no splitting or terrain detection. World height, loaded chunks and game settings can further restrict commands.
- Houses require at least 4 × 4 × 4 blocks. The second fill opens a doorway. No door item, windows or furnishings are added.
- [Bedrock fill reference](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/fill?view=minecraft-bedrock-stable) and [Mojang block IDs](https://github.com/Mojang/bedrock-samples/blob/main/metadata/vanilladata_modules/mojang-blocks.json). Command execution and placement have not been tested in-game.
