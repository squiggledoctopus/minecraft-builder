# Minecraft Builder

[Open Minecraft Builder](https://squiggledoctopus.github.io/minecraft-builder/) or open `index.html` locally. The entire unofficial Squiggledoctopus tool runs in the browser without dependencies or a Minecraft connection. It is not affiliated with Mojang or Microsoft.


## Using the commands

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

GitHub Actions runs the Chromium tests on every push and pull request. You can also run Browser tests manually from the Actions tab once the workflow is on main.

Run these commands from the repository root in a Python virtual environment.

```sh
python -m pip install playwright
python -m playwright install chromium
python -m unittest discover -s tests -v
```

The tests open the local HTML file directly. To use an existing Chromium installation, skip the browser installation and set `CHROMIUM_PATH` to its executable path.

## Instant Builds for Bedrock

[Download Instant Builds 1.3.1](https://squiggledoctopus.github.io/minecraft-builder/downloads/InstantBuilds.mcpack)
after this version is published to GitHub Pages. For review, use
`downloads/InstantBuilds.mcpack` from this branch. The [original test download](PaulCraft.mcpack)
remains unchanged. The pack works separately from the browser command generator.

### Install and update

1. Back up your worlds. Open the downloaded `.mcpack` with Minecraft Bedrock and wait for the import result.
2. Create a disposable Creative world. In its settings, open **Behaviour Packs → My Packs**, select **Instant Builds** and activate it. Check the active packs before entering the world.
3. Enable cheats in the test world and make sure you have command permissions. Cheats may disable achievements.
4. Type `/function help` in chat, then try one command from the table in a clear area. Commands can overwrite builds, clear terrain and leave partial structures if they fail.

### Updating or removing a pack

The header and module UUIDs have stayed the same since PaulCraft 1.0.0,
including the latest patch, 1.3.1. Bedrock has shown multiple versions
on a device even with matching UUIDs. Before removing anything, check where
duplicates appear and which version is active. The new help message starts
with **Instant Builds 1.3.1**.

1. Back up affected worlds and exit them. Download the new file once. Copies
   in **Downloads** are installers. Deleting a file there leaves the installed
   pack and world settings alone.
2. Open the new file with Minecraft. Check the import result and look under
   **Settings → Storage → Behaviour Packs** for installed copies. Menu labels
   vary by device. If only the new version is installed, skip to step 4.
3. If the import fails as a duplicate or multiple versions remain, edit each
   affected world and deactivate the old entry under **Behaviour Packs → Active**.
   In Minecraft's Storage screen remove only the old Instant Builds or PaulCraft
   pack. If the versions are indistinguishable, deactivate the affected entries, remove the old
   pack copies and reimport the new file once. Keep your worlds and backups.
4. In each world's settings activate just the new pack. Reopen a test world
   and check that `/function help` lists 13 builds including `/function house`
   and the water instructions. Removing a pack does not undo previous builds.

### Placement

Run from player chat. All thirteen builds extend east (+X) and south (+Z),
starting at least three blocks along each axis, independent of facing. The
offsets below are relative to the block at your feet. Use flat, clear land
with a walkable approach at foot level for land builds. Keep
the whole area loaded, within world height limits and clear of other players,
fluids and falling blocks. For the underwater base see the depth rules below.

Y 0 is foot level. These are inclusive bounds
of the commands, including air, foundations, roofs and supports. They describe
the area to check, not a guarantee of clearance or a count of solid blocks.

| Command | Size X × Y × Z | X offsets | Y offsets | Z offsets |
| --- | --- | --- | --- | --- |
| `/function castle` | 27 × 13 × 27 | +3…+29 | −1…+11 | +3…+29 |
| `/function maze` | 19 × 4 × 19 | +3…+21 | −1…+2 | +3…+21 |
| `/function pyramid` | 21 × 11 × 21 | +3…+23 | −1…+9 | +3…+23 |
| `/function bunker` | 15 × 7 × 15 | +3…+17 | −6…0 | +3…+17 |
| `/function bridge` | 25 × 7 × 5 | +3…+27 | −5…+1 | +3…+7 |
| `/function skyscraper` | 13 × 32 × 13 | +3…+15 | −1…+30 | +3…+15 |
| `/function parkour` | 22 × 7 × 11 | +3…+24 | −1…+5 | +3…+13 |
| `/function dungeon` | 21 × 6 × 21 | +3…+23 | −1…+4 | +3…+23 |
| `/function treehouse` | 15 × 17 × 18 | +3…+17 | −1…+15 | +3…+20 |
| `/function arena` | 19 × 7 × 19 | +3…+21 | −1…+5 | +3…+21 |
| `/function underwater` | 13 × 14 × 27 | +3…+15 | −8…+5 | +3…+29 |
| `/function house` | 7 × 5 × 7 | +3…+9 | −1…+3 | +3…+9 |
| `/function village` | 23 × 8 × 24 | +3…+25 | −2…+5 | +3…+26 |

The bridge runs east with its deck at Y −1. The bunker's scaffolding reaches
foot level at X +5, Z +5. Check underground and overhead before building.
World height and loaded chunks can limit placement. A completion message alone
does not confirm that every command succeeded.

### Underwater placement

1. Find still, open water at least eight blocks deep across the footprint.
   Leave six blocks of clear air above the surface. Avoid plants, currents
   and nearby water sources higher than the surface.
2. Place a full solid block in the top layer of water. Its top should line
   up with the water surface. Stand on it with dry feet before running
   `/function underwater`. The top water blocks must be one block below
   your feet (Y −1). Swimming or diving changes the build height.
3. From that spot go nine blocks east and three south to the wooden dock.
   Approach from the north, step up onto gold between the two light columns
   and go south through the dip. Climb to the glowing ridge and descend
   the inner steps to the room. Reverse the route to leave.

The pack fills the shell solid, carves the interior and opens the entrance
last. In the covered dip the highest air block is at Y 0. Crossing the ridge
requires reaching Y +2. This is designed to stop water flowing in through
the doorway, even if the outer steps flood. It cannot stop water introduced
inside the room or through a damaged shell.

For a **submerged entrance test**, use Creative mode in a disposable world.
Stand on the seabed with at least six water blocks overhead and clear the
entire footprint of anything valuable. The base always uses your feet as
its reference, so the floor will be eight blocks below the seabed and the
windows may face solid ground. To keep the room out of the seabed, use a
temporary platform at least eight blocks off the bottom in deeper water.
Expect to swim through the outer dip. Check that the inner stairs and room
stay dry after settling and reloading. Deep placement is experimental.

### Build and test

Edit `instant-builds/manifest.json` and the plain function files in
`instant-builds/functions/`. Keep both UUIDs stable and bump both version
arrays together for releases. From the repository root with Python 3.12, run

```sh
python build_pack.py
python -m unittest discover -s tests -p 'test_pack.py'
python -m unittest discover -s tests -p 'test_structures.py' -v
```

These commands use only the Python standard library.
The packager expands the shared cottage commands into the public house and
village functions. Install the built archive. The source-only helper is
excluded from the download so it cannot appear in autocomplete.

Commit the rebuilt download with
the source. GitHub Actions runs the pack tests alongside the browser tests
and compares a fresh in-memory build with the committed archive.

### Manual device checks

Repeat the fresh install and update steps on both an Android phone and an
Amazon Fire tablet. Record the device, Minecraft version and any import errors.
Confirm the help warning and all thirteen public names. Run each build in a separate clear
area, check its position against the table, inspect the structure and messages,
then reopen the world and check activation again.

Check these routes on both devices before accepting the new builds.

- **Parkour** — Start on emerald and jump east across wide pads. Turn south at the lights, then west across single diamond blocks to gold. Complete all 13 intermediate pads without flying. Try a missed jump and walk back along the grass.
- **Dungeon** — Enter at X +7 on the north wall. Follow the lit halls to the south exit. Look behind the northeast room’s pillar for a turning passage and open the empty treasure chest.
- **Treehouse** — Climb the wooden steps south from X +10, Z +3. Enter the cabin, walk out to the fenced west lookout and return. Check the canopy remains after reloading.
- **Arena** — Enter through the north opening, try the floor with a friend and climb both sets of spectator steps in the south corners. Check the view over the glass and lighting after dark. No mobs are summoned. Normal world spawning rules still apply.
- **Underwater** — Walk south down the stairs and back up without flying. Wait for water to settle and verify that the landing, every step and the room are dry with no flowing water. Save, reload, wait again and repeat the walk and leak check.
- **House** — Check that only `house` appears for the cottage in autocomplete. Stand on flat ground and run `/function house`. Check the starting column is untouched, enter from the north at X +6 and try the chest and crafting table.
- **Village** — Follow both streets to all four houses, open each chest and use each crafting table. Walk around the well and check the wheat beds and irrigation.

Static tests model commanded blocks and basic walking clearance. They cannot
verify Bedrock parsing, jump timing, fluid updates or device performance.
The owner reported water ingress and multiple installed versions on 1.3.0.
Android and Fire acceptance for 1.3.1 is pending. Realm and PS5 compatibility
remain unverified.
