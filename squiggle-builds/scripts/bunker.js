import { BlockVolume } from "@minecraft/server";

const ids = names => names.map(name => "minecraft:" + name);
const passable = ids(["air", "short_grass", "tall_grass", "fern", "snow_layer", "poppy", "dandelion"]);
const fluids = ids(["water", "flowing_water", "lava", "flowing_lava", "bubble_column"]);
const protectedBlocks = [...fluids, ...ids(["bedrock", "barrier", "end_portal_frame",
    "chest", "trapped_chest", "barrel", "ender_chest", "command_block", "structure_block"])];
const footing = ids(["grass_block", "dirt", "coarse_dirt", "dirt_with_roots", "stone",
    "andesite", "diorite", "granite", "deepslate", "tuff", "moss_block", "bedrock",
    "sand", "sandstone", "red_sand", "gravel", "clay", "hardened_clay", "snow"]);

// Look for natural ground rather than the top of a tree. Binary search
// for the highest matching block also works above an underground air gap.
function surfaceAt(has, x, z, low, high) {
    const column = [x, z, x, z];
    if (!has(column, low, high, footing)) return undefined;
    while (low < high) {
        const mid = Math.ceil((low + high) / 2);
        if (has(column, mid, high, footing)) low = mid;
        else high = mid - 1;
    }
    return low;
}

function choose({ origin, position, bounds: { dimension } }) {
    const { min, max } = dimension.heightRange;
    const bottom = min - origin[1], top = max - origin[1] - 1;
    if (bottom > -2 || top < 3) return;
    function has([left, near, right, far], low, high, includeTypes) {
        const volume = new BlockVolume(position(left, low, near), position(right, high, far));
        return dimension.containsBlock(volume, { includeTypes });
    }

    function ground(x, z) {
        return surfaceAt(has, x, z, Math.max(bottom, -8), Math.min(top, 8));
    }

    // The first untouched block beyond each landing must be walkable.
    function clear(x, z, h) {
        if (h === undefined || h+2 > top) return false;
        return [1, 2].every(up => {
            const block = dimension.getBlock(position(x, h+up, z));
            return block && passable.includes(block.typeId);
        });
    }

    function safe(rect, low, high) {
        return low >= bottom && high <= top && !has(rect, low, high, protectedBlocks);
    }

    function dry([left, near, right, far], low, high) {
        return !has([left-1, near-1, right+1, far+1], low, Math.min(high+1, top), fluids);
    }

    const entry = ground(0, 2);
    if (!clear(0, 2, entry) || Math.abs(entry+1) > 1) return;

    if (bottom <= -9) {
        const exit = ground(8, 58);
        // Sample the perimeter and centre of the roof, plus both stairways.
        const heights = [exit, -1, ground(0, 6), ground(0, 10), ground(0, 15),
            ground(8, 44), ground(8, 48), ground(8, 53)];
        for (const x of [-12, -6, 0, 6, 12]) {
            for (const z of [18, 24, 29, 34, 40]) heights.push(ground(x, z));
        }
        const surface = Math.min(...heights);
        const floor = surface - 7;
        const front = -1 - surface, rear = exit - surface;
        const core = [-12, 18, 12, 40];
        const shafts = [[-2, 10, 2, 17], [7, 41, 9, 48]];
        const paths = [[-1, 3, 1, 9], [7, 49, 9, 57]];
        if (Number.isFinite(surface) && front <= 6 && rear <= 8 && floor-1 >= bottom &&
            clear(8, 58, exit) && safe(core, floor, surface) &&
            shafts.every(r => safe(r, floor, surface+4) && dry(r, surface+1, surface+4)) &&
            paths.every(r => safe(r, surface, surface+12) && dry(r, surface+1, surface+12)) &&
            [core, ...shafts].some(r => has(r, floor-1, floor-1, footing))) {
            return { layout: "deep", phases: [
                { layout: "deep", floor, ahead: 7 },
                { layout: "front" + front, floor },
                { layout: "rear" + rear, floor },
                { layout: "plant", floor, ahead: 7 }
            ] };
        }
    }

    const hill = [-18, 3, 18, 41];
    const end = ground(8, 42);
    if (clear(8, 42, end) && Math.abs(end+1) <= 1 &&
        safe(hill, -1, 7) && dry(hill, 0, 7) &&
        [-15, 0, 15].every(x => [6, 22, 38].every(z => {
            const h = ground(x, z);
            return h >= -2 && h <= 3;
        })) && has([-12, 11, 12, 33], -2, -2, footing)) {
        return { layout: "hill", phases: [
            { layout: "hill", floor: -1 }, { layout: "plant", floor: -1 }
        ] };
    }
}

// Check all rows after the planting function has had time for block updates.
function verifyFarm(at, { layout, phases }) {
    const shift = layout === "deep" ? 7 : 0;
    for (const x of [7, 8, 10]) {
        const crop = x === 10 ? "minecraft:carrots" : "minecraft:wheat";
        for (let z = 24; z <= 29; z++) {
            if (at(x, phases[0].floor+2, z+shift)?.typeId !== crop) {
                throw new Error("Crop placement failed");
            }
        }
    }
}

export const bunker = {
    verify: verifyFarm,
    name: "bunker", side: [-19, 19], forward: [2, 58], height: [-15, 12], choose,
    hint: "Use the lever by the iron door to enter your headquarters."
};
