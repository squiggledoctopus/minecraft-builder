# Minecraft Builder

[Open Minecraft Builder](https://squiggledoctopus.github.io/minecraft-builder/) or open `index.html` locally. The entire unofficial SquiggleDoctopus tool runs in the browser without dependencies or a Minecraft connection. It is not affiliated with Mojang or Microsoft.


## Command Generator · custom fills

Try a separate Creative world or a backup. Commands need cheats and appropriate permissions. Enabling cheats may disable achievements. Fills can overwrite builds, excavate terrain or clear a house interior.

Check the area, follow the standing instructions and paste each command separately into Bedrock chat in order. Stay still between commands. If clipboard access fails, copy the selected text manually.

## Limits

- Coordinates are relative to the player. Width extends east, length south and height up regardless of facing. Holes extend down.
- Each fill is limited to 32,768 blocks including hollow interiors. The count describes the first fill region, not materials consumed. There is no splitting or terrain detection. World height, loaded chunks and game settings can further restrict commands.
- Houses require at least 4 × 4 × 4 blocks. The second fill opens a doorway. No door item, windows or furnishings are added.
- [Bedrock fill reference](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/fill?view=minecraft-bedrock-stable) and [Mojang block IDs](https://github.com/Mojang/bedrock-samples/blob/main/metadata/vanilladata_modules/mojang-blocks.json). Command execution and placement have not been tested in-game.

## Browser checks

Serve with `python3 -m http.server 8111 --bind 127.0.0.1`. Generate each default and compare the numbered commands with [issue #1](https://github.com/squiggledoctopus/minecraft-builder/issues/1). At 320 px wide check for horizontal scrolling and try each Copy button with clipboard access allowed and blocked.

Set platform length to 1. Widths 1 and 32768 should work. Blank, negative, zero, fractional, unsafe or larger widths should produce no commands. Changing any input should clear previous commands. Check that a house dimension of 3 fails and that Hole hides the material picker.

## Automated browser tests

GitHub Actions runs the Chromium tests on every push and pull request. You can also run Browser tests manually from the Actions tab.

Run these commands from the repository root in a Python virtual environment.

```sh
python -m pip install playwright
python -m playwright install chromium
python -m unittest discover -s tests -v
```

Playwright serves the local HTML and gallery images through offline request handlers. To use an existing Chromium installation, skip the browser installation and set `CHROMIUM_PATH` to its executable path.

## Squiggle Builds 1.0.3

Instant structures for Minecraft Bedrock. Requires Bedrock 26.10 or later. Leave experiments off.

[Download Squiggle Builds](https://squiggledoctopus.github.io/minecraft-builder/downloads/SquiggleBuilds.mcpack)
by SquiggleDoctopus. For review before deployment, use
[the pack in this branch](downloads/SquiggleBuilds.mcpack).

### Compatibility

The minimum rises from 1.20.10 to 26.10 for the whole pack. Bedrock loads the script
module at activation, even for the nine builds that still use plain functions.
The browser generator works independently. Previous packs were played on Android
and Fire tablets, and on PS5 through a Realm with the pack enabled and operator permissions.
Repeat these checks with this integrated pack. Consoles cannot import the pack directly. Bedrock on Windows and iOS may also work.

### Before installing

Back up your worlds. If you have an older development pack, avoid duplicate
commands by deactivating Instant Builds or PaulCraft in each world’s
**Behaviour Packs**, then remove those packs under **Settings → Storage → Behaviour Packs**.
Removing a pack leaves existing structures in place.

### Install

1. Open the downloaded `.mcpack` with Minecraft Bedrock and wait for the import result.
2. Create a disposable Creative world. In its settings, open **Behaviour Packs → My Packs**, select **Squiggle Builds 1.0.3** and activate it. Check the active packs before entering the world.
3. Enable cheats in your Creative world and make sure you have command permissions. Cheats may disable achievements.
4. Type `/function help` in player chat, then try one command from the table in a clear area. Commands can overwrite builds, clear terrain and leave partial structures if they fail.

Check that help shows **Squiggle Builds 1.0.3** and all 13 builds.

### Placement

**Stand, face, build.** In player chat, run a function while facing the site.
The nearest cardinal direction wins, even when looking up or down. Exact SE
and SW ties go south, NE goes east and NW goes west. This applies only to
Squiggle Builds. The browser generator still uses world axes.

For a bridge, stand on the last solid block of the bank and face across.
The deck starts on the next block at ground level (Y −1), centred on your
path. It extends 25 blocks with fixed supports. Check the span and headroom.
The bunker path also starts one block ahead. All other builds leave two untouched rows ahead. Walk straight towards the
entrance, steps or start pad.
The village starts at the cross street with paths on either side of the well.

**Builds overwrite blocks.** Use level, clear terrain. Check overhead and
underground, especially for the bunker. Avoid other players, falling blocks
and fluids except under the bridge or around Atlantis. The maze checks for bedrock. Other obstacles can be overwritten. Keep the whole site loaded and within world height limits. A completion
message does not guarantee every command succeeded.

Inclusive offsets from your feet after snapping. Across is negative to your
left and positive to your right. Y is vertical. Bounds include air and supports.
Your starting column is never targeted.

| Command | Width × height × depth | Across | Y | Ahead |
| --- | --- | --- | --- | --- |
| `/function castle` | 39 × 25 × 39 | −19…19 | −1…23 | 3…41 |
| `/function maze` | 81 × 19 × 81 | −40…40 | −2…16 | 3…83 |
| `/function pyramid` | 61 × 39 × 61 | −30…30 | −1…37 | 3…63 |
| `/function bunker` | 37 × 11 × 40 | −18…18 | normally −8…2 | 1…40 |
| `/function bridge` | 5 × 7 × 25 | −2…2 | −5…1 | 1…25 |
| `/function skyscraper` | 21 × 59 × 21 | −10…10 | −3…55 | 3…23 |
| `/function parkour` | 47 × 26 × 33 | −10…36 | −2…23 | 3…35 |
| `/function dungeon` | 49 × 51 × 98 | −24…24 | −41…9 or −1…49 raised | 3…100 |
| `/function atlantis` | 57 × 24 × 58 | −28…28 | −17…6 from surface or −3…20 on land | 3…60 |
| `/function treehouse` | 57 × 51 × 57 | −28…28 | −2…48 | 3…59 |
| `/function arena` | 85 × 28 × 69 | −42…42 | −1…26 | 3…71 |
| `/function house` | 15 × 17 × 17 | −7…7 | −1…15 | 3…19 |
| `/function village` | 41 × 18 × 38 | −20…20 | −2…15 | 3…40 |

The packager expands each template into four sets of relative coordinates.
For plain builds, Bedrock [execute conditions](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/execute?view=minecraft-bedrock-stable)
check the invoking player (`@s`) using [yaw selectors](https://learn.microsoft.com/en-us/minecraft/creator/documents/targetselectors?view=minecraft-bedrock-stable)
(`rym` and `ry`). The pyramid, maze, Atlantis, dungeon, arena, treehouse and bunker capture the same heading in JavaScript.
Direct command-block and server console calls have no player and cannot build.
Use player chat. The packager rotates Bedrock stair slopes
(`weirdo_direction`) and chest and furnace fronts (`minecraft:cardinal_direction`).
Posts stay vertical. See the [Bedrock state syntax](https://wiki.bedrock.dev/commands/block-states)
and [Mojang block properties](https://github.com/Mojang/bedrock-samples/blob/main/metadata/vanilladata_modules/mojang-blocks.json).

### Grand Colosseum · `/function arena`

Face a clear site with 85 blocks across and room through block 71 ahead.
The oval starts three blocks ahead. Construction clears the full rectangle
above ground and lays a level base one block below your feet. Uneven edges
may overhang slopes. The raised sand keeps the hypogeum above bedrock even
on shallow flat worlds.

Take the stairs just inside either main arch to the stands. The royal box
overlooks the winners’ podium. Follow the red paving beneath the stands to
the cells and workstations. Side passages lead out to the concourse and
the two opposing stair tunnels. Tap the wooden gates from either side.
Bring your own competitors and equipment. Normal spawning rules apply.

### The Descent · Prison of the Forgotten King · `/function dungeon`

Face a dry Overworld site and leave 24 blocks on each side, 3–100 ahead.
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

Face a flat, dry Overworld site under open sky. Allow 40 blocks each side,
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
beside the iron door. The single entrance serves the command desk, workshop,
four beds, kitchen, irrigated farm and generator.

The floor sits eight blocks below your feet, raised near the world bottom
or lowered near the ceiling to fit the build. The staircase shortens on
shallow worlds. Stepped turf covers the walls and roof even on exposed sites.

**Choose somewhere expendable.** There is no terrain survey. Trees, ores,
containers, builds and bedrock above the lowest world layer may be replaced.
Water can flood the entrance. Extreme sites can leave the hill suspended
or the path difficult to reach.

### The Lost Pyramid · `/function pyramid`

Choose a large, flat, dry site in the Overworld with open sky. Allow 30
blocks on either side, 3–63 ahead and 38 clear above the surface. The build
replaces one ground layer and clears the whole rectangle, including the
forecourt. Stand outside the site while the pack loads it automatically.
Enter between the guardians. Leave room between separate builds.

### Sleeping in the Overworld

The cottage, village homes, tower apartments, bunker and canopy homes
use paired red beds loaded together from a 2 × 1 × 2 structure for each heading.

### The Lost Canopy · `/function treehouse`

Choose a flat, dry, frost-free Overworld site. Leave 28 blocks on each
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

Face a level, dry site with 19 blocks free on each side of your centreline.
The fortress spans 39 × 39, starting three blocks ahead. It replaces one
ground layer and clears 24 layers above it. Keep the entire footprint loaded.
Check the fountain basin after building, especially if a command failed.

Walk under the raised iron gate and follow either side of the fountain to
the red runner and throne. Look under the walls for lit passages to the four
ground-floor workshops. The two broad courtyard stairways take you to the
crenellated wall walk. Follow it through the gatehouse and all four lookouts.
Blue wool and gold form the heraldry. The iron gate is decorative.

### Lantern Cottage · `/function house` and `/function village`

Use level, dry land with 16 clear blocks above ground. The garden and eaves
bring the 13 × 11 house to 15 × 17. It replaces the ground layer. The village
needs 41 × 38 and the well and irrigation reach two layers down.
Builds overwrite terrain and existing structures without checking for obstacles.

Follow the flowers through the lantern porch and open doorway. The kitchen
has a furnace, crafting table and chest. Take the wide spruce staircase
up to the reading loft. Two beds sit between the lamps. In the village,
follow the two cross streets to the four
porches. The central paths run beside the well and irrigated wheat beds.

### Sky Circuit · `/function parkour`

Stand on flat, dry ground. The course winds to your right. Allow **10 blocks
left and 36 right** of your line of sight, from 3 to 35 ahead. It replaces
two layers below your feet and clears 24 layers from foot level. Use a
loaded site without overhanging sand, nearby fluids or freezing water.
Check the pool is full before playing. A partial build or ice can make falls dangerous.

Start on emerald. Follow the glowing line below the jumps through six stages
and climb 18 blocks in 29 jumps.

1. Warm up on wide timber pads.
2. Climb the turquoise platforms and turn right twice at the lights.
3. Balance on the purple beams heading back towards the start.
4. Turn left twice through the glowing ember bend. The orange blocks are solid and harmless.
5. Aim for the single diamond blocks and turn right at the lantern.
6. Sprint across the longer level gap on amethyst and land under the gold arch.

Missed a jump? Wade back to emerald or climb the white quartz stairs to the
lit checkpoints after jumps 10 and 18. They are open practice entrances.
Friends can take the stone steps on the left to the glass-fronted stand.
At the finish, walk off the two lanterns on the edge into the glowing pool target.
Use a normal walk and avoid sprinting past the water.

### Build and test

The packager adds the header version to the Minecraft display name and help text. Older installed packs keep their original names.

Edit the manifest, functions and scripts under `squiggle-builds/`.
Keep the header and module UUIDs stable and bump their versions together for releases. From the repository root with Python 3.12, run

```sh
python build_pack.py
python -m unittest discover -s tests -p 'test_pack.py'
python -m unittest discover -s tests -p 'test_structures.py' -v
python -m unittest discover -s tests -p 'test_bunker.py' -v
python -m unittest discover -s tests -p 'test_pyramid.py' -v
```

Run `node --test tests/*.test.mjs` (Node 22, no npm install) and
`python -m unittest discover -s tests -v` for full coverage. The maze geometry
test runs the JavaScript generator with Node. The browser suite uses Playwright.

The packager expands the cottage into house and village and the watchtower
into all four corners of the castle. It repeats the tower stair flight eight times
and rotates wall signs using Bedrock `facing_direction` values 2–5. It also rotates the generated Lost Canopy and swaps horizontal log axes on quarter turns. Install the built
archive. Only the thirteen public builds and help ship as functions.
Castle clearance uses two
18,252-block fills. The generated castle stays below Bedrock’s
[10,000-command limit](https://learn.microsoft.com/en-us/minecraft/creator/documents/functionsintroduction)
including all four headings.

Commit the rebuilt download with
the source. GitHub Actions runs the pack tests alongside the browser tests
and compares a fresh in-memory build with the committed archive.

### Construction and diagnostics

The manifest uses engine [1, 26, 10] and the stable
[`@minecraft/server` 2.6.0 bindings shipped with Bedrock 26.10](https://github.com/Mojang/bedrock-samples/blob/v1.26.10.4/metadata/script_modules/@minecraft/server-bindings_2.6.0.json).
The first call to `/function pyramid` sends a script event. JavaScript saves
the site and orientation, checks capacity and requests the exact rectangle
from `world.tickingAreaManager`. After verifying each chunk, the script calls
the same function at the saved origin with a temporary heading tag. This skips
the event and runs only the selected placements. The final check removes the tag
if the beacon and all four foundation corners are present. After that check
and furnishing, the loader sends the player one friendly completion message. These checks
cannot prove every individual command worked. Failed writes cannot be rolled back.

The bunker uses the same loader. The dimension height limits determine
the floor and entrance step count. The loader runs the shell, entrance and
planting phases from the same public function at the saved floor position.
The loader waits four ticks after each phase. It plants after irrigation
and lights are in place, then checks all 18 crops before reporting completion.

One request runs at a time per world. After 200 game ticks the loader stops waiting
and accepts new builds. Late completion only cleans up the old area. Normal cleanup
follows four ticks for function execution and block updates. Removal errors get
one retry. No polling runs between requests. A server shutdown or persistent API
failure can interrupt cleanup.

For local diagnostics enable Minecraft's Content Log. Set `DEBUG` in
`scripts/construction.js` to true and rebuild for heading and tick timings.
Keep debug off in distributed packs. The loader sends no external data.

<details>
<summary>The Living Labyrinth · architecture and Bedrock playtest (spoilers)</summary>

The 81 × 81 rectangle intersects six chunks on each axis at all 256
offsets. All four headings need 36 chunks. The stable ticking area manager
reports capacity at runtime, so the loader checks the whole rectangle
before requesting it. A capacity refusal or failed bedrock check writes
nothing. Never infer the device's available capacity from the static tests.

Local X points left and Z forward. The fountain is at (0, 43).
`maze.py` builds four mirrored 6 × 6 grids, four-wide cells, two solar
gates per garden, a sanctuary and a walled treasury. The protected
approach and final gate occupy the central strip. Local Y runs from −2
(channel bottoms and piston foundations) to 16. The first phase checks
all moving panels before the finishing phase powers them, plants crops
and places one of four shrine arrangements.

`scripts/labyrinth.js` starts from a fresh 32-bit seed. Set the loader's
DEBUG flag locally to capture it in Content Log. Call `generateMaze(seed)`
to reproduce the graph. Randomised depth-first search reserves the solar
edges, then adds three permanent loops per realm. Up to three candidates
per realm favour a walk of about 13 cell crossings with useful shortcuts.
Validation checks legal, unique edges and connectivity before placement.
The loader cuts 152 staggered openings in batches of at most 32 per tick
and checks the resulting air. Openings are three blocks wide except at
canal crossings where both dry banks stay clear.

Each shortcut can only add to that connected graph. Permanent passages
skip both neighbouring wall sections to prevent a sidestep around a gate.
Stone flanks enclose the glass on both approaches. Daylight detectors
under glass drive upward sticky pistons. Inverted detectors raise the gold
panels in darkness, normal detectors raise the amethyst panels in daylight.
Separate detectors light the arches. Weather and shade can affect timing.
Half-steps approach each lowered panel from both sides. A raised panel
leaves three blocks of headroom. There are no clocks or background scripts.

The lever event recognises the shrine's lodestone, buried gem and matching
forward marker. The block beneath the marker distinguishes two possible
shrine positions. The script reconstructs the local gate position and checks the
keystone and indicator signatures. Each seal changes a physical lamp to a
sea lantern. Both lever edges are safe to repeat. The four lit blocks
persist progress without a registry. All four are required for the light
sequence, iron gate opening and six-note chime. Rebuilding or manually
changing these blocks can reset or disrupt the puzzle.

The two rows of stone plates at the stair landing share one lodestone
at (0, 12, 77). The plate event identifies the maze by its four deck gems,
checks the lit indicators and clear gate, then changes the lodestone to a
sea lantern before scheduling effects. The first player gets the victory
title. Nearby players can see and hear seven bursts of vanilla particles
and firework sounds over about five seconds. No explosive rockets, polling
or permanent timers are needed. Reloading mid-show can cut it short.
Existing builds lack the trigger. Spawn a fresh maze to play the finale.

**Playtest so far.** The owner explored the first 81 × 81 preview and
confirmed the four levers opened the sanctuary gate. The scale felt good,
the routes felt easy, the iron doors looked staggered and a night change
was hard to spot. The next playtest showed the gold and amethyst
panels in opposite positions by day and night. The owner could walk beside
the raised gold panels. The new stone sides and wider reserved walls need
a repeat check in a freshly generated maze. The device, version and heading were not
recorded. Automated checks cover packaged geometry and simulated Script API
events. They cannot establish piston motion, lighting, fluid behaviour,
chunk budgets or mobile performance.

1. In spare flat and ordinary worlds try all four headings at different
   chunk offsets and minimum simulation distance. Turn while loading.
   Check the starting column, far walls, orientation and single completion.
   Repeat on a lower-powered phone or tablet. Watch for stalls or Content Log errors.
2. Walk every garden in Survival. Check the beds, supplies, crops, canals,
   dry alternatives and ordinary exit. Compare at least two layouts.
3. Under open sky in clear weather, watch one gold and one amethyst gate
   at midday and midnight. Check the lamps, piston sounds and opposite
   movement. Try walking beside each raised panel from both sides.
   Walk both ways without jumping and stand on a panel as it
   rises. Try crossing together during a change and check for trapping.
4. Work on two separate mazes in different orders, toggle a seal twice and
   reload midway. Check local and sanctuary feedback. Only the fourth seal
   should open each gate. Check the chime, loot, stairs, rails and return.
5. The owner confirmed the summit fireworks in Bedrock. The original
   single-line title clipped on both sides. The owner confirmed both lines
   now fit on the tested display. Before solving, fly up
   and step on a plate. Expect no show. After solving, walk up with a
   friend. Check the title, coloured bursts and sounds. Cross again after
   reloading and confirm no replay. Finish another maze for a separate show.
6. On a Realm, try simultaneous requests, separate players at the shrines,
   disconnect during loading, then retry. Check area cleanup and build a
   pyramid and bunker afterward. Avoid overlapping footprints.

</details>

<details>
<summary>The Last Bunker · Bedrock playtest notes</summary>

The owner could build on flat terrain but reported that ordinary world
sites were rejected in the first review build. With the relaxed checks the owner reported better
placement but exposed rooms, a blocked exit and dropped crops. With the adaptive
build, the owner saw refusals in a forest and on a beach. The diagnostic build then reported
spruce logs blocking the entrance and missing ground on icy or snowy sites.
The single-entrance build removes terrain checks. Device testing is pending.
Automated tests replay commands and simulate the loader.

1. In spare worlds, try all headings, including shallow flat terrain, slopes and a spruce trunk directly ahead. Check the starting column, path, turf cover and one completion.
2. Repeat on snow or ice. Check that the build starts regardless of terrain. Flooding is possible.
3. In Survival, operate the door from each side, use all four beds, storage, kitchen, workstations and desk. Harvest and replant, then check growth and water containment.
4. Cycle power and the door, save and reload with both off. Check the lamps, permanent lighting and both ways out without breaking blocks or flying.
5. Check two bunkers independently and revisit the pyramid. On a Realm if available, try simultaneous requests and another player standing on site. Retry after everyone steps clear.

</details>

<details>
<summary>Developer notes and Bedrock acceptance checklist for the Lost Pyramid (spoilers)</summary>

`pyramid.py` expands at pack time. Local (0, 0, 0) is at foot height,
36 blocks ahead. X increases left, Z forward. The generated structure
uses X −30…30, Z −33…27, Y −1…37. The core is fictional.

| Area | X | Z | Floor Y |
| --- | --- | --- | --- |
| Forecourt and descent | −5…5 | −33…−18 | −1 → 6 → 0 |
| Excavation | −5…15 | −17…−12 | 0 |
| Grand Gallery | 9…15 | −11…8 | 0 → 10 |
| Queen’s sanctuary | 9…16 | 9…16 | 10 |
| King’s hall | −6…5 | 10…16 | 10 |
| Void and switches | −18…7 | −8…8 | 10 |
| Shaft and interlock | −17…4 | −3…5 | machinery Y 9…15 |
| West turn and summit | −7…7 | −7…7 | 13 → 29 |

Each station lever powers a lamp, instrument and repeater. Any off station
keeps the first wire powered. Its inverter lights the ready lamp only when
all three stations are on. A second repeater isolates the gold lever.
That lever can be armed early. Both shutters release only when all four
are on. The last inverter starts three delayed instrument and lamp pairs.
The chamber lever is shared through the wall. The short drop beside the
summit stair lands in water if another player resets the machine.

The owner activated the beacon on the first review build (8339d5f).
The lower shell was missing around the stairs. The old fills extended
70 blocks ahead, so an unloaded far edge could cancel entire layers.
The owner confirmed the revised base sits on the ground in 39c93fa and
saw the sanctuary lamp light. On f6a6386 the owner reported one successful
placement followed by intermittent missing corners and floors. Unloaded
chunks are suspected. In standalone beta 8b5f046 the owner reported five intact
pyramids, working puzzles and no noticeable delay. Device, game version,
simulation distance, headings and cleanup were not independently verified.
The owner reported that the integrated pack (53c5d36) worked well. The
pyramid showed only native command feedback, while the village also displayed
its completion message. On e651827 the owner saw four internal pyramid
directions in autocomplete. Check that typing `/function pyramid` now suggests
only the public command and each invocation builds once.

The owner reported a successful in-game playtest of the optional discovery
on 68f876c. Device, game version, heading and behaviour after reload remain
unconfirmed.

The Python tests check geometry and
expected steady states, not redstone updates, note playback or beacon timing.

1. Activate only this pack in a fresh flat Creative world with cheats on and
   experiments off. Use the normal simulation distance. Try four headings
   from different chunk offsets, then turn immediately after invoking.
   Check the original site has intact rear corners and floors. Expect one
   Squiggle Builds completion message after placement, alongside any native
   feedback. Failed or cancelled requests should never announce completion.
   Check the starting column, full casing and clear sky. Confirm no command
   errors, beam, lit station lamps, leaks or open gates on first load.
2. Walk in Survival through the descent and Gallery. Use the Queen’s lever
   for light and sound. Try the amethyst-marked switch near the coffin from
   both sides. Check the return route.
3. Try gold early, then off. Try the three stations in different orders.
   Listen for distinct sounds and check lamps. With gold on, check the eight
   combinations from 000 through 111. Only 111 should open the summit and
   light the beam. Listen for three notes and watch the lights.
4. Climb up and return. With the stair empty at the shutter, reset from below
   while a second player is upstairs and check the water landing. Turn all
   levers off, replay, reload mid-puzzle and verify a second non-overlapping
   pyramid starts dormant and stays independent.
5. Try overlapping requests, switch dimension or disconnect during loading,
   then retry. Check the Content Log, no delayed duplicate builds and no
   loss of capacity after repeated placements. Smoke-test help and the other builds.

</details>

### Manual device checks

Repeat the fresh install and update steps on both an Android phone and an
Amazon Fire tablet. Record the device, Minecraft version and any import errors.
Confirm the help warning and all thirteen public names. Run each build in a separate clear
area, check its position against the table, inspect the structure and messages,
then reopen the world and check activation again.

In a fresh Creative world with cheats, check these placements on each device.
If help shows an older version, check the active pack in world settings. Back up
worlds before removing older copies. Try 1.0.3 alone in a fresh test world.

- **Bridge** — Face each cardinal direction across water. Check deck height, fences, supports, lights and the untouched bank. Repeat near diagonals and looking sharply up and down. Only one bridge should appear each time.
- **Facing** — Repeat castle and maze on different headings. Walk through the near openings. Check your starting column above and below ground.
- **Multiplayer** — Join as an operator. Stand apart from the host, face different directions and verify each player builds at their own site.


- **Skyscraper** — Inspect the entrance and setbacks at several headings, day and night. Walk up and down all eight flights without flying. Check the penthouse, pool lining, guardrails and dry lower floors. In Creative check the lift for bubbles at every level, enter through the signs, exit onto emerald and recheck for leaks after reloading. Repeat on mobile and capture the lobby, roof and a front corner view.
- **Castle** — Check the gate on multiple headings. Walk to the throne, visit the four workshops and climb both stairways. Complete a circuit through all four lookouts without flight. Inspect the guardrails, lights and fountain for gaps or leaks. Check command errors and missing sections on mobile. Capture a front view and an elevated three-quarter view in Minecraft.
- **Parkour** — Inspect the full pool and overhead clearance from above in Creative. Switch to Survival with full hunger and no effects. Complete all 29 jumps without flight or placed blocks. Miss jumps at each stage, retry both stairways and check the lit exit for fall damage. Try the stand with a second player, mobile controls and a second heading.
- **Dungeon** — Check the spiral, barred cells, violet altar, hound bridge and return stair. See the Descent checklist below.
- **The Lost Canopy** — Try all four headings on fresh flat and ordinary sites at low simulation distance. Check the roots, distant branches and lanterns at dusk. Ride to all four stops and walk both ways via the stairs in Survival. Cross each bridge and try both beds in each home. Check the waterfall, pond rim, signs, bubbles, foliage and railings after a reload.
- **Arena** — On shallow superflat and uneven sites, try all headings across chunk boundaries. Walk both public staircases in Survival, check the royal sightline and circle the upper rim. Visit the cells, open and close both fighter gates from both sides, visit the podium and inspect the arches after dark.
- **House** — Run `/function house` on all four headings. Check the starting column and walk straight through the porch. Use the furnace, crafting table and chest. Walk up and down both sides of the stairs without flight. Check the roof slopes, chimney, flower boxes and lights. Capture front and elevated corner screenshots in Minecraft.
- **Village** — Follow both streets to all four homes, check each loft, walk around the well and inspect the irrigation. Check roof separation from above and capture an aerial screenshot. Repeat on mobile if available.

Static tests model commanded blocks and basic walking clearance. They cannot
verify Bedrock parsing, jump timing, fluid updates or device performance.

### Reported playtests

The owner has played on Android and Fire tablets and on PS5 through a
Realm with the pack enabled and operator permissions. This does not establish
direct console installation, iOS or Windows testing, or coverage of every
version, build and heading on each device.

The owner rode the tower lift up and set spawn in the original treehouse.
The owner confirmed the Lost Canopy exterior and sunset deck in Bedrock.
The waterfall stayed at the source until a neighbouring block was broken.
The owner confirmed the waterfall flows after the temporary block fix. Containment after reload remains unverified.
The owner spotted loose glow berries and disconnected bridge fences.
The [original BDS run](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51800234145) counted six drops.
[Placing vines last](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51882729581) produced no drops or console errors on BDS 1.26.71.1.
On a fresh build, visually check the berry trails and the single rail between lantern posts on all three bridges.
Beds were missing in the house, village and tower after #41. The owner
reported the #42 fix worked. For full coverage, check both beds in each
room for setting spawn, sleeping at night, waking safely and respawning
in a disposable world. The manual checklist above remains a test plan.

### Atlantis playtest

The owner confirmed the bubble lift and centre return ladder in Bedrock and found the swim entrance. Exterior ladders dropped where backed by glass. New builds use dark prismarine behind those rungs. Check the full climb on land and in water after reload. Conduit Power and long-term containment still need verification.

The shared loader waits for the solid shell acknowledgement before carving
the rooms. A submerged passage replaces the retired underwater build's
external wooden door. The script waterlogs the conduit if needed and checks
the landing, a bed and treasure inventory. Static checks cannot establish
fluid updates, Conduit Power, breathing time or Survival safety.

- In disposable worlds try all four headings across chunk edges. Include
  open ocean, a sloping seabed, shallow water and dry superflat.
- Check the dock, surrounding water and front ladders. In Survival use
  the blue drop, green lift and centre ladder. Walk every gallery, sleep,
  use the workshop, check the crops and find the treasury.
- Swim out and back, check Conduit Power and repeat after saving and
  reloading. Check for wet rooms, escaping water on land and blocked exits.

### The Descent playtest

Owner playtest confirmed the three-headed guardian, Survival battle, vault opening and secret exit.

The shared loader checks the keep and approach separately. Lever actions
use local masonry to identify the gate and orientation. The world stores the
active entity ID or defeat state per throne position. The named King carries
his own anchor. Loot is stocked once at build time. Lever retries never
restock it. As with other builds, rebuilding overwrites the site. Players
can mine through blocks in Survival.

- In disposable ordinary and shallow flat worlds, try all four headings at
  chunk boundaries. Check the approach, spiral, lighting and return stair.
- In Survival check the cells, supplies, hidden cache, enchanting and brewing.
  Use the altar, cross the bridge and retreat through the low arch mid-fight.
- In Creative and Peaceful inspect the vault window. With hostiles enabled,
  try two independent builds with friends. Press together, reload mid-fight
  and defeat one King. Only his vault should open. Loot it and reload again.
- Check the second King, missing-mob retry, sealed lava channels, walkable
  shortcut without a kill and a single victory message.
