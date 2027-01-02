import { report } from "./construction.js";
import { world, BlockVolume, ItemStack, MolangVariableMap } from "@minecraft/server";
import { caches, generateMaze, passages, realms } from "./labyrinth.js";

function mazePlan() {
    const seed = Math.floor(Math.random() * 4294967296);
    const layout = generateMaze(seed);
    const cuts = passages(layout);
    async function carve(site, system, active) {
        const { position, bounds: { dimension } } = site;
        for (let i = 0; i < cuts.length; i++) {
            if (i && i%32 === 0) {
                await system.waitTicks(1);
                if (!active()) return;
            }
            const [a,b] = cuts[i];
            const volume = new BlockVolume(position(...a), position(...b));
            dimension.fillBlocks(volume, "minecraft:air");
            if (dimension.containsBlock(volume, { excludeTypes: ["minecraft:air"] })) {
                throw Error("Blocked maze corridor");
            }
        }
    }
    return { floor: 0, seed, layout, phases: ["walls", carve, "finish" + seed%4] };
}

function checkGround({ position, bounds: { dimension } }) {
    // Limit native queries to strips below the fill volume ceiling.
    for (let z = 3; z <= 83; z += 20) {
        const strip = new BlockVolume(position(-40,-2,z), position(40,16,Math.min(83,z+19)));
        if (dimension.containsBlock(strip, { includeTypes: ["minecraft:bedrock"] })) {
            return "Bedrock in the labyrinth site. Try higher ground.";
        }
    }
}

// The first phase checks the panels before power is applied. Only inspect
// stationary components here, since the panels may already be moving.
function verifyMaze(at) {
    for (const r of realms) {
        for (const [u,v,sensor] of [[21,19,"daylight_detector_inverted"],[26,29,"daylight_detector"]]) {
            const z = 43+v*r.z;
            for (const [x,side] of [[u,u-1],[u+1,u+2]]) {
                if (at(x*r.x,-1,z)?.typeId !== "minecraft:sticky_piston" ||
                    at(side*r.x,-1,z)?.typeId !== "minecraft:" + sensor) {
                    throw Error("Incomplete solar gate");
                }
            }
        }
        if (at(r.indicator,2,50)?.typeId !== unlit) throw Error("Missing seal lamp");
    }
}

function provision(at, x, z, items, y = 0) {
    const chest = at(x,y,z);
    const bag = chest?.getComponent("minecraft:inventory")?.container;
    if (chest?.typeId !== "minecraft:chest" || !bag || bag.emptySlotsCount !== bag.size) {
        throw Error("Missing or occupied labyrinth chest");
    }
    for (const [slot, [id, amount]] of items.entries()) {
        bag.setItem(10+slot, new ItemStack("minecraft:" + id, amount));
    }
}

function supplyMaze(at, { layout }) {
    provision(at, 21, 41, [["bread",8], ["torch",12]]);
    for (const [index,r] of realms.entries()) {
        for (const [i,[u,v]] of caches(layout[index]).entries()) {
            const items = [["baked_potato",2]];
            if (!i) items.push(["emerald",1]);
            provision(at, u*r.x, 43+v*r.z, items);
        }
    }
    provision(at, 0, 57, [["golden_apple",1], ["diamond",2], ["spyglass",1]], 1);
}

const lit = "minecraft:sea_lantern";
const unlit = "minecraft:redstone_lamp";

function light(block) {
    if (block.typeId === unlit) block.setType(lit);
    if (block.typeId !== lit) throw Error("Damaged seal indicator");
}

function celebrate(system, player, dimension, location) {
    for (const [i, pitch] of [0.75, 1, 1.26, 1.5, 1.33, 1.89].entries()) {
        system.runTimeout(() => {
            try {
                dimension.playSound("note.pling", location, { pitch, volume: 2 });
                if (player.isValid && player.dimension.id === dimension.id) {
                    player.playSound("note.pling", { pitch });
                }
            } catch (error) {
                report("labyrinth chime", error);
            }
        }, 1 + 4*i);
    }
}

let sealSequence = 0;

// One-way latches. The four physical lamps at this gate are the entire save
// state. Use either lever edge, so a second player can retry an interrupted seal.
export async function activateSeal(system, player, block) {
    const { dimension, location } = block;
    const r = realms.find(realm => block.below(2)?.typeId === "minecraft:" + realm.gem);
    if (!r) return;
    const facing = [[0,1],[-1,0],[0,-1],[1,0]].find(([dx,dz]) =>
        dimension.getBlock({ x: location.x+dx, y: location.y, z: location.z+dz })?.typeId === "minecraft:" + r.gem);
    if (!facing) return;
    const [dx,dz] = facing;
    const marker = dimension.getBlock({ x: location.x+dx, y: location.y-1, z: location.z+dz });
    const side = (marker?.typeId === "minecraft:chiseled_stone_bricks" ? 21 : 31)*r.x;
    function point(x,y,z) {
        const s = x-side, f = z-43-31*r.z;
        return { x: location.x+dz*s+dx*f, y: location.y+y-1, z: location.z+dz*f-dx*s };
    }
    const at = (...args) => dimension.getBlock(point(...args));
    const apply = () => recordSeal(system,player,dimension,at,r,side);

    // The entire sanctuary fits within 13 by 11 blocks, so its four corners
    // cover every intersected chunk, even across a negative chunk boundary.
    const corners = [-6,6].flatMap(x => [41,51].map(z => point(x,0,z)));
    const ready = () => corners.every(p => dimension.isChunkLoaded(p));
    if (ready()) return apply();

    const manager = world.tickingAreaManager;
    const id = "sq_seal_" + (++sealSequence);
    const xs = corners.map(p => p.x), zs = corners.map(p => p.z);
    const from = { x: Math.min(...xs), y: location.y-1, z: Math.min(...zs) };
    const to = { x: Math.max(...xs), y: location.y+5, z: Math.max(...zs) };
    await manager.createTickingArea(id,{dimension,from,to});
    try {
        if (!player.isValid || player.dimension.id !== dimension.id) return;
        if (!ready()) throw Error("Sanctuary unavailable");
        apply();
    } finally {
        manager.removeTickingArea(id);
    }
}

function recordSeal(system, player, dimension, at, r, side) {
    if (at(0,5,51)?.typeId !== "minecraft:lodestone") return;
    const lamps = realms.map(realm => {
        if (at(realm.indicator,1,50)?.typeId !== "minecraft:" + realm.gem) throw Error("Missing seal");
        return at(realm.indicator,2,50);
    });
    light(at(side,2,44+31*r.z));
    light(lamps[realms.indexOf(r)]);
    const count = lamps.filter(lamp => lamp.typeId === lit).length;
    player.playSound("note.bell", { pitch: 0.6 + count*0.25 });
    if (count < 4) {
        player.onScreenDisplay.setActionBar(r.name + " • " + count + "/4 seals lit");
        return;
    }

    const door = [];
    for (let y = 4; y >= 0; y--) {
        for (let x = -1; x <= 1; x++) door.push(at(x,y,51));
    }
    const opening = door.some(b => b.typeId === "minecraft:iron_block");
    if (opening) {
        for (const x of [-2,2]) for (const z of [41,45]) light(at(x,0,z));
        for (let x = -6; x <= 6; x++) light(at(x,6,50));
        for (const b of door) {
            if (b.typeId === "minecraft:iron_block") b.setType("minecraft:air");
        }
    }
    if (!door.every(b => b.typeId === "minecraft:air")) throw Error("Obstructed gate");
    player.onScreenDisplay.setActionBar("4/4 seals lit • The sanctuary gate is open!");
    if (opening) celebrate(system, player, dimension, at(0,2,50).location);
}

export const maze = {
    name: "maze", side: [-40,40], forward: [3,83], height: [-2,16],
    plan: mazePlan, checkGround, verify: verifyMaze, furnish: supplyMaze,
    hint: "Can you find your way out?"
};

// A short, finite sequence of rising trails and expanding bursts. Vanilla
// particles keep the display harmless even with players standing on the deck.
export function fireworks(system, dimension, point) {
    const colors = [[0.1,1,0.35], [0.8,0.25,1], [0.12,0.85,1], [1,0.65,0.08]];
    const palette = colors.map(([red,green,blue]) => {
        const color = new MolangVariableMap();
        color.setColorRGB("variable.color", { red, green, blue });
        return color;
    });
    let stopped = false;
    function frame(delay, draw) {
        system.runTimeout(() => {
            if (stopped) return;
            try {
                draw();
            } catch (error) {
                stopped = true;
                report("labyrinth fireworks", error);
            }
        }, delay);
    }
    // Four seal colours in succession, then a fan across the skyline.
    const shells = [[1,-3,4], [17,3,5], [33,-1,5], [49,1,4], [72,-4,4], [76,4,4], [80,0,6]];
    for (const [i,[start,x,height]] of shells.entries()) {
        const at = (side,up) => point(side,up,83);
        const spark = (s,y) => dimension.spawnParticle("minecraft:colored_flame_particle",
            at(s,y), palette[i%4]);
        for (let t = 0; t < 5; t++) {
            frame(start+2*t, () => {
                if (!t) dimension.playSound("firework.launch", at(x,1));
                spark(x, 1+(height-1)*t/5);
            });
        }
        for (let ring = 1; ring <= 3; ring++) {
            frame(start+8+2*ring, () => {
                if (ring === 1) dimension.playSound("firework.blast", at(x,height));
                for (let j = 0; j < 16; j++) {
                    const angle = j*Math.PI/8;
                    const radius = ring*(i === 6 ? 0.85 : 0.6);
                    spark(x+radius*Math.cos(angle), height+radius*Math.sin(angle)-ring*0.12);
                }
                if (ring === 3) dimension.spawnParticle("minecraft:totem_particle", at(x,height));
            });
        }
    }
}

export function reachSummit(system, player, block) {
    if (block.below()?.typeId !== "minecraft:chiseled_stone_bricks") return;
    const { dimension, location } = block;
    // Recover the build frame from the landing, independently of player yaw.
    for (const [dx,dz] of [[0,1],[-1,0],[0,-1],[1,0]]) {
        for (const lane of [-1,0,1]) for (const row of [75,76]) {
            const point = (x,y,z) => ({
                x: location.x+dz*(x-lane)+dx*(z-row), y: location.y+y-13,
                z: location.z+dz*(z-row)-dx*(x-lane)
            });
            const at = (...args) => dimension.getBlock(point(...args));
            const marker = at(0,12,77);
            if (marker?.typeId !== "minecraft:lodestone" ||
                !realms.every((r,i) => at(2*i-3,12,78)?.typeId === "minecraft:"+r.gem)) continue;
            if (at(0,5,51)?.typeId !== "minecraft:lodestone" ||
                !realms.every(r => at(r.indicator,2,50)?.typeId === lit)) return;
            for (let x = -1; x <= 1; x++) for (let y = 0; y <= 4; y++) {
                if (at(x,y,51)?.typeId !== "minecraft:air") return;
            }
            // Claim before any deferred effects, even for simultaneous arrivals.
            marker.setType(lit);
            player.onScreenDisplay.setTitle("You have conquered", {
                subtitle: "the Living Labyrinth!",
                fadeInDuration: 5, stayDuration: 65, fadeOutDuration: 15
            });
            const scale = Math.min(1, (dimension.heightRange.max-1-location.y)/9);
            fireworks(system, dimension, (x,up,z) => {
                const p = point(x,13+up*scale,z);
                return { x: p.x+0.5, y: p.y, z: p.z+0.5 };
            });
            return;
        }
    }
}
