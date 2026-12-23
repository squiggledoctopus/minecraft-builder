"""Package paired beds and iron doors as atomic vanilla Bedrock structures."""

from struct import pack


# Only the little-endian NBT types used in this structure.
BYTE, INT, STRING, LIST, COMPOUND = 1, 3, 8, 9, 10


def string(value):
    data = value.encode("utf-8")
    return pack("<H", len(data)) + data


def tag(kind, name, payload):
    return bytes([kind]) + string(name) + payload


def integer(name, value):
    return tag(INT, name, pack("<i", value))


def sequence(kind, items):
    return pack("<Bi", kind, len(items)) + b"".join(items)


def numbers(*values):
    return sequence(INT, [pack("<i", v) for v in values])


def compound(*fields):
    return b"".join(fields) + b"\0"


def bed_structure(direction):
    # Bedrock indexes X, then Y, then Z (fastest). Palette 0 is foot, 1 head.
    heads = (
        (0, 1, 0, 1),  # south
        (1, 1, 0, 0),  # west
        (1, 0, 1, 0),  # north
        (0, 0, 1, 1),  # east
    )[direction]
    blocks = []
    for head in (0, 1):
        states = compound(integer("direction", direction),
                          tag(BYTE, "head_piece_bit", bytes([head])),
                          tag(BYTE, "occupied_bit", b"\0"))
        blocks.append(compound(tag(STRING, "name", string("minecraft:bed")),
                               tag(COMPOUND, "states", states),
                               integer("version", 0x01140A01)))  # 1.20.10.1

    positions = []
    for i in range(4):
        entity = compound(tag(STRING, "id", string("Bed")), tag(BYTE, "color", b"\x0e"),
                          integer("x", i // 2), integer("y", 0), integer("z", i % 2))
        positions.append(tag(COMPOUND, str(i), compound(tag(COMPOUND, "block_entity_data", entity))))
    return four_blocks((2, 1, 2), blocks, heads, positions)


def four_blocks(size, blocks, indices, positions=()):
    palette = compound(tag(LIST, "block_palette", sequence(COMPOUND, blocks)),
                       tag(COMPOUND, "block_position_data", compound(*positions)))
    layers = sequence(LIST, [numbers(*indices), numbers(-1, -1, -1, -1)])
    structure = compound(tag(LIST, "block_indices", layers),
                         tag(LIST, "entities", sequence(COMPOUND, [])),
                         tag(COMPOUND, "palette", compound(tag(COMPOUND, "default", palette))))
    return tag(COMPOUND, "", compound(integer("format_version", 1),
                                      tag(LIST, "size", numbers(*size)),
                                      tag(COMPOUND, "structure", structure),
                                      tag(LIST, "structure_world_origin", numbers(0, 0, 0))))


def gate_structure(facing):
    """Load both halves atomically so a door update can't drop the top.
    Gates span two adjacent blocks across the local X axis.
    """
    across_x = facing in ("north", "south")
    blocks = []
    for right in (0, 1):
        for upper in (0, 1):
            states = compound(tag(STRING, "minecraft:cardinal_direction", string(facing)),
                              tag(BYTE, "door_hinge_bit", bytes([right])),
                              tag(BYTE, "open_bit", b"\0"),
                              tag(BYTE, "upper_block_bit", bytes([upper])))
            blocks.append(compound(tag(STRING, "name", string("minecraft:iron_door")),
                                   tag(COMPOUND, "states", states),
                                   integer("version", 0x011A0001)))
    # X, then Y, then Z. Reverse the pair when local X points backwards.
    left, right = (0, 2) if facing in ("north", "east") else (2, 0)
    indices = (left, left+1, right, right+1) if across_x else (left, right, left+1, right+1)
    size = (2, 2, 1) if across_x else (1, 2, 2)
    return four_blocks(size, blocks, indices)
