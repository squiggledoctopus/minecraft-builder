import { BlockVolume } from "@minecraft/server";

const ids = names => names.map(name => "minecraft:" + name);
const fluids = ids(["water", "flowing_water", "lava", "flowing_lava", "bubble_column"]);
const protectedBlocks = [...fluids, ...ids(["bedrock", "barrier", "end_portal_frame",
    "chest", "trapped_chest", "barrel", "ender_chest", "command_block", "structure_block"])];
const footing = ids(["grass_block", "dirt", "coarse_dirt", "dirt_with_roots", "stone",
    "andesite", "diorite", "granite", "deepslate", "tuff", "moss_block", "bedrock",
    "sand", "sandstone", "red_sand", "gravel", "clay", "hardened_clay", "snow"]);

function choose({ origin, position, bounds: { dimension } }) {
    const { min, max } = dimension.heightRange;
    const y = origin[1];
    function has([left, near, right, far], low, high, includeTypes) {
        const volume = new BlockVolume(position(left, low, near), position(right, high, far));
        return dimension.containsBlock(volume, { includeTypes });
    }

    function fits(rect, floor, top) {
        return !has(rect, floor, top, protectedBlocks);
    }

    // Check an extra ring around surface cuts for liquid that could flow in.
    function dry([left, near, right, far], top) {
        return !has([left-1, near-1, right+1, far+1], 0, Math.min(top+1, max-y-1), fluids);
    }

    // The shell spans caves. Require some ground contact below the floor,
    // without requiring solid blocks in every excavated column.
    const core = [-12, 11, 12, 33];
    const stairs = [[-2, 3, 2, 10], [7, 34, 9, 41]];
    if (y-9 >= min && y+3 < max && fits(core, -8, -2) &&
        stairs.every(rect => fits(rect, -8, 3) && dry(rect, 3)) &&
        [core, ...stairs].some(rect => has(rect, -9, -9, footing))) {
        return { layout: "deep", floor: -8 };
    }

    const hill = [-18, 3, 18, 41];
    if (y-2 >= min && y+7 < max && fits(hill, -1, 7) && dry(hill, 7) &&
        has(core, -2, -2, footing)) {
        return { layout: "hill", floor: -1 };
    }
}

export const bunker = {
    name: "bunker", side: [-19, 19], forward: [2, 42], height: [-9, 8], choose,
    hint: "Use the lever by the iron door to enter your headquarters."
};
