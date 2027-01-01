"""Small Bedrock structures for furnished rooms with block entity data."""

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
    return structure((2,1,2), heads, blocks, positions)


def flower_structure(plant):
    # A bare setblock cannot store the flower inside a Bedrock pot.
    def state(name, states):
        return compound(tag(STRING, "name", string("minecraft:" + name)),
                        tag(COMPOUND, "states", states), integer("version", 0x01150A00))
    pot = state("flower_pot", compound(tag(BYTE, "update_bit", b"\0")))
    entity = compound(tag(STRING, "id", string("FlowerPot")),
                      integer("x", 0), integer("y", 0), integer("z", 0),
                      tag(COMPOUND, "PlantBlock", state(plant, compound())))
    data = tag(COMPOUND, "0", compound(tag(COMPOUND, "block_entity_data", entity)))
    return structure((1,1,1), [0], [pot], [data])


def structure(size, indices, blocks, positions):
    palette = compound(tag(LIST, "block_palette", sequence(COMPOUND, blocks)),
                       tag(COMPOUND, "block_position_data", compound(*positions)))
    layers = sequence(LIST, [numbers(*indices), numbers(*([-1]*len(indices)))])
    structure = compound(tag(LIST, "block_indices", layers),
                         tag(LIST, "entities", sequence(COMPOUND, [])),
                         tag(COMPOUND, "palette", compound(tag(COMPOUND, "default", palette))))
    return tag(COMPOUND, "", compound(integer("format_version", 1),
                                      tag(LIST, "size", numbers(*size)),
                                      tag(COMPOUND, "structure", structure),
                                      tag(LIST, "structure_world_origin", numbers(0, 0, 0))))


def door_structure(right_hinge):
    """Load both halves atomically so neither drops during construction."""
    blocks = []
    for upper in (0, 1):
        states = compound(integer("direction", 1),  # South in the 1.20 palette
                          tag(BYTE, "upper_block_bit", bytes([upper])),
                          tag(BYTE, "door_hinge_bit", bytes([right_hinge])),
                          tag(BYTE, "open_bit", b"\0"))
        blocks.append(compound(tag(STRING, "name", string("minecraft:spruce_door")),
                               tag(COMPOUND, "states", states),
                               integer("version", 0x01140A01)))
    return structure((1,2,1), [0,1], blocks, [])
