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

[Download Instant Builds 1.1.0](https://squiggledoctopus.github.io/minecraft-builder/downloads/InstantBuilds.mcpack)
after this version is published to GitHub Pages. For review, use
`downloads/InstantBuilds.mcpack` from this branch. The [original test download](PaulCraft.mcpack)
remains unchanged. The pack works separately from the browser command generator.

### Install and update

1. Back up your worlds. Open the downloaded `.mcpack` with Minecraft Bedrock and wait for the import result.
2. Create a disposable Creative world. In its settings, open **Behaviour Packs → My Packs**, select **Instant Builds** and activate it. Check the active packs before entering the world.
3. Enable cheats in the test world and make sure you have command permissions. Cheats may disable achievements.
4. Type `/function help` in chat, then try one command from the table in a clear area. Commands can overwrite builds, clear terrain and leave partial structures if they fail.

To test an update, start with the original 1.0.0 pack installed in a test world,
close the world and import 1.1.0. The pack and module retain their UUIDs so Bedrock
can recognise the update. Check that Instant Builds is active for that world,
reactivate it if needed and verify that `/function help` works. The two downloads
share an identity, so do not expect to install them side by side.

### Placement

Run from player chat. All six builds start at X +3 east and Z +3 south of the
player, independent of facing. Y 0 is foot level. These are inclusive bounds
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

The bridge runs east with its deck at Y −1. The bunker's scaffolding reaches
foot level at X +5, Z +5. Check underground and overhead before building.
World height and loaded chunks can limit placement. A completion message alone
does not confirm that every command succeeded.

### Build and test

Edit `instant-builds/manifest.json` and the plain function files in
`instant-builds/functions/`. Keep both UUIDs stable and bump both version
arrays together for releases. From the repository root with Python 3.12, run

```sh
python build_pack.py
python -m unittest discover -s tests -p 'test_pack.py' -v
```

These steps use only the standard library. Commit the rebuilt download with
the source. GitHub Actions runs the pack tests alongside the browser tests
and compares a fresh in-memory build with the committed archive.

### Manual device checks

Repeat the fresh install and update steps on both an Android phone and an
Amazon Fire tablet. Record the device, Minecraft version and any import errors.
Confirm the help warning and all six names. Run each build in a separate clear
area, check its position against the table, inspect the structure and messages,
then reopen the world and check activation again.

Real-device testing of 1.1.0 is pending. Only the original pack was tested on
Pixel and Fire. Realm and PS5 compatibility remain unverified.
