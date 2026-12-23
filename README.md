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
module at activation, even for the ten builds that still use plain functions.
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

Check that help shows **Squiggle Builds 1.0.3** and all 12 builds.

### Placement

**Stand, face, build.** In player chat, run a function while facing the site.
The nearest cardinal direction wins, even when looking up or down. Exact SE
and SW ties go south, NE goes east and NW goes west. This applies only to
Squiggle Builds. The browser generator still uses world axes.

For a bridge, stand on the last solid block of the bank and face across.
The deck starts on the next block at ground level (Y −1), centred on your
path. It extends 25 blocks with fixed supports. Check the span and headroom.
All other builds leave two untouched rows ahead. Walk straight towards the
entrance, steps or start pad.
The village starts at the cross street with paths on either side of the well.

**Builds overwrite blocks.** Use level, clear terrain. Check overhead and
underground, especially for the bunker. Avoid other players, falling blocks
and fluids except under the bridge. Only the bunker checks terrain before building. Keep the whole site loaded and within world height limits. A completion
message does not guarantee every command succeeded.

Inclusive offsets from your feet after snapping. Across is negative to your
left and positive to your right. Y is vertical. Bounds include air and supports.
Your starting column is never targeted.

| Command | Width × height × depth | Across | Y | Ahead |
| --- | --- | --- | --- | --- |
| `/function castle` | 39 × 25 × 39 | −19…19 | −1…23 | 3…41 |
| `/function maze` | 19 × 4 × 19 | −17…1 | −1…2 | 3…21 |
| `/function pyramid` | 61 × 39 × 61 | −30…30 | −1…37 | 3…63 |
| `/function bunker` (underground) | 25 × 20 × 55 | −12…12 | variable, −14…11 overall | 3…57 |
| `/function bunker` (hill) | 37 × 9 × 39 | −18…18 | −1…7 | 3…41 |
| `/function bridge` | 5 × 7 × 25 | −2…2 | −5…1 | 1…25 |
| `/function skyscraper` | 21 × 59 × 21 | −10…10 | −3…55 | 3…23 |
| `/function parkour` | 47 × 26 × 33 | −10…36 | −2…23 | 3…35 |
| `/function dungeon` | 21 × 6 × 21 | −16…4 | −1…4 | 3…23 |
| `/function treehouse` | 25 × 30 × 25 | −16…8 | −2…27 | 3…27 |
| `/function arena` | 19 × 7 × 19 | −9…9 | −1…5 | 3…21 |
| `/function house` | 15 × 17 × 17 | −7…7 | −1…15 | 3…19 |
| `/function village` | 41 × 18 × 38 | −20…20 | −2…15 | 3…40 |

The packager expands each template into four sets of relative coordinates.
For plain builds, Bedrock [execute conditions](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/execute?view=minecraft-bedrock-stable)
check the invoking player (`@s`) using [yaw selectors](https://learn.microsoft.com/en-us/minecraft/creator/documents/targetselectors?view=minecraft-bedrock-stable)
(`rym` and `ry`). The pyramid and bunker capture the same heading in JavaScript.
Direct command-block and server console calls have no player and cannot build.
Use player chat. The packager rotates Bedrock stair slopes
(`weirdo_direction`) and chest and furnace fronts (`minecraft:cardinal_direction`).
Posts stay vertical. See the [Bedrock state syntax](https://wiki.bedrock.dev/commands/block-states)
and [Mojang block properties](https://github.com/Mojang/bedrock-samples/blob/main/metadata/vanilladata_modules/mojang-blocks.json).

### The Last Bunker · `/function bunker`

Stand on dry Overworld land away from cliffs and water. Allow 18 blocks
each side and 3–57 ahead. Keep everyone outside until construction
finishes. Use the lever beside the blast door. Try the map desk, workshop,
four beds, kitchen and irrigated farm. Switch on the generator lights and
look for another way out.

The bunker samples the land beneath trees and digs 8–14 blocks down.
The two stairways adjust independently to the ground outside. The buried
build spans 20 vertical blocks including overhead clearing above the paths.
If burial is unsafe, the pack tries a grassy hill on reasonably even ground.
The hill levels a 37 × 39 footprint from one block below your feet to seven
above. Keep a one-block margin clear for the terrain checks. If neither
layout fits, choose a gentler slope with dry, open approaches.

**Choose somewhere expendable.** Trees, ores and player builds can be
overwritten. Steep slopes can leave exposed walls or obstruct the paths
beyond the site. Keep clear of falling blocks and nearby sources of flooding.

### The Lost Pyramid · `/function pyramid`

Choose a large, flat, dry site in the Overworld with open sky. Allow 30
blocks on either side, 3–63 ahead and 38 clear above the surface. The build
replaces one ground layer and clears the whole rectangle, including the
forecourt. Stand outside the site while the pack loads it automatically.
Enter between the guardians. Leave room between separate builds.

### Sleeping in the Overworld

The cottage, all four village homes, both tower apartments and the treehouse
have pairs of red beds with rugs in the original room colours. The cottage, bunker
and tower load both beds together from a 2 × 1 × 2 structure generated for
each heading. The treehouse keeps its individually placed beds.

### Canopy Retreat · `/function treehouse`

Face a flat, dry, frost-free clearing. Leave 16 blocks to your left and 8 to
your right, from 3 to 27 blocks ahead. The build clears 28 blocks above
ground and overwrites up to two layers below for the stone-lined pond.

Follow the lanterns up the winding stairs. At the fork, take the branch walk
to the pond balcony and cabin, or continue up to the lookout. Retrace the
stairs to descend. The cabin has a chest and crafting table. Two beds face the
green rug. The flowering canopy uses persistent azalea leaves.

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

These commands use only the Python standard library. Run the loader tests with
`node --test tests/construction.test.mjs` (Node 22, no npm install). CI runs
these alongside the full Python suite including Playwright.

The packager expands the cottage into house and village and the watchtower
into all four corners of the castle. It repeats the tower stair flight eight times
and rotates wall signs using Bedrock `facing_direction` values 2–5. It also expands the treehouse boughs and swaps horizontal log axes on quarter turns. Install the built
archive. Only the twelve public builds and help ship as functions.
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

The bunker shares this loader. After checking chunks in the combined footprint,
`scripts/bunker.js` checks the dimension limits and queries block volumes
before choosing a layout and floor offset. The packager rotates the shared
rooms and two approaches from `bunker.py` into one guarded public function.
The buried rooms start seven blocks farther forward to allow extra stairs.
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
<summary>The Last Bunker · Bedrock playtest notes</summary>

The owner could build on flat terrain but reported that ordinary world
sites were rejected in the first review build. With the relaxed checks the owner reported better
placement but exposed rooms, a blocked exit and dropped crops. With the adaptive
build, the owner saw refusals in a forest and on a beach. The screenshots
did not identify the failed checks. This review pack shows the first reason
for each rejected layout, or one shared reason if both fail at the entrance
or world boundary. Retry those sites facing the same direction. Successful
adaptive stairs, burial depth and delayed planting still need device testing. Automated tests replay commands and simulate the loader.
Verify gameplay in spare worlds.

1. Try all four headings uphill and downhill on rolling ground with caves or gravel and in a shallow flat world. Check the starting column, both approaches, hill cover, foundations, intact bedrock and one completion.
2. Try unsupported ground, flooded sites and insufficient height for either layout. Expect a helpful refusal and no changes.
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
Confirm the help warning and all twelve public names. Run each build in a separate clear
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
- **Dungeon** — Enter straight ahead. Follow the lit halls to the far exit. Look behind the front-left room’s pillar for a turning passage and open the empty treasure chest.
- **Treehouse** — Try all four headings and check the stairs and chest face correctly. Walk to both cabin entrances, the pond balcony and lookout and back. Check headroom, railings and lights. Inspect the roots and branches from ground level and above at day and dusk. After block updates and a reload, check for leaf loss and pond leaks.
- **Arena** — Enter through the near opening, try the floor with a friend and climb both sets of spectator steps in the far corners. Check the view over the glass and lighting after dark. No mobs are summoned. Normal world spawning rules still apply.
- **House** — Run `/function house` on all four headings. Check the starting column and walk straight through the porch. Use the furnace, crafting table and chest. Walk up and down both sides of the stairs without flight. Check the roof slopes, chimney, flower boxes and lights. Capture front and elevated corner screenshots in Minecraft.
- **Village** — Follow both streets to all four homes, check each loft, walk around the well and inspect the irrigation. Check roof separation from above and capture an aerial screenshot. Repeat on mobile if available.

Static tests model commanded blocks and basic walking clearance. They cannot
verify Bedrock parsing, jump timing, fluid updates or device performance.

### Reported playtests

The owner has played on Android and Fire tablets and on PS5 through a
Realm with the pack enabled and operator permissions. This does not establish
direct console installation, iOS or Windows testing, or coverage of every
version, build and heading on each device.

The owner rode the tower lift up and set spawn in the treehouse.
Beds were missing in the house, village and tower after #41. The owner
reported the #42 fix worked. For full coverage, check both beds in each
room for setting spawn, sleeping at night, waking safely and respawning
in a disposable world. The manual checklist above remains a test plan.
