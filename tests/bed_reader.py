"""Read the actual little-endian NBT in packaged bed structures for geometry tests."""

from io import BytesIO
from struct import unpack
from zipfile import ZipFile
from pathlib import Path


def decode(data):
    stream = BytesIO(data)

    def string():
        size, = unpack("<H", stream.read(2))
        return stream.read(size).decode()

    def payload(kind):
        if kind == 1:
            return stream.read(1)[0]
        if kind == 3:
            return unpack("<i", stream.read(4))[0]
        if kind == 8:
            return string()
        if kind == 9:
            child, size = unpack("<Bi", stream.read(5))
            return [payload(child) for _ in range(size)]
        if kind == 10:
            result = {}
            while child := payload(1):
                name = string()
                result[name] = payload(child)
            return result
        raise ValueError(kind)

    assert payload(1) == 10 and string() == ""
    root = payload(10)
    assert not stream.read()
    return root


def expand_beds(line):
    if not line.startswith("structure load "):
        yield line
        return
    _, _, name, *coords = line.split()
    x, y, z = (int(value[1:] or 0) for value in coords[:3])
    with ZipFile(Path(__file__).resolve().parents[1] / "downloads/SquiggleBuilds.mcpack") as pack:
        root = decode(pack.read("structures/" + name.replace(":", "/") + ".mcstructure"))
    if name.startswith("squiggle:door_"):
        assert root["size"] == [1,2,1]
        data = root["structure"]
        for dy,index in enumerate(data["block_indices"][0]):
            leaf = data["palette"]["default"]["block_palette"][index]
            assert leaf["name"] == "minecraft:spruce_door"
            assert leaf["states"]["upper_block_bit"] == dy
            assert leaf["states"]["door_hinge_bit"] == name.endswith("right")
            yield f"setblock ~{x} ~{y+dy} ~{z} minecraft:spruce_door"
        return
    if name.startswith("squiggle:pot_"):
        assert root["size"] == [1,1,1]
        data = root["structure"]["palette"]["default"]["block_position_data"]["0"]
        assert data["block_entity_data"]["PlantBlock"]["name"] == "minecraft:" + name.split("_")[1]
        yield f"setblock ~{x} ~{y} ~{z} minecraft:flower_pot"
        return
    assert root["format_version"] == 1 and root["size"] == [2, 1, 2]
    assert root["structure_world_origin"] == [0, 0, 0]
    structure = root["structure"]
    primary, secondary = structure["block_indices"]
    assert sorted(primary) == [0, 0, 1, 1] and secondary == [-1]*4
    palette = structure["palette"]["default"]
    for i, index in enumerate(primary):
        dx, dz = divmod(i, 2)
        block = palette["block_palette"][index]
        assert block["name"] == "minecraft:bed"
        entity = palette["block_position_data"][str(i)]["block_entity_data"]
        assert entity == {"id": "Bed", "color": 14, "x": dx, "y": 0, "z": dz}
        states = block["states"]
        assert states["occupied_bit"] == 0
        head = ("false", "true")[states["head_piece_bit"]]
        direction = states["direction"]
        yield (f'setblock ~{x+dx} ~{y} ~{z+dz} minecraft:bed '
               f'["direction"={direction},"head_piece_bit"={head},"occupied_bit"=false]')
