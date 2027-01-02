import { ItemStack, Player, system, world } from "@minecraft/server";
import { construction, report } from "./construction.js";

import { maze, activateSeal, reachSummit, fireworks } from "./maze.js";
import { rollercoaster, rideSerpent, retireSerpent } from "./rollercoaster.js";
import { ufo, starControl, crossGate, firePulse } from "./ufo.js";
import { awaken, depart, restoreVolcanoes } from "./volcano.js";
import { bunker } from "./bunker.js";
import { dungeon, dungeonLever, kingDied } from "./dungeon.js";

const build = construction(system, world);
const atlantis = {
    name: "atlantis", side: [-28,28], forward: [3,60], height: [-2,21],
    plan({ origin, at, bounds: { dimension } }) {
        // Only sample the player's loaded column. Keep the dock just
        // above the surface even if the player starts below it.
        const { min, max } = dimension.heightRange;
        const y = origin[1];
        const wet = offset => /^minecraft:(water|flowing_water|bubble_column|kelp|seagrass)$/.test(
            at(0,offset,0)?.typeId);
        let surface = 0;
        while (surface >= -3 && y+surface >= min && !wet(surface)) surface--;
        let floor = -1;
        if (surface >= -3 && y+surface >= min) {
            while (y+surface+1 < max && wet(surface+1)) surface++;
            floor = surface+1-16;
        }
        return { floor: Math.max(min+3-y, floor), phases: ["seal", "open", "plant"] };
    },
    verify(at, { floor }) {
        // Check after block updates, before stocking the treasury.
        for (const z of [29,31,35,37]) {
            const crop = z < 33 ? "minecraft:wheat" : "minecraft:carrots";
            for (let x = 19; x <= 23; x++) {
                if (at(x,floor+2,z)?.typeId !== crop) throw Error("Incomplete greenhouse");
            }
        }
        const conduit = at(14,floor+3,10);
        if (conduit?.typeId !== "minecraft:conduit") throw Error("Missing conduit");
        if (!conduit.isWaterlogged) conduit.setWaterlogged(true);
        if (!conduit.isWaterlogged || at(-3,floor,9)?.typeId !== "minecraft:water" ||
            at(-25,floor+1,30)?.typeId !== "minecraft:bed") throw Error("Incomplete habitat");
    },
    furnish(at, { floor }) {
        const loot = at(20,floor+1,53)?.getComponent("minecraft:inventory")?.container;
        if (!loot || loot.emptySlotsCount !== loot.size) throw Error("Missing or occupied treasury");
        loot.setItem(13, new ItemStack("minecraft:heart_of_the_sea"));
        loot.setItem(11, new ItemStack("minecraft:nautilus_shell", 8));
        loot.setItem(15, new ItemStack("minecraft:prismarine_crystals", 16));
    },
    hint: "Dive into Atlantis!"
};

const arena = {
    name: "arena", side: [-42,42], forward: [3,71], height: [-1,26],
    plan: () => ({ floor: 0, phases: ["raise"] }),
    hint: "Let the games begin!"
};

const treehouse = {
    name: "treehouse", side: [-28,28], forward: [3,59], height: [-2,48],
    plan: () => ({ floor: 0, phases: ["grow"] }),
    verify(at) {
        // A neighbour update can change the block ID before the first fluid tick.
        if (!["minecraft:water", "minecraft:flowing_water"].includes(at(11,35,20)?.typeId)) {
            throw Error("Missing waterfall source");
        }
    },
    hint: "Explore the canopy!"
};

const pyramid = {
    name: "pyramid", side: [-30, 30], forward: [3, 63], height: [-1, 37],
    furnish(at) {
        const chest = at(-14, 2, 54);
        const inventory = chest?.getComponent("minecraft:inventory")?.container;
        if (chest?.typeId !== "minecraft:chest" || !inventory || inventory.emptySlotsCount !== inventory.size) {
            throw new Error("Missing or occupied chest");
        }
        const crown = new ItemStack("minecraft:golden_helmet");
        crown.nameTag = "§6Crown of the Forgotten Pharaoh";
        inventory.setItem(13, crown);
        inventory.setItem(11, new ItemStack("minecraft:emerald", 8));
        inventory.setItem(15, new ItemStack("minecraft:diamond", 3));
    },
    hint: "The Lost Pyramid awaits!"
};

const volcano = {
    name: "volcano", side: [-40,40], forward: [3,83], height: [-1,49],
    plan: () => ({ floor: 0, phases: ["wake"] }),
    furnish(at) {
        const supplies = at(-11,0,13)?.getComponent("minecraft:inventory")?.container;
        const find = at(-5,3,41)?.getComponent("minecraft:inventory")?.container;
        if (![supplies, find].every(c => c && c.emptySlotsCount === c.size)) {
            throw Error("Missing or occupied expedition chest");
        }
        supplies.setItem(10, new ItemStack("minecraft:torch", 12));
        supplies.setItem(16, new ItemStack("minecraft:bread", 4));
        find.setItem(9, new ItemStack("minecraft:iron_pickaxe"));
        const relic = new ItemStack("minecraft:echo_shard");
        relic.nameTag = "Ember of the Giant";
        find.setItem(15, relic);
    },
    hint: "The mine awaits!"
};

// One optional personal save, keyed to this exact course and dimension.
// Expire on script reload, rebuild, or victory.
const trialSaves = new Map();
const trialStations = {
    obsidian: [-24,1,32,0],
    iron_block: [24,10,32,1],
    diamond_ore: [24,19,80,2],
    coal_block: [-24,28,80,3],
    redstone_block: [7,37,51,4]
};

// Only runners who cross the start strip or use a station are watched.
// Keep one short-lived callback per runner, never scan worlds or players.
const trialRuns = new Map();
const trialStrip = ["iron_block","gold_block","obsidian","lapis_block","diamond_ore","coal_block"];

function startTrial(block,player) {
    if (block.below()?.typeId!=="minecraft:emerald_block") return;
    const lane = trialStrip.indexOf(block.below(2)?.typeId?.replace("minecraft:",""));
    if (lane<0) return;
    const {dimension,location:{x,y,z}} = block;
    for (const [dx,dz] of [[0,1],[1,0],[0,-1],[-1,0]]) {
        if (dimension.getBlock({x:x+dx,y:y-2,z:z+dz})?.typeId!=="minecraft:sea_lantern") continue;
        const start = {x:x+dz*(3-lane)+dx*5,y,z:z+dz*5-dx*(3-lane)};
        watchTrial(player,dimension,start,dx,dz);
        return;
    }
}

function watchTrial(player,dimension,start,dx,dz,finishing=false) {
    const id = player.id;
    const key = trialKey(dimension,{x:start.x-2*dz-2*dx,y:start.y+1,z:start.z-2*dz+2*dx});
    const run = {key};
    trialRuns.set(id,run);
    let wet = false;
    async function check() {
        if (trialRuns.get(id)!==run) return;
        try {
            if (!player.isValid || player.dimension.id!==dimension.id) return trialRuns.delete(id);
            const pos = player.location;
            const x = Math.floor(pos.x)-start.x, z = Math.floor(pos.z)-start.z;
            const side = x*dz-z*dx, forward = x*dx+z*dz;
            if (side < -7 || side > 55 || forward < -13 || forward > 60 ||
                pos.y < start.y-3 || pos.y > start.y+56) return trialRuns.delete(id);
            const lake = pos.y < start.y && player.isInWater;
            if (lake && !wet) {
                wet = true;
                const saved = trialSaves.get(id);
                const here = saved?.key===key;
                const direction = here ? saved.index : 0;
                const [fx,fz] = [[dz,-dx],[dx,dz],[-dz,dx],[-dx,-dz]][direction];
                const rotation = {x:0,y:Math.atan2(-fx,fz)*180/Math.PI};
                const returned = await recallTrial(player,dimension,pos,here?saved.landing:start,saved,false,{run,rotation});
                if (returned && finishing && trialRuns.get(id)===run) return trialRuns.delete(id);
            } else if (!lake) wet = false;
            if (trialRuns.get(id)!==run) return;
            system.runTimeout(check,2);
            return;
        } catch (error) {
            report("Sky Trials splash",error);
        }
        if (trialRuns.get(id)===run) trialRuns.delete(id);
    }
    system.runTimeout(check,2);
}

let trialTransfer = 0;

// The opposite corner can be outside mobile simulation distance. Only hold
// the landing chunk, and abandon a delayed request if the player moved on.
async function recallTrial(player,dimension,source,target,save,replay,splash) {
    const ready = () => dimension.isChunkLoaded(target);
    const manager = world.tickingAreaManager;
    let area;
    if (!ready()) {
        area = "sq_trial_" + (++trialTransfer);
        await manager.createTickingArea(area,{dimension,from:target,to:{...target,y:target.y+1}});
    }
    try {
        if (!player.isValid || player.dimension.id!==dimension.id || trialSaves.get(player.id)!==save) return;
        const {x,y,z} = player.location;
        if (Math.hypot(x-source.x-.5,y-source.y,z-source.z-.5)>7) return;
        if (splash && (trialRuns.get(player.id)!==splash.run || !player.isInWater)) return;
        const foot = ready() && dimension.getBlock(target);
        if (!foot || foot.below()?.typeId!=="minecraft:emerald_block" || !foot.isAir || !foot.above()?.isAir ||
            !player.tryTeleport(foot.bottomCenter(),{checkForBlocks:true,rotation:splash?.rotation,keepVelocity:false})) {
            player.sendMessage("Check the landing is clear and try again.");
            return;
        }
        if (replay) trialSaves.delete(player.id);
        if (splash) {
            player.playSound("note.bell",{volume:.55,pitch:1.55});
            dimension.spawnParticle("minecraft:totem_particle",foot.bottomCenter());
        }
        return true;
    } finally {
        if (area) manager.removeTickingArea(area);
    }
}

function trialSwitch(block,player) {
    const {dimension,location:{x,y,z}} = block;
    const station = trialStations[block.below(2)?.typeId?.replace("minecraft:","")];
    if (!station || block.below(3)?.typeId!=="minecraft:sea_lantern") return;
    const [sx,sy,sz,index] = station;
    for (const [dx,dz] of [[0,1],[1,0],[0,-1],[-1,0]]) {
        if (dimension.getBlock({x:x+dx,y:y-1,z:z+dz})?.typeId!=="minecraft:chiseled_stone_bricks") continue;
        const point = (a,b,c) => ({
            x:x+dz*(a-sx)+dx*(c-sz), y:y+b-sy, z:z+dz*(c-sz)-dx*(a-sx)
        });
        const key = trialKey(dimension,point(-24,1,32));
        watchTrial(player,dimension,point(-22,0,34),dx,dz);
        const saved = trialSaves.get(player.id);
        if (index>0 && index<4) {
            trialSaves.set(player.id,{key,index,landing:point(Math.sign(sx)*22,sy-1,sz===32?34:78)});
            player.sendMessage("Sky Trials: checkpoint "+index+" saved. Splash down to return.");
            return;
        }
        if (!index && saved?.key!==key) {
            player.sendMessage("Reach a floating island and flip its blue switch first.");
            return;
        }
        const target = index ? point(-22,0,34) : saved.landing;
        recallTrial(player,dimension,block.location,target,saved,index===4 && saved?.key===key).catch(error => {
            report("Sky Trials return",error);
            if (player.isValid) player.sendMessage("Landing unavailable. Try the switch again.");
        });
        return;
    }
}

function trialKey(dimension,{x,y,z}) {
    return [dimension.id,x,y,z].join("/");
}

const parkour = {
    name: "parkour", side: [-35,35], forward: [3,102], height: [-3,55],
    plan: () => ({ floor: 0, phases: ["raise"] }),
    furnish(at) {
        const station = at(-24,1,32);
        const key = trialKey(station.dimension,station.location);
        for (const [id,run] of trialRuns) if (run.key===key) trialRuns.delete(id);
        for (const [id,save] of trialSaves) if (save.key===key) trialSaves.delete(id);
    },
    arrivalPitch: -19,
    hint: "Follow green to start. Blue switches save your climb."
};

// The diamond plinth and rear carving identify this temple and its heading.
// A deliberate switch flip is the only trigger. No saved player or world state.
function celebrateTrials(block, player) {
    const {dimension,location:{x,y,z}} = block;
    if (block.below(2)?.typeId !== "minecraft:diamond_block" ||
        block.below(3)?.typeId !== "minecraft:gold_block") return;
    for (const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]) {
        if (dimension.getBlock({x:x+dx,y:y-2,z:z+dz})?.typeId !== "minecraft:chiseled_stone_bricks") continue;
        const start = {x:x-22*dz-21*dx,y:y-38,z:z-21*dz+22*dx};
        const key = trialKey(dimension,{x:x-24*dz-23*dx,y:y-37,z:z-23*dz+24*dx});
        if (trialSaves.get(player.id)?.key===key) trialSaves.delete(player.id);
        watchTrial(player,dimension,start,dx,dz,true);
        player.onScreenDisplay.setTitle("Sky Trials", {
            subtitle:"Victory! Dive from the gold platform.", fadeInDuration:4, stayDuration:65, fadeOutDuration:15
        });
        // Fan out beyond the eaves, then converge above the dive.
        for (const [delay,width,lift] of [[0,1,0],[74,2,2],[148,1.5,4]]) {
            const volley = () => fireworks(system,dimension,(side,up) => ({
                x:x+.5+dx*17+dz*side*width, y:y+up+lift, z:z+.5+dz*17-dx*side*width
            }));
            if (delay) system.runTimeout(volley,delay);
            else volley();
        }
        return;
    }
}

const castle = {
    name: "castle", side: [-30,30], forward: [3,89], height: [-4,44],
    arrivalPitch: -21,
    plan: () => ({ floor: 0, phases: ["raise"] }),
    hint: "Open the oak gates and claim your throne!"
};

const village = {
    name: "village", side: [-43,43], forward: [3,90], height: [-2,39],
    plan: () => ({ floor: 0, phases: ["raise", "plant"] }),
    furnish(at) {
        const centre = at(0,0,45);
        const type = "minecraft:villager_v2";
        const residents = centre.dimension.getEntities({
            tags: ["sq_hollow"], location: centre.center(), maxDistance: 66
        });
        const homes = [[-24,20], [24,22], [28,48], [-24,53], [27,76], [1,36]];
        for (const [x,z] of homes.slice(residents.length)) {
            const spot = at(x,0,z);
            if (!spot.isAir || !at(x,1,z).isAir || at(x,-1,z).isAir) continue;
            const resident = centre.dimension.spawnEntity(type,spot.bottomCenter());
            resident.addTag("sq_hollow");
        }
    },
    hint: "Welcome to Lantern Hollow!"
};

const builds = new Map(
    [parkour, castle, village, rollercoaster, ufo, volcano, atlantis, dungeon, arena, treehouse, pyramid, maze, bunker].map(spec => ["squiggle:" + spec.name, spec])
);

system.afterEvents.scriptEventReceive.subscribe(({ id, sourceEntity }) => {
    const spec = builds.get(id);
    if (spec && sourceEntity instanceof Player) build(sourceEntity, spec);
});

// A disconnect can leave a player tag behind before placement is acknowledged.
// Clear only our dispatch tags on join, never during an in-session respawn.
const placementTag = /^sq_(?:parkour_raise|castle_raise|village_(?:raise|plant)|pyramid|rollercoaster_ride|ufo_(?:land|clear|sky)|volcano_wake|arena_raise|treehouse_grow|atlantis_(?:seal|open|plant)|dungeon_(?:keep|road|rise)|maze_(?:walls|finish[0-3])|bunker_(?:base|entry[0-7]|plant))_(?:north|east|south|west)$/;
world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => {
    if (!initialSpawn) return;
    for (const tag of player.getTags()) {
        if (tag === "sq_shrine" || placementTag.test(tag)) player.removeTag(tag);
    }
});

world.afterEvents.worldLoad.subscribe(restoreVolcanoes);
world.afterEvents.entityLoad.subscribe(retireSerpent);
world.afterEvents.entityDie.subscribe(event => {
    if (event.deadEntity instanceof Player) trialRuns.delete(event.deadEntity.id);
    kingDied(event);
});

world.afterEvents.itemStartUse.subscribe(firePulse);

world.afterEvents.leverAction.subscribe(({ block, player }) => {
    if (!(player instanceof Player)) return;
    let base;
    try {
        base = block.below()?.typeId;
        if (base === "minecraft:lapis_block") {
            if (block.below(2)?.typeId==="minecraft:diamond_block") celebrateTrials(block,player);
            else trialSwitch(block,player);
            return;
        }
        dungeonLever(block, player, base);
        starControl(block, player, base).catch(error => report("star control", error));
        if (base === "minecraft:emerald_block") rideSerpent(block,player).catch(error => report("Sky Serpent",error));
    } catch (error) {
        report("lever", error);
        if (!base) return;
        player.sendMessage("Check the dungeon gate and try again.");
    }
    if (base === "minecraft:gold_block") {
        depart(block, player).catch(error => report("volcano ride", error));
        return;
    }
    if (base === "minecraft:ancient_debris") {
        awaken(block, player).catch(error => report("volcano", error));
        return;
    }
    if (base === "minecraft:lodestone") {
        activateSeal(system, player, block).catch(error => {
            report("labyrinth seal", error);
            if (player.isValid) player.sendMessage("Check the sanctuary gate and try the seal again.");
        });
        return;
    }
    if (base !== "minecraft:amethyst_block") return;
    let armed = false;
    try {
        // Ignore the other amethyst station and unrelated levers without a shrine.
        if (!["north", "east", "south", "west"].some(side =>
            block[side]()?.typeId === "minecraft:amethyst_block")) return;
        if (player.getTags().some(tag => tag.startsWith("sq_pyramid_"))) return;
        const { x, y, z } = block.location;
        armed = player.addTag("sq_shrine");
        if (!armed) return;
        player.runCommand(`execute positioned ${x} ${y} ${z} run function pyramid`);
    } catch (error) {
        report("shrine interaction", error);
    } finally {
        // The function consumes its own tag. Allow queued commands to run
        // before clearing a leftover tag on failure.
        if (armed && player.isValid && player.hasTag("sq_shrine")) {
            system.runTimeout(() => {
                if (player.isValid) player.removeTag("sq_shrine");
            }, 4);
        }
    }
});

world.afterEvents.pressurePlatePush.subscribe(({ block, source }) => {
    if (!(source instanceof Player)) return;
    if (block.typeId === "minecraft:spruce_pressure_plate") {
        try { startTrial(block,source); } catch (error) { report("Sky Trials start",error); }
        return;
    }
    if (block.typeId === "minecraft:stone_pressure_plate") {
        try {
            reachSummit(system, source, block);
        } catch (error) {
            report("labyrinth summit", error);
        }
        return;
    }
    if (block.typeId !== "minecraft:polished_blackstone_pressure_plate") return;
    try {
        const base = block.below()?.typeId;
        if (base === "minecraft:lodestone") {
            crossGate(block, source).catch(error => report("star gate", error));
            return;
        }
        if (base !== "minecraft:emerald_block" ||
            block.above(3)?.typeId !== "minecraft:amethyst_block") return;
        source.onScreenDisplay.setActionBar("§6✦ You have discovered the Tomb of the Forgotten Pharaoh!");
    } catch (error) {
        report("tomb discovery", error);
    }
});
