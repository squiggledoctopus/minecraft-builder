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
- `README.md` — Usage, technical details and manual testing instructions.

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
- Snap player yaw to the nearest cardinal, ignoring pitch. Start three blocks ahead, except the bridge one block ahead.
- Avoid modifying the player's starting column.
- Document inclusive construction bounds and terrain requirements.
- Prioritise playable, accessible structures over purely decorative geometry.
- Keep implementation helpers out of the distributed pack where possible. Use the existing build-time expansion mechanism.
- Keep the website catalogue, help function, manifest and documentation consistent with available public functions.
- Do not advertise unfinished or removed structures.

## Packaging and releases

- Treat source files as authoritative.
- Never manually edit the generated `.mcpack`.
- Rebuild the pack after source changes.
- Preserve reproducible packaging.
- Keep the manifest UUIDs stable after public release.
- Keep header and module versions consistent.
- Keep the source name unversioned. Generate the Minecraft display name and help label from the manifest header version (Squiggle Builds X.Y.Z). Keep the website brand and download filename unversioned.
- Change release versions deliberately, not for every commit.
- Preserve the existing public download URL unless explicitly requested otherwise.

## Testing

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

## User experience

- Keep the website playful, compact and easy to understand.
- Prefer simple language over technical jargon.
- Make downloads and installation straightforward.
- Keep detailed instructions collapsible where appropriate.
- Preserve warnings about overwriting blocks, cheats and achievements.
- Do not claim direct installation support on consoles.
- Treat Realm and console compatibility as unverified until tested.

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
- Existing functionality preserved unless intentionally changed.
- Relevant tests passing.
- Generated artifacts match source.
- Documentation and website content remain accurate.
- Manual testing limitations clearly identified.
