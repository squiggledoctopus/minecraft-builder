import { system, world } from "@minecraft/server";
import { channels } from "./volcanoPaths.js";
import { report } from "./construction.js";

const shows = new Map();
const eruptionPrefix = "sq:eruption_";
const siteKey = (dimension,x,y,z) => eruptionPrefix+[dimension.id.replace(":","_"),x,y,z].join("_");
const lining = new Set(["obsidian","basalt","smooth_basalt","blackstone","deepslate","polished_basalt"]
    .map(name => "minecraft:"+name));
const molten = b => b.typeId==="minecraft:lava" || b.typeId==="minecraft:flowing_lava";

// The pedestal points at the throat. Only change the matching insets.
export async function awaken(block, player) {
    const {dimension, location: {x,y,z}} = block;
    const key = siteKey(dimension,x,y,z);
    if (shows.has(key) || block.below()?.typeId !== "minecraft:ancient_debris") return;
    const at = (u,v,w) => dimension.getBlock({x:x+u,y:y+v,z:z+w});
    if (at(0,-2,0)?.typeId !== "minecraft:lodestone") return;
    const axis = [[1,0],[-1,0],[0,1],[0,-1]].find(([i,j]) =>
        at(i,-2,j)?.typeId === "minecraft:gilded_blackstone" &&
        at(i*8,-1,j*8)?.typeId === "minecraft:crying_obsidian");
    if (!axis) return;
    const [dx,dz] = axis;
    await cycle({id:dimension.id,x,y,z,dx,dz},dimension,player);
}

// A drop is two blocks. Check the floor and both banks up through
// the incoming stream. Only another channel bed may interrupt a bank.
function sealed(rows) {
    const beds = rows.flat();
    const levels = new Map(beds.map(({location:{x,y,z}}) => [x+","+z,y]));
    for (const bed of beds) {
        if (!lining.has(bed.below().typeId)) return false;
        const {x,y,z} = bed.location;
        for (let h=0; h<=2; h++) {
            for (const [i,j] of [[1,0],[-1,0],[0,1],[0,-1]]) {
                if (levels.get((x+i)+","+(z+j)) <= y+h) continue;
                if (!lining.has(bed.offset({x:i,y:h,z:j}).typeId)) return false;
            }
        }
    }
    return true;
}

async function cycle(site, dimension, player, recover=false) {
    const {x,y,z,dx,dz} = site;
    const key = siteKey(dimension,x,y,z);
    if (shows.has(key)) return;
    const show = {remaining:1000};
    shows.set(key, show);
    const cell = (s,h,f) => dimension.getBlock({x:x+dx*f+dz*s,y:y+h,z:z+dz*f-dx*s});
    const cx=x+8*dx, cz=z+8*dz;
    const manager = world.tickingAreaManager;
    const area = key.replace(":","_");
    let reset;
    const dark = "minecraft:red_glazed_terracotta", bright = "minecraft:shroomlight";
    const light = b => {
        if (b.typeId === dark) b.setType(bright);
    };
    try {
        // Keep the far slope available for cleanup even after the rider leaves.
        await manager.createTickingArea(area, {dimension,
            from:{x:cx-31,y:y-2,z:cz-31}, to:{x:cx+31,y:y+39,z:cz+31}});
        const rows = channels[0].map((_,i) => channels.flatMap(path =>
            path[i].map(([s,h,f]) => cell(s,h-4,f-38))));
        // Include the free-falling curtains above the sources in the drain.
        const cuts = rows.flat().flatMap(b =>
            Array.from({length:5}, (_,y) => b.offset({x:0,y,z:0})));
        const ready = () => cuts.every(b => b.isAir) && sealed(rows);
        const floor = Array.from({length:10}, (_,i) => [-2,2].map(s => cell(s,-2,i)));
        const shaft = Array.from({length:33}, (_,h) => cell(0,h,7));
        const drain = () => {
            for (const b of cuts) if (molten(b)) b.setType("minecraft:air");
            for (const b of [...floor.flat(), ...shaft]) if (b.typeId===bright) b.setType(dark);
            world.setDynamicProperty(key,undefined);
        };
        if (world.getDynamicProperty(key)) drain();
        if (recover) return;
        if (!ready()) {
            if (player?.isValid) player.sendMessage("Check the lava channels before waking the giant.");
            return;
        }
        // Record ownership before the first light, including interrupted saves.
        world.setDynamicProperty(key,JSON.stringify(site));
        reset = drain;
        for (let i=0; i<10; i++) {
            if (cell(0,-1,0)?.typeId !== "minecraft:ancient_debris") return;
            floor[i].forEach(light);
            if (i%3 === 0) dimension.playSound("mob.enderdragon.flap", {x,y,z}, {pitch:0.55+i/20});
            await system.waitTicks(6);
        }
        for (let h=0; h<=32; h++) {
            light(shaft[h]);
            dimension.spawnParticle("minecraft:basic_flame_particle",
                {x:x+6*dx+.5,y:y+h+.5,z:z+6*dz+.5});
            if (h%6 === 0) dimension.playSound("beacon.activate",{x,y,z},{pitch:0.5+h/24});
            await system.waitTicks(2);
        }
        if (!ready()) return;
        if (player?.isValid) player.onScreenDisplay.setActionBar("Gold lever: ride to the crater");
        await erupt(dimension, cx+.5, y, cz+.5, show, rows);
    } finally {
        try {
            reset?.();
        } finally {
            shows.delete(key);
            if (manager.hasTickingArea(area)) manager.removeTickingArea(area);
        }
    }
}

// A world save can interrupt the timer. Drain only the recorded sites.
export async function restoreVolcanoes() {
    for (const key of world.getDynamicPropertyIds().filter(k => k.startsWith(eruptionPrefix))) {
        try {
            const site = JSON.parse(world.getDynamicProperty(key));
            await cycle(site,world.getDimension(site.id),undefined,true);
        } catch (error) {
            report("volcano reset", error);
        }
    }
}

// The gold dispatch lever faces across the platform to a backed launch rail.
export async function depart(block, player) {
    const {dimension, location:{x,y,z}} = block;
    const at = (u,h,v) => dimension.getBlock({x:x+u,y:y+h,z:z+v})?.typeId;
    if (at(0,-2,0) !== "minecraft:lodestone") return;
    const axis = [[1,0],[-1,0],[0,1],[0,-1]].find(([i,j]) =>
        at(2*i,-1,2*j) === "minecraft:golden_rail" &&
        at(2*i-j,-1,2*j+i) === "minecraft:polished_blackstone_bricks" &&
        at(-j,-2,i) === "minecraft:cut_copper");
    if (!axis) return;
    const [dx,dz] = axis;
    const location = {x:x+2*dx+.5,y:y-.9,z:z+2*dz+.5};
    const cart = launchCart(player, dimension, location, dz, -dx);
    if (!cart) return;
    const seat = cart.getComponent("minecraft:rideable");
    // The station is seven blocks across and two ahead of the heart.
    const show = shows.get(siteKey(dimension,x-7*dz-2*dx,y,z+7*dx-2*dz));
    if (show) show.remaining = Math.max(900,show.remaining);
    // Only retire our own empty cart, including an early dismount.
    for (let i=0; i<120 && cart.isValid; i++) {
        await system.waitTicks(10);
        if (cart.isValid && !seat.getRiders().length) {
            cart.remove();
            return;
        }
    }
}

// Advance one band of real sources every eight ticks, independent of fluid tick speed.
async function erupt(dimension, x, y, z, show, steps) {
    for (let tick=0; show.remaining>0; tick+=4, show.remaining-=4) {
        if (dimension.getBlock({x,y:y+36,z})?.typeId !== "minecraft:lava") return;
        if (tick%8===0 && tick/8<steps.length) {
            for (const b of steps[tick/8]) {
                if (!b.isAir && !molten(b)) return;
                b.setType("minecraft:lava");
            }
        }
        if (tick%80===0) dimension.playSound("mob.enderdragon.growl", {x,y:y+44,z}, {volume:4,pitch:.6});
        for (let jet=0; jet<8; jet++) {
            const t = ((tick+jet*9)%64)/64;
            const angle = jet*2.4 + tick/90;
            const radius = 1+10*t;
            const h = y+39+(8+jet%4*2)*4*t*(1-t);
            if (h>=dimension.heightRange.max) continue;
            const plume = {x:x+radius*Math.cos(angle),y:h,z:z+radius*Math.sin(angle)};
            dimension.spawnParticle("minecraft:lava_particle",plume);
            dimension.spawnParticle("minecraft:basic_flame_particle",plume);
            if (jet%2===0) dimension.spawnParticle("minecraft:campfire_tall_smoke_particle",plume);
            if (tick%12===0 && jet===7) dimension.spawnParticle("minecraft:huge_explosion_emitter",plume);
        }
        await system.waitTicks(4);
    }
}

export function launchCart(player, dimension, location, dx, dz) {
    if (dimension.getEntities({type:"minecraft:minecart",location,maxDistance:3}).length) return;
    const cart = dimension.spawnEntity("minecraft:minecart", location);
    const seat = cart.getComponent("minecraft:rideable");
    if (!seat.addRider(player)) {
        cart.remove();
        return;
    }
    cart.applyImpulse({x:.25*dx,y:0,z:.25*dz});
    return cart;
}
