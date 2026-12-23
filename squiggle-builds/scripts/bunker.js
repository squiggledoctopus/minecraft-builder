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
    if (bottom > -2 || top < 3) return { failure: "Both layouts — world height limit. Try another elevation." };
    function has([left, near, right, far], low, high, includeTypes) {
        const volume = new BlockVolume(position(left, low, near), position(right, high, far));
        return dimension.containsBlock(volume, { includeTypes });
    }

    function ground(x, z) {
        return surfaceAt(has, x, z, Math.max(bottom, -8), Math.min(top, 8));
    }

    // Report the first failing check in each layout, without logging player data.
    function landing(x, z, h, name) {
        if (h === undefined) return "no ground found at " + name;
        if (h+2 > top) return "height limit at " + name;
        for (const up of [1, 2]) {
            const block = dimension.getBlock(position(x, h+up, z));
            if (!block) return "could not check " + name;
            if (!passable.includes(block.typeId)) {
                const type = block.typeId.replace(/^minecraft:/, "").replaceAll("_", " ");
                return name + " blocked by " + (type.includes(":") ? "a block" : type);
            }
        }
    }

    function obstacle(rect, low, high, area) {
        if (low < bottom || high > top) return "world limit at " + area;
        if (!has(rect, low, high, protectedBlocks)) return;
        if (has(rect, low, high, fluids)) return liquid(rect, low, high) + " in " + area;
        if (has(rect, low, high, ["minecraft:bedrock"])) return "bedrock in " + area;
        return "protected block in " + area;
    }

    function liquid(rect, low, high) {
        return has(rect, low, high, ["minecraft:lava", "minecraft:flowing_lava"]) ? "lava" : "water";
    }

    function cut(rect, low, high, rim, area) {
        const problem = obstacle(rect, low, high, area);
        if (problem) return problem;
        const [left, near, right, far] = rect;
        const border = [left-1, near-1, right+1, far+1];
        const above = Math.min(high+1, top);
        if (has(border, rim, above, fluids)) return liquid(border, rim, above) + " beside " + area;
    }

    function underground() {
        if (bottom > -9) return "too close to world bottom";
        const exit = ground(8, 58);
        if (exit === undefined) return "no ground found at exit";
        const heights = [exit, -1, ground(0, 6), ground(0, 10), ground(0, 15),
            ground(8, 44), ground(8, 48), ground(8, 53)];
        for (const x of [-12, -6, 0, 6, 12]) {
            for (const z of [18, 24, 29, 34, 40]) heights.push(ground(x, z));
        }
        if (heights.includes(undefined)) return "ground missing in survey";
        const surface = Math.min(...heights);
        const floor = surface - 7;
        const front = -1 - surface, rear = exit - surface;
        if (front > 6) return "entrance needs " + front + " extra steps (max 6)";
        if (rear > 8) return "exit needs " + rear + " extra steps (max 8)";
        if (floor-1 < bottom) return "too close to world bottom";
        const core = [-12, 18, 12, 40];
        const shafts = [[-2, 10, 2, 17], [7, 41, 9, 48]];
        const problem = landing(8, 58, exit, "exit") ||
            obstacle(core, floor, surface, "rooms") ||
            cut(shafts[0], floor, surface+4, surface+1, "entry stairs") ||
            cut(shafts[1], floor, surface+4, surface+1, "exit stairs") ||
            cut([-1, 3, 1, 9], surface, surface+12, surface+1, "entry path") ||
            cut([7, 49, 9, 57], surface, surface+12, surface+1, "exit path");
        if (problem) return problem;
        if (![core, ...shafts].some(r => has(r, floor-1, floor-1, footing))) return "no floor support";
        return { layout: "deep", phases: [
            { layout: "deep", floor, ahead: 7 },
            { layout: "front" + front, floor },
            { layout: "rear" + rear, floor },
            { layout: "plant", floor, ahead: 7 }
        ] };
    }

    function hillside() {
        const end = ground(8, 42);
        const blocked = landing(8, 42, end, "exit");
        if (blocked) return blocked;
        if (Math.abs(end+1) > 1) return "exit too " + (end > 0 ? "high" : "low");
        const problem = cut([-18, 3, 18, 41], -1, 7, 0, "hill");
        if (problem) return problem;
        for (const x of [-15, 0, 15]) {
            for (const z of [6, 22, 38]) {
                const h = ground(x, z);
                if (h === undefined) return "ground missing in survey";
                if (h < -2 || h > 3) return "terrain too uneven";
            }
        }
        if (!has([-12, 11, 12, 33], -2, -2, footing)) return "no floor support";
        return { layout: "hill", phases: [
            { layout: "hill", floor: -1 }, { layout: "plant", floor: -1 }
        ] };
    }

    const entry = ground(0, 2);
    const shared = landing(0, 2, entry, "entrance") ||
        (Math.abs(entry+1) > 1 && "entrance too steep");
    if (shared) return { failure: "Both layouts — " + shared + ". Try a clear, level entrance." };

    const deep = underground();
    if (typeof deep !== "string") return deep;
    const hill = hillside();
    if (typeof hill !== "string") return hill;
    return { failure: "Underground — " + deep + ".\nHill — " + hill +
        ".\nTry a different direction on dry land." };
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
