// Separate test pack. Run the shipped function as a south-facing player.
import { BlockVolume, ItemStack, GameMode, system, world } from "@minecraft/server";
import { spawnSimulatedPlayer } from "@minecraft/server-gametest";

import { mode, structure, channels, trials } from "./mode.js";

async function checkTrials(player, dimension, floor) {
    player.teleport({x:.5,y:floor,z:.5},{rotation:{x:0,y:0}});
    await system.waitTicks(4);
    player.runCommand("function parkour");
    const at = (x,y,z) => dimension.getBlock({x,y:y+floor,z});
    for (let i=0;i<100 && at(0,38,55).typeId!=="minecraft:lever";i++) await system.waitTicks(5);
    await system.waitTicks(12);
    for (const [x,y,z,id] of [[0,38,55,"lever"],[0,55,54,"ochre_froglight"],
        [0,-1,3,"emerald_block"],[-24,28,80,"lever"],[0,35,71,"gold_block"],[-22,27,73,"quartz_block"],[-22,-1,31,"emerald_block"]]) {
        if (at(x,y,z).typeId!=="minecraft:"+id) throw Error("Missing "+id+" "+at(x,y,z).typeId);
    }
    console.warn("SQ_BDS_TRIALS site",floor);
    if (floor!==200) return;
    player.setGameMode(GameMode.Survival);
    const point = (x,y,z) => ({x:x+.5,y:floor+y,z:z+.5});
    async function walk(x,y,z) {
        const target = point(x,y,z);
        const distance = () => Math.hypot(player.location.x-target.x,player.location.z-target.z);
        player.moveToLocation(target);
        for (let tick=0;tick<200 && distance()>.22;tick++) await system.waitTicks(1);
        player.stopMoving();
        await system.waitTicks(5);
        if (distance()>.85 || Math.abs(player.location.y-target.y)>.25)
            throw Error("Blocked "+JSON.stringify(target)+" from "+JSON.stringify(player.location));
    }
    async function flip(x,y,z) {
        if (!player.interactWithBlock(at(x,y,z).location)) throw Error("Lever "+[x,y,z]);
        await system.waitTicks(8);
    }
    player.teleport(point(0,0,3));
    await system.waitTicks(6);
    await walk(0,0,15);
    await walk(-22,0,15);
    await walk(-22,0,34);
    async function splash(x,y,z) {
        player.teleport(point(-12,10,30));
        for (let t=0;t<45;t++) {
            await system.waitTicks(1);
            if (Math.hypot(player.location.x-x-.5,player.location.y-floor-y,player.location.z-z-.5)<.5) return;
        }
        throw Error("Splash "+[x,y,z]+" "+JSON.stringify(player.location));
    }
    await splash(-22,0,34);
    const stations = [[24,10,32], [24,19,80], [-24,28,80]];
    for (const [n,run] of trials.entries()) {
        for (let i=1;i<run.length;i++) {
            const [a,b,c,d,y] = run[i-1];
            const [A,B,C,D,rise] = run[i];
            const dx = A>b?1:B<a?-1:0, dz = C>d?1:D<c?-1:0;
            const x = dx ? (dx>0?b:a) : Math.floor((Math.max(a,A)+Math.min(b,B))/2);
            const z = dz ? (dz>0?d:c) : Math.floor((Math.max(c,C)+Math.min(d,D))/2);
            const gap = dx ? Math.abs(x-(dx>0?A:B)) : Math.abs(z-(dz>0?C:D));
            const advance = () => (player.location.x-x-.5)*dx+(player.location.z-z-.5)*dz;
            const pinpoint = a===b && c===d;
            if (pinpoint) await walk(x-.4*dx,y,z-.4*dz);
            else if (gap===4) await walk(x-2*dx,y,z-2*dz);
            else await walk(x-dx,y,z-dz);
            if (gap===4) player.isSprinting = true;
            const precise = A===B && C===D;
            player.moveToLocation(point(x+dx*(gap+1),rise,z+dz*(gap+1)));
            for (let t=0;t<20 && advance()<(gap>=3 || pinpoint ? .46 : .21);t++) await system.waitTicks(1);
            const takeoff = JSON.stringify([player.location,player.isOnGround,player.jump()]);
            for (let t=0;t<18 && advance()<gap+(precise?-.24:.2);t++) await system.waitTicks(1);
            player.stopMoving();
            if (gap===4) player.isSprinting = false;
            await system.waitTicks(10);
            const pos = player.location;
            if (Math.abs(pos.y-floor-rise)>.1 || pos.x<A || pos.x>B+1 || pos.z<C || pos.z>D+1)
                throw Error("Missed "+n+"/"+i+" from "+takeoff+" at "+JSON.stringify(pos));
        }
        console.warn("SQ_BDS_JUMPS",n,"complete");
        if (n<3) {
            const [x,y,z] = stations[n];
            await walk(Math.sign(x)*22,y-1,z===32?34:78);
            await flip(x,y,z);
        }
    }
    await walk(0,36,44);
    await walk(0,36,53);
    await flip(0,38,55);
    await system.waitTicks(250);
    await flip(0,38,55);
    await system.waitTicks(250);
    const bag = player.getComponent("inventory").container;
    bag.setItem(0,new ItemStack("minecraft:bread",3));
    await walk(2,36,53);
    await walk(2,36,62);
    await walk(0,36,70);
    player.moveToLocation(point(0,36,76));
    for (let t=0;t<45 && player.location.z<71.6;t++) await system.waitTicks(1);
    player.jump();
    await system.waitTicks(10);
    player.stopMoving();
    await system.waitTicks(55);
    if (!player.isInWater || player.location.z<72 || player.getComponent("health").currentValue<20 || bag.getItem(0)?.amount!==3)
        throw Error("Fall "+JSON.stringify(player.location));
    console.warn("SQ_BDS_FALL",player.location.y);
    // Stay in the original splash zone for another second.
    await system.waitTicks(32);
    if (!player.isInWater || player.location.y>=floor) throw Error("Post-victory swim blocked");
    for (const [x,y,z] of stations) {
        player.teleport(point(Math.sign(x)*22,y-1,z===32?34:78));
        await system.waitTicks(6);
        await flip(x,y,z);
        await splash(Math.sign(x)*22,y-1,z===32?34:78);
    }
    console.warn("SQ_BDS_OBSERVED spiral 48 jumps, free swim, summit twice, splash to start, 3 saves and replay");
}

async function checkCastle(player, dimension, floor) {
    const pos = (x,y,z) => ({x:x+.5,y:floor+y,z:z+.5});
    const at = (...p) => dimension.getBlock(pos(...p));
    const gate = () => at(0,0,38).permutation.getState("open_bit");
    player.teleport(pos(0,0,0),{rotation:{x:0,y:0}});
    await system.waitTicks(4);
    player.runCommand("function castle");
    for (let i=0;i<100 && at(0,40,71).typeId!=="minecraft:gold_block";i++) await system.waitTicks(5);
    await system.waitTicks(15);
    for (const [x,y,z,id] of [[0,40,71,"gold_block"],[24,16,39,"ladder"],[0,0,38,"dark_oak_fence_gate"],
        [22,0,85,"bed"],[24,22,33,"dark_prismarine_stairs"],[0,1,75,"dark_oak_stairs"]]) {
        if (at(x,y,z).typeId!=="minecraft:"+id) throw Error("Missing "+id+" at "+[x,y,z]);
    }
    if (gate()!==false) throw Error("Open entrance");
    console.warn("SQ_BDS_CASTLE",floor,"closed",player.getRotation().x);
    if (floor!==200) return;
    player.runCommand("difficulty normal");
    player.runCommand("time set midnight");
    player.setGameMode(GameMode.Survival);
    async function walk(x,y,z) {
        const target = pos(x,y,z);
        player.moveToLocation(target);
        const distance = () => Math.hypot(player.location.x-target.x,player.location.z-target.z);
        for (let i=0;i<180 && distance()>.35;i++) await system.waitTicks(1);
        player.stopMoving();
        await system.waitTicks(4);
        if (distance()>.85 || Math.abs(player.location.y-target.y)>.35)
            throw Error("Blocked "+[x,y,z]+" "+JSON.stringify(player.location));
    }
    async function toggle(open) {
        player.interactWithBlock(at(0,0,38).location);
        await system.waitTicks(6);
        if (gate()!==open) throw Error("Gate toggle "+open);
    }
    player.teleport(pos(0,0,4));
    await walk(0,0,36);
    await toggle(true);
    await walk(0,0,40);
    const zombie = dimension.spawnEntity("minecraft:zombie",pos(0,0,28));
    await system.waitTicks(14);
    await toggle(false);
    await walk(0,0,42);
    let closest = 0;
    for (let i=0;i<120;i++) {
        closest = Math.max(closest,zombie.location.z);
        await system.waitTicks(1);
    }
    console.warn("SQ_BDS_ZOMBIE",closest);
    if (closest<36 || closest>=39 || gate()) throw Error("Siege inconclusive");
    zombie.remove();
    await walk(0,0,40);
    await toggle(true);
    await walk(0,0,36);
    await toggle(false);
    await toggle(true);
    await walk(0,0,40);
    await toggle(false);
    await walk(0,0,45);
    await walk(5,0,45);
    await walk(5,0,59);
    await walk(0,0,59);
    await walk(0,0,72);
    await walk(0,0,59);
    await walk(5,0,59);
    await walk(5,0,45);
    const water = (x,y,z) => ["minecraft:water","minecraft:flowing_water"].includes(at(x,y,z).typeId);
    for (let x=-4;x<=4;x++) for (let z=49;z<=57;z++) {
        if (Math.abs(x)<3 && Math.abs(z-53)<3) continue;
        for (let y=0;y<=3;y++) if (water(x,y,z)) throw Error("Fountain leak "+[x,y,z]);
    }
    if (!water(2,0,53) || !water(0,3,53)) throw Error("Dry fountain");
    await walk(18,0,45);
    await walk(18,0,39);
    await walk(24,0,39);
    const supply = at(24,0,36).getComponent("inventory").container;
    const bag = player.getComponent("inventory").container;
    for (const [i,id] of ["bow","arrow","shield","stone_sword"].entries()) {
        if (supply.getItem(i)?.typeId!=="minecraft:"+id) throw Error("Missing "+id);
        supply.swapItems(i,i,bag);
    }
    player.selectedSlotIndex = 0;
    await walk(18,0,39);
    await walk(18,0,46);
    await walk(19,0,46);
    await walk(19,10,59);
    await walk(24,10,59);
    async function shoot(x,z,dx,dz) {
        player.lookAtLocation(pos(x+dx*25,11,z+dz*25));
        await system.waitTicks(12);
        player.useItemInSlot(0);
        await system.waitTicks(26);
        player.stopUsingItem();
        await system.waitTicks(6);
        const arrows = dimension.getEntities({type:"minecraft:arrow",location:pos(x,11,z),maxDistance:28});
        const reach = Math.max(0,...arrows.map(a=>(a.location.x-x-.5)*dx+(a.location.z-z-.5)*dz));
        console.warn("SQ_BDS_ARROW",x,z,reach);
        if (reach<5) throw Error("Shot obstructed");
    }
    await shoot(24,59,1,0);
    await walk(24,10,46);
    await walk(23,10,46);
    await walk(23,10,35);
    await shoot(23,35,0,-1);
    console.warn("SQ_BDS_OBSERVED castle gate, fountain, throne, zombie, supplies, rampart and tower shots");
}

async function checkCottage(player, dimension, floor) {
    const at = (x,y,z) => dimension.getBlock({x:x-7,y:floor+y,z:z+16});
    player.teleport({x:.5,y:floor,z:.5},{rotation:{x:0,y:0}});
    await system.waitTicks(4);
    player.runCommand("function house");
    await system.waitTicks(40);
    for (const [x,y,z,id] of [[4,0,19,"campfire"],[4,0,18,"iron_bars"],[1,0,21,"crafting_table"],
        [10,0,19,"spruce_slab"],[9,2,12,"lantern"],[14,6,20,"enchanting_table"],[4,6,6,"bed"],[5,6,6,"bed"],
        [10,1,2,"carrots"],[11,1,3,"wheat"],[6,7,22,"flower_pot"]]) {
        if (at(x,y,z).typeId!=="minecraft:"+id) throw Error("Missing "+id+" "+at(x,y,z).typeId);
    }
    for (const [x,y,z,items] of [
        [2,0,3,["iron_hoe","wheat_seeds","bone_meal"]],[-3,0,9,["potato","carrot"]],
        [-1,0,21,["bread","apple","honey_bottle"]],[1,0,11,["coal","torch"]],
        [8,0,21,["pumpkin_pie"]],[14,0,21,["cookie"]],[2,6,6,["compass","clock"]],
        [7,6,6,["spyglass","emerald"]],[-2,6,13,["music_disc_cat","music_disc_blocks"]],
        [-2,6,21,["shears","flower_pot"]],[2,6,21,["golden_apple"]],
        [12,6,21,["book","lapis_lazuli","experience_bottle"]]
    ]) {
        const bag = at(x,y,z).getComponent("minecraft:inventory")?.container;
        for (const [index,item] of items.entries()) {
            if (bag?.getItem(12+index)?.typeId !== "minecraft:"+item)
                throw Error("Missing cottage supply "+item+" at "+[x,y,z]);
        }
    }
    if (!at(0,0,21).getComponent("minecraft:inventory")?.container?.size) throw Error("Missing furnace");
    console.warn("SQ_BDS_STOCK",floor,"all cottage supplies present");
    player.setGameMode(GameMode.Survival);
    for (const [left,y,z] of [[1,6,3],[14,6,6],[7,0,5]]) {
        player.teleport({x:left-6,y:floor+y,z:z+14.5},{rotation:{x:0,y:0}});
        await system.waitTicks(4);
        for (const x of [left,left+1]) {
            const door = at(x,y,z);
            if (door.typeId!=="minecraft:spruce_door" || at(x,y+1,z).typeId!==door.typeId)
                throw Error("Incomplete door "+x);
            player.interactWithBlock(door.location);
            await system.waitTicks(5);
            if (!door.permutation.getState("open_bit")) throw Error("Door failed to open "+x);
        }
    }
    console.warn("SQ_BDS_DOORS",floor,"opened all six leaves");
    for (const [x,y,z] of [[7,0,9],[10,0,9],[10,6,18],[7,6,18],[7,6,9],
                            [7,6,18],[11,6,18],[11,0,9],[7,0,9],[7,0,16],[4,0,16],
                            [-1,0,16],[-1,0,7],[-1,0,20],[1,0,20]]) {
        const target = {x:x-6.5,y:floor+y,z:z+16.5};
        player.moveToLocation(target);
        const distance = () => Math.hypot(player.location.x-target.x,player.location.z-target.z);
        for (let t=0;t<100 && distance()>.35;t++) await system.waitTicks(1);
        player.stopMoving();
        await system.waitTicks(3);
        if (distance()>.85 || Math.abs(player.location.y-target.y)>.35)
            throw Error("Blocked route "+[x,y,z]+" "+JSON.stringify(player.location));
    }
    if (player.getComponent("minecraft:health").currentValue<20) throw Error("Hearth damage");
    console.warn("SQ_BDS_COTTAGE",floor,"kitchen, stairs, beds, loft and hearth");
    player.setGameMode(GameMode.Creative);
}

// Two level banks, five blocks of water, and a dry crossing alongside.
async function checkBridge(player, dimension) {
    for (const x of [0,12]) {
        dimension.runCommand(`fill ${x-5} 194 -1 ${x+5} 199 27 stone`);
        if (!x) dimension.runCommand("fill -4 195 2 4 199 24 water");
        player.teleport({x:x+.5,y:200,z:.5},{rotation:{x:0,y:0}});
        await system.waitTicks(4);
        player.runCommand("function bridge");
        await system.waitTicks(20);
        for (const z of [8,18]) {
            for (let y=195;y<=202;y++) {
                const id = dimension.getBlock({x,y,z}).typeId;
                if (id!=="minecraft:stone_bricks" && id!=="minecraft:polished_andesite")
                    throw Error("Pier "+[x,y,z,id]);
            }
            const arm = z===8 ? 1 : -1;
            for (const dx of [-2,-1,1,2]) {
                const lampZ = Math.abs(dx)===1 ? z : z+arm;
                if (dimension.getBlock({x:x+dx,y:207,z:lampZ}).typeId!=="minecraft:lantern")
                    throw Error("Missing pendant");
            }
        }
        if (!x) {
            for (let z=10;z<=16;z++) for (let y=195;y<=199;y++) for (let dx=-4;dx<=4;dx++) {
                if (!dimension.getBlock({x:dx,y,z}).isLiquid) throw Error("Blocked channel");
            }
        }
        player.setGameMode(GameMode.Survival);
        for (const z of [26.5,.5]) {
            player.moveToLocation({x:x+.5,y:200,z});
            let peak = 200;
            for (let t=0;t<200 && Math.abs(player.location.z-z)>.6;t+=2) {
                await system.waitTicks(2);
                peak = Math.max(peak,player.location.y);
            }
            player.stopMoving();
            if (peak<204 || Math.abs(player.location.z-z)>1 || player.location.y<200)
                throw Error("Crossing "+JSON.stringify(player.location));
        }
        console.warn("SQ_BDS_BRIDGE",x ? "flat" : "river","round trip");
        player.setGameMode(GameMode.Creative);
    }
}

// Approach each shrine from outside the maze centre. Depending on the
// random sockets, the far gate lamps may no longer be loaded.
async function checkMaze(player, dim) {
    player.runCommand("function maze");
    await system.waitTicks(160);
    const at = (x,y,z) => dim.getBlock({x,y:200+y,z})?.typeId;
    let distant = 0;
    for (const [sign,z] of [[-1,12],[1,12],[-1,74],[1,74]]) {
        player.teleport({x:sign*26+.5,y:204,z:z-1.5});
        await system.waitTicks(30);
        const x = sign*(at(sign*31,1,z)==="minecraft:lever" ? 31 : 21);
        player.teleport({x:x+2*sign+.5,y:200,z:z-.5});
        await system.waitTicks(90);
        if ([-6,6].some(a=>!dim.isChunkLoaded({x:a,y:202,z:50}))) distant++;
        if (!player.interactWithBlock({x,y:201,z})) throw Error("Missed maze lever");
        await system.waitTicks(20);
        if (at(x,2,z+1)!=="minecraft:sea_lantern") throw Error("Seal failed "+[x,z]);
    }
    player.teleport({x:.5,y:200,z:48.5});
    await system.waitTicks(20);
    for (const x of [-6,-3,3,6]) {
        if (at(x,2,50)!=="minecraft:sea_lantern") throw Error("Missing sanctuary light");
    }
    for (let x=-1;x<=1;x++) for (let y=0;y<5;y++) {
        if (at(x,y,51)!=="minecraft:air") throw Error("Closed sanctuary");
    }
    console.warn("SQ_BDS_MAZE four switches, gate open, unloaded visits="+distant);
}

// Observe drops at spawn, before pickup, merging or falling off the elevated site.
async function checkVillage(player, dimension, floor) {
    const at = (x,y,z) => dimension.getBlock({x,y:floor+y,z});
    const residents = () => dimension.getEntities({tags:["sq_hollow"],location:{x:0,y:floor,z:45},maxDistance:66});
    async function build() {
        player.runCommand("function village");
        for (let i=0;i<100 && !residents().length;i++) await system.waitTicks(5);
        await system.waitTicks(12);
        console.warn("SQ_BDS_TOWN",floor,residents().length,"residents");
        if (residents().length!==6) throw Error("Residents "+residents().length);
        for (const [x,y,z,id] of [[-31,0,69,"wheat"],[-18,0,78,"carrots"],[-34,8,47,"bed"],
            [26,0,20,"smithing_table"],[31,0,47,"smoker"],[20,0,75,"lectern"],[0,39,69,"gold_block"]]) {
            if (at(x,y,z).typeId!=="minecraft:"+id) throw Error("Missing "+id);
        }
    }
    player.teleport({x:.5,y:floor,z:.5},{rotation:{x:0,y:0}});
    await system.waitTicks(4);
    await build();
    const drops = dimension.getEntities({type:"minecraft:item",location:{x:0,y:floor,z:45},maxDistance:70});
    console.warn("SQ_BDS_VILLAGE",drops.map(e=>e.getComponent("item").itemStack.typeId).join(",") || "no drops");
    if (floor!==200) return;
    player.setGameMode(GameMode.Survival);
    const start = (x,z) => player.teleport({x:x+.5,y:floor,z:z+.5},{rotation:{x:0,y:0}});
    async function walk(route) {
        for (const [x,y,z] of route) {
            const target = {x:x+.5,y:floor+y,z:z+.5};
            player.moveToLocation(target);
            const distance = () => Math.hypot(player.location.x-target.x,player.location.z-target.z);
            for (let i=0;i<120 && distance()>.35;i++) await system.waitTicks(1);
            player.stopMoving();
            await system.waitTicks(3);
            if (distance()>.85 || Math.abs(player.location.y-target.y)>.35)
                throw Error("Blocked "+[x,y,z]+" "+JSON.stringify(player.location));
        }
    }
    start(0,4);
    await walk([[0,0,19],[5,0,29],[6,0,42],[6,0,53],[0,0,57],[0,0,64],
                [-4,0,64],[-4,6,74],[0,6,74],[0,12,65],[4,12,65],[4,18,74],[0,18,74],[0,18,60]]);
    console.warn("SQ_BDS_LOOKOUT reached from gateway");
    start(-26,43);
    await system.waitTicks(6);
    for (const x of [-26,-25]) {
        player.interactWithBlock(at(x,0,45).location);
        await system.waitTicks(5);
    }
    await walk([[-26,0,47],[-20,0,47],[-20,8,58],[-25,8,58],[-29,8,58],[-25,8,58],[-25,8,46]]);
    for (const x of [-26,-25]) {
        player.interactWithBlock(at(x,8,44).location);
        await system.waitTicks(5);
    }
    await walk([[-25,8,42]]);
    console.warn("SQ_BDS_OBSERVED village inn, suite, balcony and tower");
}

async function diagnose(player, dimension) {
    // A dispatch can succeed without placing anything. Sample the loaded
    // approach, independently of any structure's materials or blueprint.
    const sample = () => {
        const ids = [];
        for (let z = 1; z <= 19; z++) {
            for (let y = 194; y <= 210; y++) {
                ids.push(dimension.getBlock({ x: 0, y, z }).typeId);
            }
        }
        return ids;
    };
    const before = sample();
    const drops = new Map();
    const observe = ({ entity }) => {
        if (entity.typeId !== "minecraft:item" || entity.dimension.id !== dimension.id) return;
        const { x, y, z } = entity.location;
        // All south-facing builds fit inside this isolated observation volume.
        if (Math.abs(x) > 44 || y < 175 || y > 265 || z < -2 || z > 88) return;
        const stack = entity.getComponent("minecraft:item")?.itemStack;
        if (stack) drops.set(stack.typeId, (drops.get(stack.typeId) ?? 0) + stack.amount);
    };
    world.afterEvents.entitySpawn.subscribe(observe);
    try {
        if (structure==="bridge") await checkBridge(player,dimension);
        else if (structure==="maze") await checkMaze(player,dimension);
        else player.runCommand("function " + structure);
        await system.waitTicks(260);
    } finally {
        world.afterEvents.entitySpawn.unsubscribe(observe);
    }
    console.warn("SQ_BDS_DROPS " + structure + " " + JSON.stringify(Object.fromEntries(drops)));
    const changed = sample().filter((id, i) => id !== before[i]).length;
    console.warn(`SQ_BDS_OBSERVED ${structure} changed=${changed}/${before.length}`);
    if (!changed) console.warn("SQ_BDS_INCONCLUSIVE No change in sampled blocks");
}

async function checkDungeon(player, dimension) {
    // Exercise the raised variant near the world floor in a second, vertically
    // separate site. Only the test player's starting column needs clearing.
    for (const feet of [200,-60]) {
        const floor = feet === 200 ? 159 : -61;
        if (feet < 0) {
            for (let y = feet; y <= feet+2; y++) dimension.getBlock({ x:0,y,z:0 }).setType("minecraft:air");
            dimension.getBlock({ x:0,y:feet-1,z:0 }).setType("minecraft:stone");
            player.teleport({ x:0.5,y:feet,z:0.5 }, { rotation: { x:0,y:0 } });
        }
        await dungeonSite(player, dimension, floor);
    }
    console.warn("SQ_BDS_PLACED dungeon");
}

async function dungeonSite(player, dimension, floor) {
    player.runCommand("function dungeon");
    await system.waitTicks(240);
    const manager = world.tickingAreaManager;
    const id = "sq_bds_throne";
    await manager.createTickingArea(id, {
        dimension, from: { x: -18, y: floor, z: 50 }, to: { x: 22, y: floor+40, z: 100 }
    });
    try {
        const at = (x,y,z) => dimension.getBlock({ x, y: y+floor, z });
        const press = async (x,y,z) => {
            player.teleport({ x: x+0.5, y: y+floor-1, z: z-1.5 });
            await system.waitTicks(8);
            if (!player.interactWithBlock(at(x,y,z).location)) throw Error("Lever unavailable " + z);
            await system.waitTicks(10);
        };
        const treasure = at(-3,5,96).getComponent("minecraft:inventory")?.container;
        if (!treasure?.getItem(0)) throw Error("Empty treasury");
        if (at(0,19,70).isAir || at(-6,6,94).isAir) throw Error("Missing gate");
        console.warn("SQ_BDS_DUNGEON stocked", String(floor));
        await press(0,19,77);
        if (!at(0,19,70).isAir) throw Error("Altar failed");
        await press(0,6,84);
        await press(0,6,84);
        const kings = () => dimension.getEntities({ name: "The Forgotten King" });
        if (kings().length !== 1 || at(-6,6,94).isAir) throw Error("Expected one King and closed vault");
        kings()[0].kill();
        await system.waitTicks(10);
        if (!at(-6,6,94).isAir) throw Error("Vault locked");
        await press(0,6,84);
        if (kings().length) throw Error("King respawned");
        player.teleport({ x:12.5, y:floor+5, z:91.5 });
        await system.waitTicks(4);
        player.interactWithBlock(at(14,6,91).location);
        await system.waitTicks(8);
        if (!at(17,5,91).isAir) throw Error("Shortcut locked");
    } finally {
        manager.removeTickingArea(id);
    }
}

async function checkLadders(player, dimension) {
    player.runCommand("function atlantis");
    // Allow the production loader its 200 ticks, all phases and fluid updates.
    await system.waitTicks(260);
    const block = (x, y, z) => dimension.getBlock({ x, y, z }).typeId;
    let inside = 0, outside = 0, glass = 0;
    for (let y = 200; y <= 215; y++) {
        if (block(0, y, 9) === "minecraft:ladder") inside++;
        for (const x of [-1, 0, 1]) {
            if (block(x, y, 3) === "minecraft:ladder") outside++;
            if (block(x, y, 4) === "minecraft:glass") glass++;
        }
    }
    console.warn(`SQ_BDS_LADDERS inside=${inside}/16 outside=${outside}/48 glass=${glass}`);
    if (inside !== 16) throw Error("Incomplete interior ladder");
    if (outside !== 48) throw Error("Missing exterior ladders");
    console.warn("SQ_BDS_PLACED atlantis");
}

console.warn("SQ_BDS_PLAYER_MODULE");
async function checkSerpent(player,dimension) {
    dimension.getBlock({x:0,y:199,z:-32}).setType("minecraft:stone");
    player.teleport({x:.5,y:200,z:-31.5},{rotation:{x:0,y:0}});
    player.runCommand("function rollercoaster");
    await system.waitTicks(180);
    let original;
    function inspectSchool(stage) {
        const fish = dimension.getEntities({type:"minecraft:tropicalfish",
            tags:["sq_reef"],location:{x:.5,y:207.5,z:40.5},maxDistance:25});
        const colours = new Set(fish.map(f => f.getComponent("minecraft:color")?.value));
        const retained = fish.filter(f => !original || original.has(f.id)).length;
        console.warn("SQ_BDS_REEF",stage,fish.length,retained,colours.size);
        if (fish.length!==28 || retained!==28 || colours.size<3) throw Error("Reef school "+stage);
        original ??= new Set(fish.map(f => f.id));
    }
    player.teleport({x:.5,y:200,z:-28.5});
    player.setGameMode(GameMode.Survival);
    player.moveToLocation({x:.5,y:201,z:20.5});
    for (let t=0;t<320 && player.location.z<20;t+=2) await system.waitTicks(2);
    player.stopMoving();
    if (Math.abs(player.location.z-20.5)>1 || Math.abs(player.location.y-201)>.5)
        throw Error("Station approach "+JSON.stringify(player.location));
    inspectSchool("station");
    for (const mode of [GameMode.Survival,GameMode.Creative]) {
        if (mode===GameMode.Creative) player.teleport({x:.5,y:201,z:20.5});
        player.setGameMode(mode);
        await system.waitTicks(12);
        if (!player.interactWithBlock({x:0,y:202,z:22})) throw Error("Dispatch");
        if (mode===GameMode.Survival) {
            const guest = spawnSimulatedPlayer({dimension,x:-1.5,y:201,z:22.5},"Spectator",GameMode.Creative);
            try {
                await system.waitTicks(22);
                if (!guest.interactWithBlock({x:0,y:202,z:22})) throw Error("Second lever");
                await system.waitTicks(6);
                if (guest.getComponent("minecraft:riding")) throw Error("Concurrent launch");
            } finally {
                guest.disconnect();
            }
        }
        let stage = 0;
        const views = [];
        const gates = [[41,260,90],[-39,206,94],[-10,201,60],[20,201,81],[0,201,40],
            [-26,241,84],[29,241,88],[-44,223,50],[-17,201,12],[-5,201,30]];
        for (let t=0; t<=2700; t+=10) {
            await system.waitTicks(10);
            const {x,y,z} = player.location;
            if (stage>=8 && t%30===0) {
                const eye = player.getHeadLocation();
                const hit = player.getBlockFromViewDirection({maxDistance:14});
                const range = hit ? Math.hypot(...["x","y","z"].map(k =>
                    hit.block.location[k]+hit.faceLocation[k]-eye[k])) : 14;
                views.push([Math.round(x),Math.round(z),Math.round(range),Math.round(player.getRotation().y)]);
            }
            const [a,b,c] = gates[stage];
            if (Math.hypot(x-a,y-b,z-c)<5) {
                if (stage===4) {
                    const wet = h => dimension.getBlock({x:0,y:200+h,z:40}).isLiquid;
                    if (wet(2) || !wet(7)) throw Error("Aquarium leak");
                    for (const z of [37,43]) {
                        if (!dimension.getBlock({x:0,y:203,z}).isLiquid) throw Error("Dry reef wall");
                    }
                    inspectSchool("tunnel");
                }
                if (++stage<gates.length) continue;
                await system.waitTicks(40);
                const cart = player.getComponent("minecraft:riding")?.entityRidingOn;
                if (!cart || cart.location.x < -7 || cart.location.x > 1 || Math.abs(cart.getVelocity().x)>.01)
                    throw Error("Braking "+JSON.stringify(player.location));
                cart.getComponent("minecraft:rideable").ejectRiders();
                await system.waitTicks(16);
                if (cart.isValid || player.getComponent("minecraft:health").currentValue<20) throw Error("Exit");
                if (views.filter(v=>v[2]>=3).length<3) throw Error("Finale obstructed");
                inspectSchool("return");
                console.warn("SQ_BDS_EYES",JSON.stringify(views));
                console.warn("SQ_BDS_SERPENT",mode,(t+(mode===GameMode.Survival ? 28 : 0))/20);
                break;
            }
            if (!player.getComponent("minecraft:riding") || t===2700)
                throw Error("Ride stage "+stage+" "+JSON.stringify(player.location));
        }
    }
    // Leave the cart on the lift. The loaded platform must receive the rider.
    player.teleport({x:.5,y:201,z:20.5});
    await system.waitTicks(10);
    if (!player.interactWithBlock({x:0,y:202,z:22})) throw Error("Third launch");
    await system.waitTicks(60);
    const lift = player.getComponent("minecraft:riding")?.entityRidingOn;
    if (!lift || lift.location.y < 208) throw Error("Missed ascent");
    lift.getComponent("minecraft:rideable").ejectRiders();
    await system.waitTicks(15);
    if (lift.isValid || Math.abs(player.location.z-20.5)>1 || Math.abs(player.location.y-201)>1)
        throw Error("Early exit "+JSON.stringify(player.location));
    console.warn("SQ_BDS_PLACED rollercoaster");
}

async function checkUfo(player, dimension) {
    for (const [floor,rise] of [[180,104],[200,52]]) {
        dimension.getBlock({x:0,y:floor-1,z:0}).setType("minecraft:stone");
        player.setGameMode(GameMode.Creative);
        player.teleport({x:.5,y:floor,z:.5},{rotation:{x:0,y:0}});
        await system.waitTicks(5);
        await flyStar(player, dimension, floor, rise);
    }
    console.warn("SQ_BDS_PLACED ufo");
}

async function flyStar(player, dimension, floor, rise) {
    player.runCommand("function ufo");
    await system.waitTicks(160);
    const pos = (x,y,z) => ({x:x+.5,y:y+floor,z:z+20.5});
    const at = (x,y,z) => dimension.getBlock(pos(x,y,z));
    const stand = async (x,y,z) => {
        player.teleport(pos(x,y,z));
        await system.waitTicks(8);
    };
    const lever = async (x,y,z) => {
        if (!player.interactWithBlock(at(x,y+1,z).location)) throw Error("Lever "+z);
        await system.waitTicks(z===44 ? 82 : 50);
    };
    const arrived = (y,z) => {
        console.warn("SQ_BDS_STAR",JSON.stringify(player.location));
        if (Math.abs(player.location.y-y-floor)>.2 || Math.abs(player.location.z-z-20.5)>.6) throw Error("Missed "+z);
    };
    player.setGameMode(GameMode.Survival);
    await stand(0,0,28);
    // Let the player load the far end of the lab before inspecting the deck.
    await system.waitTicks(20);
    await lever(0,0,30);
    if (!at(0,0,36).isAir || at(0,0,44).typeId !== "minecraft:diamond_block") throw Error("No power");
    await stand(0,0,40);
    const lens = at(-4,0,40).getComponent("minecraft:inventory").container.getItem(13);
    const bag = player.getComponent("minecraft:inventory").container;
    player.selectedSlotIndex = 0;
    bag.setItem(0,lens);
    const mob = dimension.spawnEntity("minecraft:husk",pos(7,0,40));
    mob.addEffect("slowness",200,{amplifier:10});
    player.lookAtLocation(pos(7,1.3,40));
    await system.waitTicks(12);
    const health = () => mob.getComponent("minecraft:health").currentValue;
    const before = health();
    bag.setItem(0,new ItemStack("minecraft:spyglass"));
    player.useItemInSlot(0);
    await system.waitTicks(6);
    player.stopUsingItem();
    if (health() !== before) throw Error("Ordinary spyglass fired");
    bag.setItem(0,lens);
    at(3,1,40).setType("minecraft:stone");
    await system.waitTicks(5);
    player.useItemInSlot(0);
    await system.waitTicks(6);
    player.stopUsingItem();
    if (health() !== before) throw Error("Shot through a wall");
    at(3,1,40).setType("minecraft:air");
    await system.waitTicks(18);
    console.warn("SQ_BDS_AIM",player.getEntitiesFromViewDirection()[0]?.entity.typeId,player.useItemInSlot(0));
    await system.waitTicks(10);
    player.stopUsingItem();
    console.warn("SQ_BDS_HIT",before,health());
    if (health() >= before) throw Error("No pulse");
    mob.remove();
    await stand(0,0,42);
    at(0,rise,42).setType("minecraft:stone");
    await lever(0,0,44);
    arrived(0,42);
    at(0,rise,42).setType("minecraft:air");
    await lever(0,0,44);
    arrived(rise,42);
    await stand(4,rise,34);
    await lever(4,rise,32);
    for (const [start,plate,end] of [[32,30,21],[22,24,34]]) {
        await stand(0,rise,start);
        player.moveToLocation(pos(0,rise,plate));
        await system.waitTicks(12);
        player.stopMoving();
        await system.waitTicks(24);
        arrived(rise,end);
    }
    await stand(0,rise,42);
    await lever(0,rise,44);
    arrived(0,42);

}

async function checkVolcano(player, dimension) {
    player.runCommand("function volcano");
    await system.waitTicks(180);
    const manager = world.tickingAreaManager;
    await manager.createTickingArea("sq_ride", {
        dimension, from:{x:-36,y:199,z:3}, to:{x:36,y:249,z:78}
    });
    try {
        await system.waitTicks(10);
        const check = (x,y,z,expected) => {
            const b=dimension.getBlock({x,y:y+200,z}).typeId;
            if (b!=="minecraft:"+expected) throw Error([x,y,z,b,expected].join(" "));
        };
        const lava = () => dimension.getBlocks(
            new BlockVolume({x:-36,y:199,z:10},{x:36,y:249,z:78}),
            {includeTypes:["minecraft:lava","minecraft:flowing_lava"]}
        );
        const beds = channels.flat(2);
        const dry = lava().getCapacity();
        const checkChannels = wet => {
            let count = 0;
            for (const [x,y,z] of beds) {
                check(x,y,z,wet ? "lava" : "air");
                for (let h=0; h<5; h++) {
                    if (dimension.getBlock({x,y:200+y+h,z}).isLiquid) count++;
                }
            }
            // Check every drop for a connected curtain at least two blocks
            // across. Sources alone can leave a series of isolated ledges.
            if (wet) for (const path of channels) {
                for (let i=1; i<path.length; i++) {
                    const above = path[i-1];
                    const width = path[i].filter(([x,y,z]) => {
                        if (!above.some(([u]) => u===x)) return false;
                        for (let h=y+1; h<=above[0][1]; h++) {
                            if (!dimension.getBlock({x,y:200+h,z}).isLiquid) return false;
                        }
                        return true;
                    }).length;
                    if (width<2) throw Error("Broken lava curtain "+[...path[i][0],width]);
                }
            }
            // Every new fluid block must be inside an intended rock cut.
            const total = lava().getCapacity();
            if (total!==dry+count || (!wet && count)) {
                throw Error("Lava outside channels or incomplete drain "+[total,dry,count]);
            }
        };
        checkChannels(false);
        check(0,40,46,"lava");
        check(0,4,38,"lever");
        check(7,3,42,"golden_rail");
        // Bridge only the gap in the elevated test fixture. Walk from the
        // invocation point with normal collision and no pathfinding or flight.
        for (const z of [1,2]) dimension.getBlock({x:0,y:199,z}).setType("minecraft:stone");
        player.setGameMode(GameMode.Survival);
        const walk = async (x,z) => {
            const target = {x:x+.5,y:player.location.y,z:z+.5};
            player.moveToLocation(target);
            for (let i=0; i<40; i++) {
                await system.waitTicks(2);
                const pos = player.location;
                if (Math.hypot(pos.x-target.x,pos.z-target.z)<.35) {
                    player.stopMoving();
                    return;
                }
            }
            throw Error("Blocked walking to "+x+","+z+" at "+JSON.stringify(player.location));
        };
        const trip = async delay => {
            for (const [x,z] of [[0,10],[1,11],[1,21],[-6,21],[-6,24],[3,24],[3,30],[0,30],[0,36]]) {
                await walk(x,z);
            }
            console.warn("SQ_BDS_WALK reached heart",player.location.y);
            if (!player.interactWithBlock({x:0,y:204,z:38})) throw Error("Heart lever");
            await system.waitTicks(140);
            check(0,36,45,"shroomlight");
            check(4,41,39,"lava");
            check(15,3,18,"air");
            await walk(1,36);
            await walk(1,39);
            await walk(6,39);
            if (delay) await system.waitTicks(delay);
            if (!player.interactWithBlock({x:7,y:204,z:40})) throw Error("Dispatch lever");
            // A rider must reach all four sides at rim height, in order.
            const gates = [
                (x,y,z) => x>30 && y>220,
                (x,y,z) => x>11 && x<14 && z<48 && y>245,
                (x,y,z) => z<36 && x<2 && y>245,
                (x,y,z) => x<-10 && z>45 && y>245,
                (x,y,z) => z>56 && x>0 && y>245,
                (x,y,z) => z>74 && x<-30,
            ];
            let stage = 0;
            for (let i=0; i<100; i++) {
                await system.waitTicks(10);
                const {x,y,z} = player.location;
                if (stage<gates.length && gates[stage](x,y,z)) {
                    if (stage===2) {
                        checkChannels(true);
                        console.warn("SQ_BDS_RIM",x,y,z,"wet",lava().getCapacity());
                    }
                    stage++;
                }
                if (stage===gates.length && z<10 && x>-23 && x<-17 && Math.abs(y-201)<.5) {
                    await system.waitTicks(40);
                    const end = player.location;
                    if (Math.abs(end.x-x) > 2 || Math.abs(end.y-201)>.5) throw Error("Unstable stop");
                    checkChannels(true);
                    check(0,12,46,"lava");
                    check(1,12,45,"glass");
                    const cart = player.getComponent("minecraft:riding")?.entityRidingOn;
                    if (cart?.typeId !== "minecraft:minecart") throw Error("Lost rider");
                    cart.getComponent("minecraft:rideable").ejectRiders();
                    await system.waitTicks(20);
                    if (cart.isValid || player.location.y<199.99) throw Error("Dismount cart="+cart.isValid+" "+JSON.stringify(player.location));
                    await walk(-22,12);
                    await walk(-18,12);
                    if (player.getComponent("minecraft:health").currentValue<20) throw Error("Rider hurt");
                    await system.waitTicks(215);
                    checkChannels(false);
                    check(0,36,45,"red_glazed_terracotta");
                    console.warn("SQ_BDS_DRY",end.x,end.y,end.z,"dry",dry);
                    return;
                }
            }
            throw Error("Ride stalled at stage "+stage+" "+JSON.stringify(player.location));
        };
        await trip(0);
        // Return around the end of the rail without teleporting. Board late
        // enough that the unextended eruption would expire during the ride.
        await walk(-18,9);
        await walk(-13,9);
        await walk(-13,6);
        await walk(0,6);
        await trip(240);
        console.warn("SQ_BDS_PLACED volcano two Survival rides and resets");
    } finally {
        manager.removeTickingArea("sq_ride");
    }
}

world.afterEvents.worldLoad.subscribe(() => {
    system.run(async () => {
        const dimension = world.getDimension("overworld");
        const manager = world.tickingAreaManager;
        const id = "sq_bds_player";
        let player;
        try {
            await manager.createTickingArea(id, mode==="diagnostics" && ["village","castle","parkour"].includes(structure) ? {
                dimension, from:{x:-43,y:-64,z:0}, to:{x:43,y:255,z:102}
            } : {
                dimension, from: { x: -16, y: 197, z: mode==="rollercoaster" ? -32 : 0 }, to: { x: 17, y: 222, z: 42 }
            });
            dimension.getBlock({ x: 0, y: 199, z: 0 }).setType("minecraft:stone");
            const read = () => [[-6,206,16], [0,199,25], [-3,206,22]].map(
                ([x,y,z]) => dimension.getBlock({ x,y,z }).typeId).join(",");
            if (world.getAllPlayers().length || read() !== "minecraft:air,minecraft:air,minecraft:air") {
                throw Error("Expected empty site and no players");
            }
            const origin = { dimension, x: 0.5, y: 200, z: 0.5 };
            player = spawnSimulatedPlayer(origin, "Builder", GameMode.Creative);
            await system.waitTicks(4);
            player.teleport(origin, { rotation: { x: 0, y: 0 } });
            console.warn("SQ_BDS_PLAYER", player.typeId, String(player.getRotation().y));
            if (mode === "diagnostics") {
                if (["village","castle","parkour"].includes(structure)) {
                    const inspect = structure==="parkour" ? checkTrials : structure==="castle" ? checkCastle : checkVillage;
                    const ground = Math.max(64,dimension.getTopmostBlock({x:0,z:0},150).location.y+1);
                    dimension.getBlock({x:0,y:ground-1,z:0}).setType("minecraft:stone");
                    await inspect(player,dimension,ground);
                    await inspect(player,dimension,200);
                    return;
                }
                await diagnose(player, dimension);
                return;
            }
            if (mode === "rollercoaster") return await checkSerpent(player,dimension);
            if (mode === "ufo") return await checkUfo(player, dimension);
            if (mode === "volcano") return await checkVolcano(player, dimension);
            if (mode === "dungeon") {
                await checkDungeon(player, dimension);
                return;
            }
            if (mode === "ladders") {
                await checkLadders(player, dimension);
                return;
            }
            // The cottage requires a dry site. Ocean seeds can return the seabed.
            const surface = dimension.getTopmostBlock({x:0,z:0},190).location.y+1;
            const ground = Math.max(64, surface);
            console.warn("SQ_BDS_SITE",surface,ground);
            dimension.getBlock({x:0,y:ground-1,z:0}).setType("minecraft:stone");
            await checkCottage(player,dimension,ground);
            dimension.runCommand("fill -16 199 0 16 199 42 grass_block");
            await checkCottage(player,dimension,200);
            const blocks = read();
            console.warn("SQ_BDS_SAMPLES", blocks);
            if (blocks !== "minecraft:spruce_log,minecraft:oak_planks,minecraft:bed") {
                throw Error("Missing house samples");
            }
            console.warn("SQ_BDS_PLACED house");
        } catch (error) {
            console.error("SQ_BDS_FAILED", String(error), error.stack);
        } finally {
            if (player?.isValid) player.disconnect();
            if (manager.hasTickingArea(id)) manager.removeTickingArea(id);
            console.warn("SQ_BDS_FINISHED");
        }
    });
});
