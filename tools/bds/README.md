# Headless Bedrock checks

Choose **diagnostics** to check a single structure for drops and errors, **rollercoaster**, **ufo**, **ladders**, **dungeon** or **volcano** for focused regressions, **player** for house placement or **replay** for the original playerless experiment. See [running instructions](#running-it).

For Sky Trials, use **diagnostics** with **parkour**. After sampling two builds the player tests automatic lake returns before saving and after each checkpoint, attempts the entire course from the approach, activates the temple twice, checks a full-height victory dive back to the start, checks free swimming and retests each island.

For Crownwater Castle, use **diagnostics** with **castle**. The disposable world switches to Normal at night. The simulated player tests the gates against a zombie, walks to the throne and armoury and shoots from two firing positions.

For Lantern Hollow, use **diagnostics** with **village**. The probe builds on generated terrain and a flat site, keeps the sites loaded, counts residents, samples the crops and workshops, then walks from the gate to the clock lookout and up the inn stairs in Survival.

## Original feasibility run
**Confirmed on GitHub Actions Ubuntu 24.04 with official BDS 1.26.71.1.**
The [first successful run](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51784719893)
and [repeat](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51784790855)
used manual dispatch on an isolated branch through the existing workflow.
The standalone workflow now supports six modes.
The development environment blocked discovery. On Actions the initial HTTP/2
transfer failed. HTTP/1.1 with a named client and compression worked twice.

The server activated Squiggle Builds 1.0.3 in a new world and evaluated
the JavaScript module with zero players. Both calls returned successCount 1.
The public house left three air samples. The 141-command south-facing replay
produced spruce log, oak planks and bed at the sampled positions. Both boots
stopped cleanly. The wrapper and replay exist only in the temporary pack.
This confirms feasibility, leaving gameplay and player-specific paths untested.

## Running it

GitHub [requires the workflow on the default branch](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)
before manual dispatch. Open **Actions → Bedrock server
feasibility → Run workflow**. Leave version blank to discover stable Linux
BDS or enter the four-part version from the
[official download page](https://www.minecraft.net/en-us/download/server/bedrock)
if discovery fails. Review the Minecraft server terms there before running.
The workflow uses Ubuntu 24.04, Python 3 and curl. No external client or extra
package installation is required. Only replay runs without Beta APIs.

For local investigation on compatible Linux, run `python3 build_pack.py`
then `python3 tools/bds/run.py` from the root with the usual BDS ports free.
Set `BDS_MODE=player` for the simulated player. Optionally pin `BDS_VERSION`. Use a disposable machine.
BDS can listen on network ports. The probe enables the allowlist and disables
LAN discovery. The server and world live in a temporary directory.
Local logs remain in `bds-logs/`. Keep them out of commits.

## Simulated player (opt in)

Choose **player** to run the public house function as a simulated player.
The [default-world trial](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51785860227)
confirmed that BDS rejects GameTest without Beta APIs.
[With Beta APIs](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51786291609),
official Linux BDS 1.26.71.1 on Ubuntu 24.04 loaded both packs and reported
`minecraft:player` facing south (yaw 0). After 20 ticks the three air samples
were spruce log, oak planks and bed. The player disconnected and BDS stopped.

This mode extracts Squiggle Builds unchanged. A second pack imports
`@minecraft/server-gametest` 1.0.0-beta. Between boots the runner enables
Beta APIs only in the newly generated disposable world. This uses the
`gametest` flag in Bedrock's little-endian level.dat. The runner checks the
length and exact default experiments compound before writing. A changed
format stops the probe. Never point it at a saved player world.

The companion calls the standalone `spawnSimulatedPlayer`, sets the heading
and runs `/function house` on generated terrain (at least Y64) and a flat platform. A
Survival player opens all six door leaves and walks from the porch up to the beds, down the opposite
side of the stairs, past the hearth and along the kitchen aisle. The probe checks the garden,
furniture and contents of every cottage chest and barrel on both sites. Look for two
`SQ_BDS_COTTAGE` markers alongside
`SQ_BDS_PLAYER_MODULE`, `SQ_BDS_PLAYER`, `SQ_BDS_SAMPLES` and
`SQ_BDS_PLACED house`. No client connects. This checks player selectors and
sampled placements. It does not exercise chat input, other headings, or
the asynchronous construction manager.

## Build diagnostics

Choose **diagnostics** and enter a public build name such as `atlantis`
or `house` without the command prefix. Locally set `BDS_MODE=diagnostics`
and `BDS_STRUCTURE=atlantis`. This uses the same simulated player and
temporary Beta APIs world. The distributed pack stays unchanged.

For `bridge`, the player builds over a five-block-deep river and on flat
ground. Both sites require connected piers, hanging lanterns and a Survival
round trip. The river test also checks the central channel stays full.

Open the Actions job summary or download **bedrock-logs**. A green run
means the observation completed. Review the findings even on success.

- **SQ_BDS_DROPS** totals item stack quantities by type at spawn during
  dispatch and the next 260 ticks. The listener then disconnects. Existing
  items are ignored. A fixed volume around the elevated dry site excludes
  most natural activity. Intentional drops and disturbed terrain can still
  produce findings. Later drops and failures that produce no items can be missed.
- **SQ_BDS_OBSERVED** counts changed blocks in a small central slice near
  the player. Zero changes are flagged as inconclusive. Changes give evidence
  of placement without proving completion. This site cannot simulate every
  structure's intended terrain.
- **SQ_BDS_ERRORS** counts error lines per source for all modes. Inspect
  `errors.txt` for the original lines. The probe console includes Content
  Log output. Separate log files, when present, may duplicate these messages.
  The live runs below reported the console only. Probe failures such as
  a missing script marker still fail the job.

| BDS 1.26.71.1 on Ubuntu | Drops | Console errors |
| --- | --- | --- |
| [Archived Atlantis](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51790838373) | 36 ladders | 0 |
| [Atlantis after ladder fix](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51790829044) | None | 0 |
| [House](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51790832044) | None | 0 |
| [Grand Colosseum](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51936011715) | None | 0 |
| [House with a deliberate companion script error](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51790859181) | None | 1 |

The historical pack and deliberate error were isolated controls. Diagnostics
uses no expected item types or block layout. Use **ladders** separately
for a pass/fail check of the actual rungs.

## Atlantis ladder regression

Choose **ladders** or set `BDS_MODE=ladders`. The same GameTest companion
runs `function atlantis` from a dry platform at Y 200 facing south. The
production script manages construction. After 260 game ticks the probe
checks all three exterior columns and the interior ladder. The glass count
helps diagnose missing rungs. Only ladder presence determines this check.

| Official BDS 1.26.71.1 | Exterior | Interior | Glass behind exterior |
| --- | --- | --- | --- |
| [Original pack, expected failure](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51788990754) | 12/48 | 16/16 | 36 |
| [Fixed pack](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51788961797) | 48/48 | 16/16 | 0 |

The control used the archived pack from commit `099ca28` with the same
probe. To repeat locally, build the current pack in a disposable checkout,
then replace just the test archive with
`git show 099ca28:downloads/SquiggleBuilds.mcpack > downloads/SquiggleBuilds.mcpack`
before running the probe. Rebuild to restore the current archive.

This checks the dry build after updates. It does not measure when the rungs
detached, test climbing, or cover ocean placement, reloads or other headings.

## Reading the evidence for replay (default)

1. Check the Actions download step and the seven-day **bedrock-logs**
   artifact. The first boot creates a world, then receives `stop`.
   Confirm startup and shutdown in `world.log`. The runner registers the
   extracted pack using its header UUID and version before restarting.
2. In `probe.log`, **SQ_BDS_MODULE_LOADED** means the test entry point
   evaluated after importing the unchanged production main module and its
   dependencies. Only the temporary copy has a wrapper and an extra function.
   Examine the server's content logs for warnings and errors even on success.
3. At world load the wrapper requests a small temporary ticking area, checks
   for zero players and three air blocks, then invokes `function house`
   at (0, 200, 0) through the dimension. Every placement requires a player
   selector. Expect unchanged air samples or a command error. A dispatch
   count alone cannot show construction.
4. If unchanged, the probe runs `sq_bds_house`, the south-facing commands
   extracted from the generated function without their player guards.
   **SQ_BDS_PLACED sq_bds_house** means the post, floor and bed appeared.
   This would demonstrate headless placement only. It would leave player
   events, orientation, full geometry and gameplay unverified.
5. The wrapper releases the ticking area. The runner waits for
   **SQ_BDS_FINISHED**, sends `stop` and checks the exit code. Each boot
   has 90 seconds, followed by up to 30 seconds for shutdown before a
   forced kill. Inspect `probe.log` and any files under `content/` on failure.

If the marker is missing, check pack activation, script errors, console log
routing and whether the empty server advances ticks. If the run succeeds,
repeat with the same pinned server version before considering any wider use.
Keep this manual until the live evidence warrants a different approach.

## The Descent

Choose **dungeon** or set `BDS_MODE=dungeon`. The simulated player builds
twice at the same horizontal coordinates, first at Y 200 then near the world
floor at Y −60. The companion checks the stocked vault, uses the altar and
challenge levers, checks repeated activation, kills the local King through
the API and checks the vault, replay protection and shortcut. The lower
site tests the raised geometry in ordinary terrain. A shallow flat world,
combat, walking routes and multiplayer are outside this probe. See the [owner playtest notes](../../DEVELOPMENT.md#the-descent-playtest).

## Volcano

Choose **volcano** or set `BDS_MODE=volcano`. The simulated player invokes
the public function, switches to Survival and walks to both levers. The
test checks the rising lights and staggered lava release, follows the cart
past all four sides of the rim, then checks the stop, dismount and walk
to camp. At the rim and stop, the probe checks every source and compares
the extra lava in the test volume with the fluid inside the open channels.
Every drop must carry a continuous curtain at least two blocks wide.
After each reset it checks the dry beds and original lava count. The
player returns on foot and boards 12 seconds later on the second trip to
exercise the timing extension. Allow about four minutes. A temporary
ticking area keeps the fixture loaded. This checks one heading. It cannot
judge camera angles, particles, suspense or mobile controls.

## UFO

Choose **ufo** to check both the 104-block and 52-block rises. Build south in Creative, switch to Survival, power the
wreck, fire the laboratory gadget, ride up, open the gate, walk across both
plates and return to ground. The probe repositions between stations and
reads the locker directly. Check navigation, visuals and input on devices.

## Rollercoaster

Choose **rollercoaster**. A simulated player pulls the station lever for a
Survival lap and a Creative lap. Each ride must pass ten gates in order,
brake at the station and retire the empty cart. Check timing, sightlines and
the fireworks separately in the client.
