# Pyramid loading experiment

Standalone test only. Use a disposable flat Creative Overworld with cheats
and only this behaviour pack enabled. Keep simulation distance unchanged.
Requires a recent Bedrock with stable @minecraft/server 2.6.0 or compatible.
Leave experiments off. This tests a scripting option outside issue #47.

Stand still on level ground with 30 blocks free either side, 3–63 ahead
and clear sky. The build replaces the surface and clears 38 blocks above it.
Run `/function pyramid`. Look for the loading and release messages. Inspect
both rear corners and the sanctuary floor, then test the switches and beam.
Repeat on fresh sites facing different directions. Record game version,
simulation distance, messages, wait time and any gaps. Use a single player.

The previous command-only build sometimes lost rear corners and floors.
This beta waits for a temporary pack-specific ticking area before running the
same placements. It does not change world settings. The release message
confirms the function reached its end and cleanup ran. Individual commands
can still fail. A pending API promise blocks further requests until it settles
or the world is closed. Larger sites are subject to pack chunk capacity.

From the repo root run `python -B -m beta.build` and `node beta/test.mjs`.
The Node test simulates the API. Actual loading and redstone require Bedrock.

## Beta 1 playtest

The owner tested five placements in Bedrock with build 8b5f046. All five
pyramids were intact, all puzzles worked and there was no noticeable delay.
Device, game version, headings and simulation distance were unspecified.
Larger builds and temporary area cleanup still need independent verification.
