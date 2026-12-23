"""Run python -m beta.build from the repository root."""
import json
from zipfile import ZipFile, ZipInfo

from build_pack import DOWNLOAD, SOURCE, commands, oriented

OUTPUT = DOWNLOAD.with_name("SquigglePyramidBeta.mcpack")
MANIFEST = {
    "format_version": 2,
    "header": {
        "name": "Squiggle Builds – Pyramid Loading Beta 1",
        "description": "Standalone pyramid test by SquiggleDoctopus",
        "uuid": "f40bca87-c687-49ff-bfc2-c58dae335aa9",
        "version": [0, 1, 0],
        "min_engine_version": [1, 26, 10],
    },
    "modules": [
        {"type": "data", "uuid": "90251ddf-ce27-4417-aecd-387302a90fa1", "version": [0, 1, 0]},
        {"type": "script", "language": "javascript", "entry": "scripts/main.js",
         "uuid": "0023297c-c9c1-4bf1-afc9-ad36c64a21fd", "version": [0, 1, 0]},
    ],
    "dependencies": [{"module_name": "@minecraft/server", "version": "2.6.0"}],
}


def build():
    template = list(commands(SOURCE / "functions/pyramid.mcfunction"))
    with ZipFile(OUTPUT, "w") as pack:
        pack.writestr(ZipInfo("manifest.json"), json.dumps(MANIFEST, indent=2))
        pack.writestr(ZipInfo("scripts/main.js"), (SOURCE.parent / "beta/main.js").read_bytes())
        pack.writestr(ZipInfo("functions/pyramid.mcfunction"),
                      "execute as @s[type=player] run scriptevent squiggle:pyramid start\n")
        for heading, direction in enumerate([(0, 1), (-1, 0), (0, -1), (1, 0)]):
            tag = f"sq_beta_build_{heading}"
            lines = [f"execute if entity @s[type=player,tag={tag}] run {oriented('pyramid', cmd, direction)}"
                     for cmd in template if not isinstance(cmd, str)]
            lines.append(f"tag @s remove {tag}")
            pack.writestr(ZipInfo(f"functions/sq_beta/site{heading}.mcfunction"), "\n".join(lines)+"\n")


if __name__ == "__main__":
    build()
