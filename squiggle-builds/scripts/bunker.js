import { BlockVolume } from "@minecraft/server";

// Conservative allowlists. A void, liquid, container or unknown block fails
// the relevant test. Bedrock is allowed only as untouched support.
const ground = ["grass_block", "dirt", "coarse_dirt", "dirt_with_roots", "stone",
    "andesite", "diorite", "granite", "deepslate", "tuff", "moss_block",
    "iron_ore", "coal_ore", "copper_ore"].map(id => "minecraft:" + id);
const clear = ["air", "short_grass", "tall_grass", "fern", "dandelion", "poppy",
    "azure_bluet", "cornflower", "oxeye_daisy"].map(id => "minecraft:" + id);
const support = [...ground, "minecraft:bedrock"];

function choose({ origin, position, bounds: { dimension } }) {
    const { min, max } = dimension.heightRange;
    const y = origin[1];
    // Native volume queries avoid thousands of JS calls. Never clip a layout
    // to the world limit, or suppress a missing chunk error.
    function only(rect, low, high, types) {
        const [left, near, right, far] = rect;
        const volume = new BlockVolume(position(left, low, near), position(right, high, far));
        return !dimension.containsBlock(volume, { excludeTypes: types });
    }

    const core = [-12, 11, 12, 33];
    const stairs = [[-2, 3, 2, 10], [7, 34, 9, 41]];
    if (y-9 >= min && y+3 < max &&
        [core, ...stairs].every(rect => only(rect, -9, -9, support) &&
            only(rect, -8, -1, ground)) &&
        stairs.every(rect => only(rect, 0, 3, clear)) &&
        only(core, 0, 0, [...ground, ...clear])) {
        return { layout: "deep", floor: -8 };
    }

    const hill = [-18, 3, 18, 41];
    if (y-2 >= min && y+7 < max && only(hill, -2, -2, support) &&
        only(hill, -1, -1, ground) && only(hill, 0, 7, clear)) {
        return { layout: "hill", floor: -1 };
    }
}

export const bunker = {
    name: "bunker", side: [-18, 18], forward: [3, 41], height: [-9, 7], choose,
    hint: "Use the lever by the iron door to enter your headquarters."
};
