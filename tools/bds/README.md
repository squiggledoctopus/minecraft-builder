# Headless Bedrock feasibility probe

**Confirmed on GitHub Actions Ubuntu 24.04 with official BDS 1.26.71.1.**
The [first successful run](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51784719893)
and [repeat](https://github.com/squiggledoctopus/minecraft-builder/actions/runs/51784790855)
used manual dispatch on an isolated branch through the existing workflow.
The standalone workflow still needs registration on the default branch.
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
before manual dispatch. Once available, open **Actions → Bedrock server
feasibility → Run workflow**. Leave version blank to discover stable Linux
BDS or enter the four-part version from the
[official download page](https://www.minecraft.net/en-us/download/server/bedrock)
if discovery fails. Review the Minecraft server terms there before running.
The workflow uses Ubuntu 24.04, Python 3 and curl. No client, bot, preview
API or extra package installation is required by the harness.

For local investigation on compatible Linux, run `python3 build_pack.py`
then `python3 tools/bds/run.py` from the root with the usual BDS ports free.
The optional environment variable is `BDS_VERSION`. Use a disposable machine.
BDS can listen on network ports. The probe enables the allowlist and disables
LAN discovery. The server and world live in a temporary directory.
Local logs remain in `bds-logs/`. Keep them out of commits.

## Reading the evidence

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
