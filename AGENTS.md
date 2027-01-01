# AGENTS.md

## Project overview

Minecraft Builder is a free, unofficial Minecraft Bedrock tool by SquiggleDoctopus, hosted on GitHub Pages.

The repository contains two products:

- **Minecraft Builder:** A browser-based generator for Minecraft building commands.
- **Squiggle Builds:** A downloadable behaviour pack providing ready-made structures through `/function` commands.

Live site: https://squiggledoctopus.github.io/minecraft-builder/

## Repository map

- `index.html` — Website, styling and command generator.
- `squiggle-builds/` — Behaviour pack source, manifest and functions.
- `build_pack.py` — Deterministic pack generation and helper expansion.
- `downloads/SquiggleBuilds.mcpack` — Generated downloadable artifact.
- `tests/` — Browser, packaging and structure tests.
- `.github/workflows/` — CI pipeline.
- `README.md` — Player guide and placement bounds.
- `DEVELOPMENT.md` — Build instructions, diagnostics and manual playtests.

## Engineering principles

- Keep things simple, lightweight and maintainable.
- Prefer vanilla HTML, CSS, JavaScript and Python standard libraries.
- Avoid unnecessary frameworks, dependencies and infrastructure.
- Preserve mobile usability.
- Reuse existing code where practical.
- Keep changes focused on the requested scope.
- Maintain anonymous SquiggleDoctopus branding. Do not introduce personal information.
- Do not imply official affiliation with Minecraft, Mojang or Microsoft.

## Minecraft Builder

- Target Minecraft Bedrock Edition, not Java Edition.
- Generate commands without executing them.
- Respect the 32,768-block limit per fill command.
- Validate dimensions and materials.
- Preserve clear placement instructions, clipboard functionality and safety warnings.
- Retain existing analytics unless explicitly requested otherwise.

## Squiggle Builds

Brand: **Squiggle Builds**

Tagline: **Big builds. Tiny commands.**

- Use Bedrock-compatible commands and vanilla blocks.
- Keep public function names short, descriptive and stable.
- Place structures relative to the invocation position.
- Snap player yaw to the nearest cardinal, ignoring pitch. Start three blocks ahead, except the bridge and bunker path one block ahead.
- Avoid modifying the player's starting column.
- Document inclusive construction bounds and terrain requirements.
- Prioritise playable, accessible structures over purely decorative geometry.
- Package only public build functions and help. Bedrock lists nested function files in autocomplete. Expand helpers and directional variants into their public function at build time and test the archive’s complete function list.
- Keep the website catalogue, help function, manifest and documentation consistent with available public functions.
- Do not advertise unfinished or removed structures.

### Construction architecture

- Minecraft functions define the structures. Python generates and rotates placements, then packages the functions and scripts deterministically. Keep block geometry and puzzle logic out of JavaScript.
- Use JavaScript for shared construction loading and focused event-driven interactions such as the dungeon encounter. The pyramid, maze, Atlantis, dungeon, arena, treehouse, rollercoaster, UFO, volcano, village and bunker share the loader. Use world height limits for bunker placement without terrain screening. Keep smaller builds on their existing command path.
- The Living Labyrinth is a focused exception. JavaScript generates and validates seeded connectivity before placement and cuts only the corresponding corridor openings. Python generates all fixed architecture and mechanisms. Use local blocks for seal state and event-driven interactions, with no background polling.
- Use stable Bedrock APIs without experiments. Verify the minimum engine version against Mojang's release metadata and assess compatibility across the whole pack.
- Capture the invoking player's position, dimension and heading before waiting. Load only intersecting chunks, verify readiness before writing, and release promptly. Avoid background loops and permanent ticking areas.
- Serialize requests, bound the wait, isolate request IDs and clean up on errors, disconnects and late resolution. A timed-out request must never build or release another request's area.
- Quiet success means no unnecessary technical logging. Every structure gives one friendly player message after successful construction, following `Squiggle Builds: <name> complete!` with at most one short, spoiler-free invitation. Leave walkthroughs and construction details out of completion messages.
- For asynchronous builds, wait for the placement acknowledgement. Never announce completion on dispatch, failure, cancellation, timeout or late resolution. Give concise, actionable player errors.
- Direct diagnostics to Minecraft’s native Content Log. Keep debug details opt-in. Never log player data, add telemetry or change global game settings to suppress Minecraft’s own command feedback.
- Exercise loading, rotation, failure and cleanup paths. Confirm real engine behaviour separately from simulated API tests.

## Packaging and releases

- Treat source files as authoritative.
- Never manually edit the generated `.mcpack`.
- Rebuild the pack after source changes.
- Preserve reproducible packaging.
- Keep the manifest UUIDs stable after public release.
- Keep header and module versions consistent.
- Keep the source name unversioned. Generate the Minecraft display name and help label from the manifest header version (Squiggle Builds X.Y.Z). Keep the website brand and download filename unversioned. Show the packaged manifest version beside the download button. Update it only when the pack version changes.
- Change release versions deliberately, not for every commit.
- Preserve the existing public download URL unless explicitly requested otherwise.

## Testing

During development, target checks to the change and any shared systems it affects.

Before every Squiggle Builds release, run the full regression suite on the candidate:

1. Rebuild the pack, verify byte-for-byte regeneration, run the full Node and Python suites (including browser tests) and check CI.
2. Use the [Bedrock Dedicated Server workflow](tools/bds/README.md) to run `diagnostics` once for **every public build command** in the candidate, including unchanged builds. Also run every other probe mode (currently `rollercoaster`, `ufo`, `volcano`, `dungeon`, `ladders`, `player` and `replay`).
3. Review the logs even on green runs. Investigate errors, dropped items and inconclusive placement samples. Record the candidate commit, pack SHA-256, server version, run links, findings and any missing checks in the release PR. Keep manual acceptance results separate.

Build the behaviour pack:

```sh
python build_pack.py
```

Install browser test dependencies if necessary:

```sh
python -m pip install playwright
python -m playwright install chromium
```

Run the complete test suite:

```sh
node --test tests/*.test.mjs
python -m unittest discover -s tests -v
```

- Preserve existing regression coverage.
- Add tests for new functionality and bug fixes.
- Validate generated pack contents and reproducibility.
- Test structural geometry, bounds and accessibility where practical.
- Check browser changes at mobile and desktop widths.
- Never weaken tests merely to make them pass.

Static geometry tests do not establish actual Minecraft runtime behaviour. They cannot fully verify command parsing, fluid physics, block updates or gameplay.

Clearly distinguish automated verification from manual device testing. Do not claim compatibility that has not been established.

When the owner reports a successful or failed playtest, reconcile the product copy and record the actual scope in the README testing section or dedicated test notes. Keep evidence, manual acceptance status, unverified devices and versions, and engineering limitations there. Never infer coverage of other devices, headings or releases. Remove obsolete pending-test wording for confirmed features.

## User experience

- Keep `/function help` readable on mobile. Show each public build command once with a short, inviting description on the same line. Include one overwrite and backup warning and only essential placement tips. Leave out measurements, counts, puzzle solutions and walkthroughs.
- Keep the website playful, compact and easy to understand.
- Lead with flagship experiences. Give each build its command and a short description of what players can do. Include site guidance only when it materially affects play or safety.
- Keep dimensions, offsets and technical placement details in the README. Keep engineering and verification notes in DEVELOPMENT.md. Avoid repeating either on the public site.
- Make downloads and installation straightforward.
- Keep detailed instructions collapsible where appropriate.
- Give one visible warning about overwriting blocks, backups and the effect of cheats on achievements. Link to it from the generator.
- Do not claim direct installation support on consoles.
- Describe the available product in straightforward player language on the website, in installation instructions and in release descriptions. Keep internal progress, pending tests and developer commentary out of this copy.
- Keep safety, compatibility requirements and known limitations affecting play visible. Distinguish the behaviour pack from the browser generator and Realm play from direct installation.

## Development workflow

1. Read the issue or request as the specification.
2. Inspect relevant existing code, documentation and tests.
3. Produce a proportionate implementation plan.
4. Implement the smallest coherent change.
5. Update relevant tests and documentation.
6. Rebuild generated artifacts when affected.
7. Run tests and report actual results.
8. Open a PR when requested.

Document assumptions, limitations and outstanding manual verification.

Do not silently expand scope or merge PRs without instruction.

## Definition of done

- Acceptance criteria satisfied.
- For every user-visible feature or release change, review the affected website, in-game help, README and distribution notes together. Correct only affected stale claims, contradictions, obsolete warnings and incorrect feature or version references. Check that the generator and pack remain distinct and players can readily find current safety and compatibility limits.
- Existing functionality preserved unless intentionally changed.
- Relevant tests passing.
- Generated artifacts match source.
- Documentation and website content remain accurate.
- Manual testing limitations clearly identified.
