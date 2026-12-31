# Minecraft Builder architecture

[Player guide](README.md) · [Build and test instructions](DEVELOPMENT.md) · [Headless server guide](tools/bds/README.md)

This repository delivers two tools. The **Command Generator** runs in the browser and gives players commands to copy into Minecraft. **Squiggle Builds** is a downloadable behaviour pack. Once a player activates it in a world, Minecraft runs its functions and JavaScript without needing the website or Python.

## From source to a player's world

```mermaid
flowchart TD
    A["Function templates and helpers"] --> P["build_pack.py"]
    B["Python structure generators"] --> P
    C["Manifest and Bedrock JavaScript"] --> P
    P --> D["downloads/SquiggleBuilds.mcpack"]
    D --> G["GitHub Pages download"]
    D --> F["CurseForge release"]
    G --> M["Import and activate in a Bedrock world"]
    F --> M
    M --> U["Player runs /function in chat"]
    U --> S["Direct placement"]
    U --> L["Script loads chunks and runs placement phases"]
    S --> W["Blocks in the world"]
    L --> W
    D --> T["Archive and geometry tests"]
    D --> H["Disposable Bedrock server"]
```

The arrows to Pages and CurseForge show where the same tested file goes. Running the build script only writes a local file. GitHub Pages serves the committed download alongside [index.html](index.html) and the images. The owner submits the tested pack to CurseForge separately.

## What runs where?

| Component | Responsibility |
| --- | --- |
| [index.html](index.html) | The download page, build guide and standalone command generator. Browser JavaScript validates inputs and produces commands using world axes. It has no connection to a running world. |
| [squiggle-builds/functions/](squiggle-builds/functions/) | Public Bedrock command templates, help text and reusable internal sections. A short source file can expand to thousands of commands. |
| [Python generators](#how-python-builds-the-pack) | Describe the fixed architecture, prepare variants and generate Bedrock files before distribution. |
| [squiggle-builds/scripts/](squiggle-builds/scripts/) | Run inside Bedrock using the stable Script API. Handle live world information, construction timing and interactive features. |
| [squiggle-builds/manifest.json](squiggle-builds/manifest.json) | Identifies the pack and its data and script modules. Declares the engine minimum, script entry point and API dependency. |
| [tests/](tests/) and [tools/bds/](tools/bds/) | Check the sources, website, generated files and engine behaviour. These tools stay outside the download. |

## How Python builds the pack

Run `python build_pack.py` from the repository root. [build_pack.py](build_pack.py) combines two ways of describing a structure.

- **Handwritten templates.** [house.mcfunction](squiggle-builds/functions/house.mcfunction) positions a call to [internal/house.mcfunction](squiggle-builds/functions/internal/house.mcfunction) and gives the completion message. The village reuses the cottage at different offsets. The packager expands these calls so players never see the helpers in autocomplete.
- **Generated plans.** [rollercoaster.py](rollercoaster.py), [ufo.py](ufo.py), [arena.py](arena.py), [atlantis.py](atlantis.py), [bunker.py](bunker.py), [dungeon.py](dungeon.py), [maze.py](maze.py), [pyramid.py](pyramid.py), [treehouse.py](treehouse.py) and [volcano.py](volcano.py) describe larger builds. They use [structure_plan.py](structure_plan.py) to turn individual blocks, boxes and clearings into ordered commands relative to the build floor. A box must fit Bedrock's 32,768-block fill limit.

The packager generates four compass orientations. It rotates both coordinates and directional block states so stairs, pistons and furnishings face the intended way. [bed_structure.py](bed_structure.py) writes paired beds as directional `.mcstructure` files.

The result is a ZIP-format `.mcpack` containing the manifest, public functions (one per build plus help), runtime scripts and bed structures. The header version supplies the in-game display name and help label. Stable file ordering and fixed archive metadata make byte-for-byte regeneration possible. Edit the sources and commit the regenerated download together.

## What happens when someone types a command?

Both paths use the invoking player. Facing determines the nearest compass heading. A server console alone has no player position or heading.

**Direct path.** Castle, house, village, bridge, skyscraper and parkour use conditions in the generated function to select the matching orientation. For example, `/function house` already contains the rotated cottage placements. The player's client never runs the Python generator.

**Shared construction path.** The eight generated builds use [main.js](squiggle-builds/scripts/main.js) and [construction.js](squiggle-builds/scripts/construction.js). Follow `/function atlantis` through the system:

1. The [public function](squiggle-builds/functions/atlantis.mcfunction) sends a script event. The handler in `main.js` selects the Atlantis build specification.
2. The loader captures the player's original position, dimension and heading. Atlantis samples the water column at that position to choose a floor for the base and dock. The loader checks height and available loading capacity.
3. Bedrock temporarily keeps the required chunks active using a **ticking area**. The loader waits for readiness with a timeout. It handles one such build at a time and asks a second caller to retry.
4. The loader calls the **same public function** at the saved site with a temporary player tag identifying the phase and heading. The tag skips the initial script event, preventing recursion. Only matching commands execute. Atlantis seals the shell, opens the interior and plants the crops in that order.
5. The generated commands check selected blocks and remove the tag to acknowledge each phase. A leftover tag signals failure. Atlantis also checks features such as the crops and conduit before stocking the treasury and announcing success.
6. The loader releases the ticking area on success or failure. Each request has its own ID so a late load cannot take over a newer build. Interrupted placements can leave blocks behind. Cleanup does not roll back terrain.

This split explains why changing an Atlantis room usually starts in `atlantis.py`, while changing how the dock finds sea level starts in `main.js`. If a phase name, footprint or checked block changes, review both sides together.

## What keeps working after construction?

Bedrock handles ordinary block behaviour such as water flow and redstone. Script event handlers in `main.js` respond to interactions such as lever changes, pressure plates and entity deaths.

- **Living Labyrinth.** [maze.py](maze.py) supplies fixed architecture. [labyrinth.js](squiggle-builds/scripts/labyrinth.js) generates and validates a seeded layout. [maze.js](squiggle-builds/scripts/maze.js) cuts the chosen openings between construction phases. Local indicators record seal progress and a summit marker prevents repeat celebrations. Each maze has its own state.
- **The Descent.** [dungeon.js](squiggle-builds/scripts/dungeon.js) links the King to his throne and stores encounter progress using persistent world properties. The dimension and throne location distinguish separate dungeons, even at matching coordinates.
- **The Fallen Star.** [ufo.js](squiggle-builds/scripts/ufo.js) reads local plinth markers to orient the controls. Open doors and activated consoles persist as blocks. Only the laboratory spyglass carries the blaster property.
- **The Sky Serpent.** [railway.py](railway.py) and the volcano launch helper serve both rides. [rollercoaster.js](squiggle-builds/scripts/rollercoaster.js) tracks each station separately and cues the show from the cart position.
- **The Sleeping Giant.** [volcano.js](squiggle-builds/scripts/volcano.js) identifies the vent and launch station from local blocks. The packer writes `scripts/volcanoPaths.js` from the same coordinates that carve the dry channels. The script fills and drains those cells while Bedrock handles motion along the railway.
- **Lost Pyramid.** A lever event can run the shrine section of the pyramid function without rebuilding the pyramid.

## How we check a change

The [Browser tests workflow](.github/workflows/browser-tests.yml) runs on pushes and pull requests and can also be started manually. Despite its name, it runs both full suites.

| Check | What it can tell us |
| --- | --- |
| Node tests in [tests/](tests/) | Simulated Bedrock APIs exercise construction, failure recovery, puzzle state and encounter logic. Pure maze tests check connectivity. |
| Python structure and [pack tests](tests/test_pack.py) | Inspect generated placements, orientations, routes, manifest, archive contents, command limits and reproducibility. A missing step can be detected without starting Minecraft. |
| [Playwright tests](tests/test_builder.py) | Chromium loads local HTML and images to check layout, downloads, the catalogue and generated commands. |
| [Headless Bedrock](#headless-bedrock) | A real game server runs commands and block updates. It can expose ladders breaking or crops dropping even when planned coordinates look correct. |
| [Manual playtests](DEVELOPMENT.md#manual-device-checks) | Check installation, upgrades, multiplayer, visibility, navigation, combat and how the builds feel to play. |

### Headless Bedrock

The [Bedrock Dedicated Server workflow](.github/workflows/bds.yml) is manually dispatched on a selected branch. It rebuilds the pack on Ubuntu. [run.py](tools/bds/run.py) downloads the official server, creates a disposable world, activates the pack, runs the selected probe, captures logs and shuts down the server.

- **Replay** temporarily changes the extracted pack’s entry point to [probe.js](tools/bds/probe.js) to check script loading and compare a playerless command with a fixed house replay. The replay bypasses normal player selection.
- **Player** uses [player.js](tools/bds/player.js) and a simulated player to invoke the public house function. The simulated-player modes use a separate test companion and Beta APIs in the disposable world only.
- **Diagnostics** runs one chosen build, samples changed blocks and watches for dropped items. A green run means the observation completed. Read the counts and error lines. Zero changed blocks is inconclusive, and a dry test site cannot establish underwater behaviour.
- **Ladders** checks Atlantis ladder placement. **Dungeon** exercises two sites, the encounter, vault and shortcut. The test defeats the King through the API, so combat still needs a player.
- **Rollercoaster** checks two automatic rides and station stops.
- **UFO** checks the gadget and the round trip in Survival.
- **Volcano** checks two Survival trips around the crater, including a delayed departure and automatic lava cleanup. Check the spectacle separately on a device.

During development, target checks to the change. Before release, run the full suites, diagnostics for every public build and all other probe modes. Record the tested commit, pack checksum, server version, findings and manual checks separately. See [AGENTS.md](AGENTS.md#testing) for the release checklist and [the BDS guide](tools/bds/README.md) for interpreting individual results.
