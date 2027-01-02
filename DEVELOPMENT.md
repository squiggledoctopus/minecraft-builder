# Development and verification

[Player guide and placement bounds](README.md#placement) · [Manual device checks](#manual-device-checks) · [Bedrock server probes](tools/bds/README.md)

## Build and test

Use Python 3.12 and Node 22. No npm install is needed. From the repository root, install the browser test dependencies in a Python virtual environment, then run the same suites as CI.

```sh
python -m pip install playwright
python -m playwright install chromium
python build_pack.py
node --test tests/*.test.mjs
python -m unittest discover -s tests -v
```

Playwright serves local HTML and gallery images through offline request handlers. With an existing Chromium installation, skip the browser installation and set `CHROMIUM_PATH` to its executable path. The Python maze tests also use Node.

Edit the pack sources under `squiggle-builds/` and the Python generators at the repository root. Commit the rebuilt [branch download](downloads/SquiggleBuilds.mcpack) with source changes. The packager derives the display name and help version from the manifest. Preserve UUIDs and change header and module versions together only for releases.

Push and pull request checks include browser behaviour, simulated script events, geometry, archive contents, the [10,000-command limit](https://learn.microsoft.com/en-us/minecraft/creator/documents/functionsintroduction) and byte-for-byte regeneration. For engine evidence, run the separate [manual BDS workflow](tools/bds/README.md). Check its logs even when diagnostics finish successfully.

## Browser checks

Serve with `python3 -m http.server 8111 --bind 127.0.0.1`. Generate each default and compare the numbered commands with [issue #1](https://github.com/squiggledoctopus/minecraft-builder/issues/1). At 320 px wide check for horizontal scrolling and try each Copy button with clipboard access allowed and blocked.

Set platform length to 1. Widths 1 and 32768 should work. Blank, negative, zero, fractional, unsafe or larger widths should produce no commands. Changing any input should clear previous commands. Check that a house dimension of 3 fails and that Hole hides the material picker.

## Construction and diagnostics

The packager expands each template into four sets of relative coordinates.
For plain builds, Bedrock [execute conditions](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/execute?view=minecraft-bedrock-stable)
check the invoking player (`@s`) using [yaw selectors](https://learn.microsoft.com/en-us/minecraft/creator/documents/targetselectors?view=minecraft-bedrock-stable)
(`rym` and `ry`). The pyramid, maze, Atlantis, dungeon, arena, treehouse, rollercoaster, UFO, volcano, village, castle, parkour and bunker capture the same heading in JavaScript.
Direct command-block and server console calls have no player and cannot build.
Use player chat. The packager rotates Bedrock stair slopes
(`weirdo_direction`) and chest and furnace fronts (`minecraft:cardinal_direction`).
Fence gates rotate with their openings. The packager also rotates paired beds and horizontal logs. Only the 16 builds and help appear in autocomplete. See the [Bedrock state syntax](https://wiki.bedrock.dev/commands/block-states)
and [Mojang block properties](https://github.com/Mojang/bedrock-samples/blob/main/metadata/vanilladata_modules/mojang-blocks.json).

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

On initial join the pack removes leftover placement and shrine tags from interrupted commands. Ordinary respawns leave active requests alone. To check recovery, reconnect after a failed placement and confirm the next build uses the new site and heading.

The shared loader handles one request at a time per world. It waits up to 200 game ticks for chunks to load. After a timeout it accepts new requests. Late completion only cleans up the old area. Normal cleanup
follows four ticks for function execution and block updates. Removal errors get
one retry. No polling runs between requests. A server shutdown or persistent API
failure can interrupt cleanup.

For local diagnostics enable Minecraft's Content Log. Set `DEBUG` in
`squiggle-builds/scripts/construction.js` to true and rebuild for heading and tick timings.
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

`squiggle-builds/scripts/labyrinth.js` starts from a fresh 32-bit seed. Set the loader's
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
keystone and indicator signatures. If any sanctuary chunk is unloaded, a
temporary ticking area covers the gate and lamps for that interaction only.
Run Bedrock diagnostics with `maze` to check all four first attempts. A
positive `unloaded visits` count exercises the distant-switch fix.
Each seal changes a physical lamp to a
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
Mazes built before the finale was added need rebuilding to gain the trigger.

The owner confirmed the four seals opened the sanctuary, observed opposite day and night panel positions and spotted a bypass beside the gold panels. Stone flanks now close the gap. The summit fireworks and revised two-line title worked on the tested display. Device, version and heading were not recorded.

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
5. Before solving, fly up and step on a plate. Expect no show. After solving, walk up with a
   friend. Check the title, coloured bursts and sounds. Cross again after
   reloading and confirm no replay. Finish another maze for a separate show.
6. On a Realm, try simultaneous requests, separate players at the shrines,
   disconnect during loading, then retry. Check area cleanup and build a
   pyramid and bunker afterward. Avoid overlapping footprints.

</details>

<details>
<summary>The Last Bunker · Bedrock playtest notes</summary>

The owner found the original switch difficult to spot. The [Bedrock switch check](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/52013696554) opened the revised door from outside and closed it from inside. The lamp followed both changes. Check visibility and touch access on device.

The owner reported rejected sites, exposed rooms, a blocked exit and dropped crops during earlier iterations. The owner preferred the simplified single entrance. The current build skips terrain screening. Recheck crop survival, entrance access and flooding on varied terrain.

1. In spare worlds, try all headings, including shallow flat terrain, slopes and a spruce trunk directly ahead. Check the starting column, path, turf cover and one completion.
2. Repeat on snow or ice. Check that the build starts regardless of terrain. Flooding is possible.
3. In Survival, operate the door from each side, use all four beds, storage, kitchen, workstations and desk. Harvest and replant, then check growth and water containment.
4. Cycle power and the door, save and reload with both off. Check the lamps, permanent lighting and entry and exit through the same door without breaking blocks or flying.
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

Earlier revisions had incomplete foundations and exposed internal commands in autocomplete. The owner reported five intact standalone pyramids with working puzzles (8b5f046), a successful integrated build (53c5d36) and a successful optional discovery (68f876c). Device, version, heading and reload behaviour were not recorded. Check that autocomplete offers only the public command and each invocation builds once.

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

## Manual device checks

Follow the [installation steps](README.md#install) for a fresh import and an update on Android and Fire. Record the device, Minecraft version, pack version and any import errors. Confirm the help warning and all 16 builds. If help shows an older version, check the active packs and try the current pack alone in a fresh test world.

Build each structure on a separate site. Compare placement with the [bounds table](README.md#placement), inspect messages and reopen the world to check activation. Use the detailed maze, bunker and pyramid checklists above and the Atlantis and dungeon checks below.

- **Bridge** — Face each cardinal direction across water. Check the three arches from the riverbank, stair alignment, timber rails, lanterns at dusk and the untouched bank. Check the piers reach the bed and cross both ways on foot. Repeat near diagonals and looking sharply up and down. Only one bridge should appear each time.
- **Facing** — Repeat castle and maze on different headings. Walk through the near openings. Check your starting column above and below ground.
- **Multiplayer** — Join as an operator. Stand apart from the host, face different directions and verify each player builds at their own site.
- **Skyscraper** — Inspect the entrance and setbacks at several headings, day and night. Walk up and down all eight flights without flying. Check the penthouse, pool lining, guardrails and dry lower floors. In Creative check the lift for bubbles at every level, enter through the signs, exit onto emerald and recheck for leaks after reloading. Repeat on mobile and capture the lobby, roof and a front corner view.
- **Castle** — Run diagnostics with structure `castle`. On mobile, build facing each cardinal direction and check the causeway framing. In Survival, test all three gates from both sides, approach the closed gate with a zombie, take the armoury supplies and shoot through the gaps between merlons. Circle the ramparts, climb each ladder, sleep in the rear towers and inspect the court and hall at midnight. Check for blind windows, leaks and dark corners on flat and ordinary dry sites.
- **Parkour** — Use diagnostics with parkour to sample generated terrain and run the Survival jump probe. On mobile, inspect the lake, walk the cyan viewing route and play all four crossings with full hunger and no effects. Walk over the start plates and verify splashdown returns you facing the first jump. Repeat after each blue switch and check the new heading, watch the fireworks twice and dive from the gold platform and verify you stay in the lake. Swim after victory, then rejoin via the plates. Die after saving, verify normal respawn and check recovery resumes only on re-entry. Check other players remain unaffected.
- **Dungeon** — Check the spiral, barred cells, violet altar, hound bridge and return stair. See the Descent checklist below.
- **The Lost Canopy** — Try all four headings on fresh flat and ordinary sites at low simulation distance. Check the roots, distant branches and lanterns at dusk. Ride to all four stops and walk both ways via the stairs in Survival. Cross each bridge and try both beds in each home. Check the waterfall, pond rim, signs, bubbles, foliage and railings after a reload.
- **Arena** — On shallow superflat and uneven sites, try all headings across chunk boundaries. Walk the public stairs and all four aisles from the sand without jumping in Survival, check the royal sightline and circle the upper rim. Visit the cells, open and close both fighter gates from both sides, visit the podium and inspect the arches after dark.
- **House** — Run `/function house` on all four headings. Check the starting column and walk straight through the porch. Open both leaves at the entrance and each balcony. Walk the kitchen aisle without jumping. Use the furnace, crafting table and chest. Walk up and down both sides of the stairs without flight. Check the roof slopes, chimney smoke, planted pots, crops and lanterns at dusk. Inspect the hearth screen, dining chairs and table clearance, stair lighting, moon library, canopy beds and both balconies. Walk the outside stairs from eye height. Capture front and elevated corner screenshots in Minecraft.
- **Village** — On flat and ordinary dry land, check the approach in four directions. Walk to the market and climb the clock tower in Survival. Explore the inn suites and balcony, forge, bakery, farm and glass reading room. Check beds, trading, crops and lighting at night. Capture the gateway, skyline and inn after visual approval.

Static tests model commanded blocks and basic walking clearance. They cannot
verify Bedrock parsing, jump timing, fluid updates or device performance.

## Reported playtests

**1.1.0 PS5 multiplayer.** The owner joined a world with the pack enabled
and successfully ran build functions on PS5. The host type, Bedrock version
and individual commands were unspecified. A Realm upgrade remains unverified.

**1.0.3 to 1.1.0 upgrade.** The owner reported that an existing world kept
1.0.3 active after import. Manually activating 1.1.0 switched that world
to the candidate and testing went well. A new world listed both versions
and allowed either to be selected. Device, Bedrock version and individual
gameplay checks were not specified. This was not a clean-profile or Realm
verification.

The owner has played on Android and Fire tablets and on PS5 through a
Realm with the pack enabled and operator permissions. This does not establish
direct console installation, iOS or Windows testing, or coverage of every
version, build and heading on each device.

The owner rode the tower lift up and set spawn in the original treehouse.
The owner confirmed the Lost Canopy exterior and sunset deck in Bedrock.
The waterfall stayed at the source until a neighbouring block was broken.
The owner confirmed the waterfall flows after the temporary block fix. Containment after reload remains unverified.
The owner spotted loose glow berries and a misaligned railing. On recheck the owner saw no more loose berries and no loose carpets in several village builds.
The [original BDS run](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51800234145) counted six drops.
[Placing vines last](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51882729581) produced no drops or console errors on BDS 1.26.71.1.
On a fresh build, visually check the berry trails and the single rail between lantern posts on all three bridges.

The owner confirmed the Colosseum exterior and spotted the missing bottom step. The revised aisles passed [BDS placement diagnostics](tools/bds/README.md#generic-diagnostics-report-only). Walking the stairs still needs a player check.

Beds were missing in the house, village and tower after #41. The owner
reported the #42 fix worked. For full coverage, check both beds in each
room for setting spawn, sleeping at night, waking safely and respawning
in a disposable world. The manual checklist above remains a test plan.

### Atlantis playtest

The owner confirmed the bubble lift, centre ladder and swim entrance. The exterior ladders worked after dark prismarine replaced the glass backing. Check the full climb on land and in water after reload. Conduit Power and long-term containment still need verification.

The shared loader waits for the solid shell acknowledgement before carving
the rooms. The owner reported loose carrots twice. Planting now runs in a
separate phase after the water and lighting updates. Check all four rows
on a fresh underwater build and after reload. The script verifies all 20
crops before stocking the treasury. It waterlogs the conduit if needed and checks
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

## The Sleeping Giant playtest

The low point is the ground underfoot, including the station. The rock rises
around the mine so the player can descend even in a shallow flat world.
The mine is walkable both ways. The powered climb reaches a level lap at
Y +46, within 12–17 blocks horizontally of the vent on the four sides.
The descent ends with an isolation rail and six unpowered brakes. Leave
both sides of the raised track clear for riders dismounting at ground level.

The owner confirmed the eruption was visible and the growl audible from
the rim ride. On the [redesigned build](https://github.com/squiggledoctopus/minecraft-builder/commit/a5db450688cc8902f5744303e464bc576b280e2f),
the owner approved the look and feel. Screenshots show the cone, the
erupting crater and both open lava rivers framing the entrance.

The [Bedrock 1.26.71.1 probe](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/52759705412)
completed two south-facing Survival trips, including delayed boarding.
Both cycles measured 420 lava blocks at rest, 1,354 on the ride and 420
after reset. Multiplayer and reopening mid-eruption remain manual checks.

The crater pool, conduit and mine window stay filled. The three flank cuts
start dry. The ancient lever starts a rising pulse, then a 50-second show.
The script checks the sides and floor of every channel before sending
real lava down one step every eight ticks. Boarding with the gold lever
during the show leaves at least 45 seconds for the ride. The cart also
works without awakening. The lights and channels reset automatically.

The script keeps the slopes loaded temporarily and records the active
site for cleanup on world load. The two front rivers and rear cascade run between rock
banks and end in catch basins. The drain includes falling lava above the
source blocks. Keep the banks intact. Mining through them during the show
can release lava outside the reset area.

Run the [volcano probe](tools/bds/README.md#volcano) and diagnostics.
For manual acceptance use a fresh site in each heading, including one
shallow world. Record device, version and whether the reveal feels worth
the descent.

- At ground level without flight, check the first view and find the nook.
  Turn off auto-jump, follow the broken rails and look for the side cut.
  Walk back out once without touching either control.
- Check the conduit through glass. Pull the ancient lever and follow the
  cue to gold. Ride in Survival. Look inward as you circle the crater.
  Check clearance, view distance, sound, timing, braking and dismount.
- Repeat after the show, try two sites with two players and save and reopen.
  Check the pool from above and the three flank channels at night, with
  fire spread enabled. Inspect the shelter and both stations for damage.

### The Fallen Star

Run the [UFO probe](tools/bds/README.md#ufo) and diagnostics. Manual acceptance
is pending. On touch and controller, try flat and ordinary land, all headings,
Creative and Survival. Check the crash silhouette, smoke, emergency lights,
access to bunks and pods, reactor reveal and unlocked laboratory. Aim the
Starfire at the range and at monsters outside. Check zoom, beam, audio and
cooldown, plus harmless shots at pets and players. Rejoin with the gadget.

Ride up, look down through the glass, open the portal, cross and find the
return arch. Walk back to the transmitter and return to ground. Repeat after
reload at each stop. With two nearby builds and a second player, check that
only the operator moves and each route returns to its own wreck.

The owner reported a successful first playthrough of The Fallen Star.
The revised approach, ring, effects and higher ship still need device review.
The loader raises the sky phase another 52 blocks when the full volume fits.
The shorter route remains available near the height limit and in older wrecks.

### The Sky Serpent

Run the [ride probe](tools/bds/README.md#rollercoaster) and diagnostics.
On touch and controller, try flat and ordinary land, all headings, day and
night. Check the station sightline, one-action launch, crest, plunge, crystal
reveals, dry aquarium, elevated curves and fireworks from both train and
terrace. Dismount, repeat, disconnect, reload and check a second station
with another player. Manual acceptance is pending.

The owner confirmed the original layout, height, timing and controls.
The first finale was hard to see. Review the revised effects from a seated
client, both looking ahead and turning across the train. The server samples
sightlines and cannot render particles. The
[passenger trial](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/52962030954)
on BDS 1.26.71.1 measured 20 blocks in 50 ticks both under power and on a
level coasting section after the same launch. Keep the powered layout and
use scenery and audio to cue changes in pace.
