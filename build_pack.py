"""Package the Squiggle Builds behaviour pack using only the standard library."""

import json
import re
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import atlantis
import bunker
import dungeon
import maze
import arena
import treehouse
import rollercoaster
import bridge
import cottage
import ufo
import volcano
import castle
import village
from bed_structure import bed_structure, flower_structure, door_structure
from pyramid import generate as pyramid_commands, shrine_commands

POTS = {"squiggle:pot_" + plant: plant for plant in ("poppy", "cornflower")}
DOORS = ("squiggle:door_left", "squiggle:door_right")

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "squiggle-builds"
DOWNLOAD = ROOT / "downloads" / "SquiggleBuilds.mcpack"


# Source X at the near edge (Z=3) aligned with the player's path.
# Bridge and parkour instead run along +X, with their approach at Z=5.
APPROACH = {
    "castle": 0, "maze": 0, "pyramid": 34, "bunker": 0,
    "skyscraper": 13, "dungeon": 0, "treehouse": 0, "atlantis": 0, "arena": 0, "rollercoaster": 0, "ufo": 0, "volcano": 0,
    "house": 17, "village": 0,
}

# Forward unit vector and inclusive Bedrock yaw filters. Exclude shared
# endpoints explicitly, so fractional angles have neither gaps nor overlaps.
DIRECTIONS = {
    (0, 1): "if entity @s[type=player,rym=-45,ry=45]",
    (-1, 0): "if entity @s[type=player,rym=45,ry=135] unless entity @s[rym=-45,ry=45]",
    (1, 0): "if entity @s[type=player,rym=-135,ry=-45] unless entity @s[rym=-45,ry=45]",
    (0, -1): "if entity @s[type=player] unless entity @s[rym=-135,ry=135]",
}


def point(tokens):
    if len(tokens) != 3 or not all(t.startswith("~") for t in tokens):
        raise ValueError(tokens)
    return tuple(int(t[1:] or 0) for t in tokens)


def commands(path, offset=(0, 0, 0)):
    """Flatten shared template calls before rotating their absolute template points."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if path.stem == "pyramid":
        lines = pyramid_commands()
    if path == SOURCE / "functions" / "house.mcfunction":
        lines = [*cottage.generate(), *lines]
    if path.stem == "bridge":
        lines = [*bridge.generate(), *lines]
    yield from parse_commands(path, lines, offset)


def parse_commands(path, lines, offset=(0, 0, 0)):
    for line in lines:
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if parts[0] == "say":
            yield line
        elif (parts[:2] == ["execute", "positioned"] and parts[5:7] == ["run", "function"]
              and len(parts) == 8 and parts[7] in ("internal/tower", "internal/flight")):
            yield from commands(path.parent / (parts[7] + ".mcfunction"), point(parts[2:5]))
        elif len(parts) == 6 and parts[:2] == ["structure", "load"] and (parts[2] == "squiggle:beds_north" or parts[2] in POTS or parts[2] in DOORS):
            yield parts, offset
        elif len(parts) == 9 and parts[:2] == ["replaceitem", "block"] and parts[5] == "slot.container":
            yield parts, offset
        elif parts[0] in ("fill", "setblock"):
            yield parts, offset
        else:
            raise ValueError(line)


# Bedrock stair states point uphill. Source templates face along +Z.
STAIR_DIRECTIONS = ("east", "west", "south", "north")
SIGN_DIRECTIONS = ("north", "south", "west", "east")  # facing_direction 2..5
COMPASS = ("south", "west", "north", "east")
VECTORS = ((0, 1), (-1, 0), (0, -1), (1, 0))


def rotate_state(state, direction, block=None):
    turns = VECTORS.index(direction)
    if block in ("minecraft:rail", "minecraft:golden_rail"):
        code = int(re.fullmatch(r'\["rail_direction"=([0-9])\]', state)[1])
        for _ in range(turns):
            code = (1,0,5,4,2,3,7,8,9,6)[code]
        return f'["rail_direction"={code}]'
    if block == "minecraft:sticky_piston":
        # Horizontal piston codes differ from wall signs. 0 and 1 are vertical.
        code = int(re.fullmatch(r'\["facing_direction"=([0-5])\]', state)[1])
        sides = (2, 5, 3, 4)
        if code >= 2:
            code = sides[(sides.index(code) + turns) % 4]
        return f'["facing_direction"={code}]'
    if block == "minecraft:lever":
        wall = re.fullmatch(r'\["lever_direction"="(north|south|west|east)","open_bit"=false\]', state)
        if wall:
            facing = COMPASS[(COMPASS.index(wall[1]) + turns) % 4]
            return f'["lever_direction"="{facing}","open_bit"=false]'
        axes = ("north_south", "east_west")
        return f'["lever_direction"="up_{axes[turns % 2]}","open_bit"=false]'
    if block == "minecraft:unpowered_repeater":
        side, delay = re.fullmatch(
            r'\["minecraft:cardinal_direction"="([a-z]+)","repeater_delay"=([0-3])\]', state).groups()
        side = COMPASS[(COMPASS.index(side)+turns) % 4]
        return f'["minecraft:cardinal_direction"="{side}","repeater_delay"={delay}]'
    if state == '["torch_facing_direction"="top"]':
        return state
    if block == "minecraft:farmland" and state == '["moisturized_amount"=7]':
        return state
    if block == "minecraft:spruce_slab" and state == '["minecraft:vertical_half"="top"]':
        return state
    # Persistent leaves, hanging lanterns and mature vines have no horizontal facing.
    if state in ('["persistent_bit"=true,"update_bit"=false]', '["hanging"=true]',
                 '["growing_plant_age"=25]'):
        return state
    # Bed direction points from foot to head in COMPASS order.
    bed = re.fullmatch(r'\["direction"=([0-3]),"head_piece_bit"=(true|false),"occupied_bit"=false\]', state)
    if bed:
        facing = (int(bed[1]) + turns) % 4
        return f'["direction"={facing},"head_piece_bit"={bed[2]},"occupied_bit"=false]'
    axis = re.fullmatch(r'\["pillar_axis"="([xz])"\]', state)
    if axis:
        rotated = {"x": "z", "z": "x"}[axis[1]] if turns % 2 else axis[1]
        return f'["pillar_axis"="{rotated}"]'
    stairs = re.fullmatch(r'\["weirdo_direction"=([0-3]),"upside_down_bit"=(true|false)\]', state)
    cardinal = re.fullmatch(r'\["minecraft:cardinal_direction"="(north|south|east|west)"\]', state)
    sign = re.fullmatch(r'\["facing_direction"=([2-5])\]', state)
    if sign:
        facing = SIGN_DIRECTIONS[int(sign[1])-2]
    elif stairs:
        facing = STAIR_DIRECTIONS[int(stairs[1])]
    elif cardinal:
        facing = cardinal[1]
    else:
        raise ValueError(f"Unsupported directional state: {state}")
    rotated = COMPASS[(COMPASS.index(facing) + turns) % 4]
    if sign:
        return f'["facing_direction"={SIGN_DIRECTIONS.index(rotated)+2}]'
    if stairs:
        return f'["weirdo_direction"={STAIR_DIRECTIONS.index(rotated)},"upside_down_bit"={stairs[2]}]'
    return f'["minecraft:cardinal_direction"="{rotated}"]'


def oriented(name, command, direction):
    parts, (ox, oy, oz) = command
    dx, dz = direction

    def transform(coords):
        x, y, z = point(coords)
        x, z = x + ox, z + oz
        if name in ("bridge", "parkour"):
            forward, left = x - 3 + (1 if name == "bridge" else 3), 5 - z
        else:
            forward, left = z, x - APPROACH[name]
        if forward < 1:
            raise ValueError(f"{name} crosses the player's position")
        return dx * forward + dz * left, y + oy, dz * forward - dx * left

    if parts[0] == "replaceitem":
        pos = transform(parts[2:5])
        return " ".join([*parts[:2], *(f"~{n}" for n in pos), *parts[5:]])
    if parts[0] == "structure":
        if parts[2] in DOORS:
            pos = " ".join(f"~{n}" for n in transform(parts[3:]))
            return f"structure load {parts[2]} {pos} {90*VECTORS.index(direction)}_degrees"
        if parts[2] in POTS:
            return " ".join([*parts[:3], *(f"~{n}" for n in transform(parts[3:]))])
        # Load from the minimum corner even when a quarter turn reverses an axis.
        x, y, z = point(parts[3:])
        first = transform(parts[3:])
        last = transform([f"~{x+1}", f"~{y}", f"~{z+1}"])
        corner = " ".join(f"~{v}" for v in map(min, first, last))
        # The pillows face back towards the player in both templates.
        facing = COMPASS[VECTORS.index((-dx, -dz))]
        return f"structure load squiggle:beds_{facing} {corner}"

    start = transform(parts[1:4])
    if parts[0] == "fill":
        end = transform(parts[4:7])
        coords = tuple(map(min, start, end)) + tuple(map(max, start, end))
    else:
        coords = start
    args = parts[1 + len(coords):]
    if args[-1].startswith("["):
        # The bridge template faces east (+X), a quarter turn from +Z.
        args[-1] = rotate_state(args[-1], (-dz,dx) if name == "bridge" else direction, args[0])
    return " ".join([parts[0], *(f"~{v}" if v else "~" for v in coords), *args])


def pyramid_function(path):
    # Check for a fresh invocation before any heading can clear its tag.
    # The loader calls this same public function with one heading armed.
    lines = [path.read_text().strip(), *shrine_commands()]
    lines.append("execute if entity @s[type=player,tag=sq_shrine] run tag @s remove sq_shrine")
    # Keep the beta's four fixed headings. Looking around during loading
    # must never redirect placements outside the requested chunks.
    template = list(commands(path))
    for heading, direction in zip(COMPASS, VECTORS):
        tag = f"sq_pyramid_{heading}"
        guard = f"execute if entity @s[type=player,tag={tag}] run "
        lines.extend(guard + oriented("pyramid", cmd, direction) for cmd in template)
        # Acknowledge only after the last placement and all foundation corners
        # are present. A missing acknowledgement takes the loader's failure path.
        dx, dz = direction
        checks = [f"if block ~{36*dx} ~10 ~{36*dz} minecraft:beacon"]
        for side in (-30, 30):
            for ahead in (3, 63):
                x, z = dx*ahead + dz*side, dz*ahead - dx*side
                checks.append(f"if block ~{x} ~-1 ~{z} minecraft:sandstone")
        lines.append(f"execute if entity @s[type=player,tag={tag}] {' '.join(checks)} run tag @s remove {tag}")
    return ("\n".join(lines)+"\n").encode()


def bunker_function(path):
    plans = {"base": (bunker.generate(), bunker.checks())}
    for rise in range(8):
        plans[f"entry{rise}"] = (bunker.approach(rise), [(0, rise, 1, "smooth_stone"),
                                                         (2, min(rise, 1)+2, 10, bunker.LIGHT)])
    plans["plant"] = (bunker.planting(), [(7, 2, 24, "wheat"), (10, 2, 29, "carrots")])
    return phased_function(path, plans)


def phased_function(path, plans):
    name = path.stem
    variants = [(layout, facing, vector) for layout in plans
                for facing, vector in zip(COMPASS, VECTORS)]
    exclusions = ",".join(f"tag=!sq_{name}_{layout}_{facing}" for layout, facing, _ in variants)
    lines = [path.read_text().strip().replace("{exclusions}", exclusions)]
    for layout, facing, vector in variants:
        commands, checks = plans[layout]
        tag = f"sq_{name}_{layout}_{facing}"
        guard = f"execute if entity @s[type=player,tag={tag}]"
        for cmd in parse_commands(path, commands):
            lines.append(f"{guard} run {oriented(name, cmd, vector)}")
        dx, dz = vector
        for x, y, z, block in checks:
            guard += f" if block ~{dx*z+dz*x} ~{y} ~{dz*z-dx*x} minecraft:{block}"
        lines.append(f"{guard} run tag @s remove {tag}")
    return ("\n".join(lines)+"\n").encode()


PHASED = {module.__name__: module.plans for module in (atlantis, dungeon, arena, treehouse, maze, rollercoaster, ufo, volcano, village, castle)}


def pack_content(path, manifest):
    if path.suffix == ".mcfunction" and path.stem in PHASED:
        return phased_function(path, PHASED[path.stem]())
    if path.name == "bunker.mcfunction":
        return bunker_function(path)
    if path.name == "manifest.json":
        return (json.dumps(manifest, indent=2) + "\n").encode()
    if path.stem == "pyramid":
        return pyramid_function(path)
    if path.suffix == ".js":
        return path.read_bytes()
    if path.stem == "help":
        return path.read_bytes().replace(b"{pack_name}", manifest["header"]["name"].encode())
    lines = []
    for command in commands(path):
        if isinstance(command, str):
            lines.append("execute if entity @s[type=player] run " + command)
        else:
            for direction, condition in DIRECTIONS.items():
                lines.append(f"execute {condition} run {oriented(path.stem, command, direction)}")
    return ("\n".join(lines) + "\n").encode()


def build_pack():
    manifest = json.loads((SOURCE / "manifest.json").read_bytes())
    header = manifest["header"]
    header["name"] += " " + ".".join(map(str, header["version"]))
    functions = sorted((SOURCE / "functions").glob("*.mcfunction"))
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        scripts = sorted((SOURCE / "scripts").glob("*.js"))
        for path in [SOURCE / "manifest.json", *functions, *scripts]:
            # ZipInfo defaults to a fixed timestamp and uncompressed storage.
            # Ignore local file permissions and platform differences as well.
            entry = ZipInfo(path.relative_to(SOURCE).as_posix())
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, pack_content(path, manifest))
        # Runtime release follows exactly the six channels carved by the plan.
        paths = list(volcano.channels())
        archive.writestr(ZipInfo("scripts/volcanoPaths.js"),
                         "export const channels = " + json.dumps(paths) + ";\n")
        for hinge, name in enumerate(DOORS):
            entry = ZipInfo("structures/" + name.replace(":", "/") + ".mcstructure")
            entry.create_system = 3
            archive.writestr(entry, door_structure(hinge))
        for name, plant in POTS.items():
            entry = ZipInfo("structures/" + name.replace(":", "/") + ".mcstructure")
            entry.create_system = 3
            archive.writestr(entry, flower_structure(plant))
        for direction, facing in enumerate(COMPASS):
            entry = ZipInfo(f"structures/squiggle/beds_{facing}.mcstructure")
            entry.create_system = 3
            archive.writestr(entry, bed_structure(direction))
    return output.getvalue()


if __name__ == "__main__":
    DOWNLOAD.parent.mkdir(exist_ok=True)
    DOWNLOAD.write_bytes(build_pack())
    print(DOWNLOAD)
