import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { setImmediate } from "node:timers/promises";
import { runInNewContext } from "node:vm";

// Load the actual entry point against a small Bedrock test double.
const scripts = new URL("../squiggle-builds/scripts/", import.meta.url);
const source = name => readFileSync(new URL(name + ".js", scripts), "utf8");
const code = source("construction").replaceAll("export function", "function") +
    source("labyrinth").replaceAll("export ", "") +
    source("maze").replace(/^import .*$/gm, "").replaceAll("export ", "") +
    source("dungeon").replace(/^import .*$/gm, "").replaceAll("export ", "") +
    source("bunker").replace(/^import .*$/gm, "").replace("export const", "const") +
    source("rollercoaster").replace(/^import .*$/gm, "").replaceAll("export ", "") +
    source("ufo").replace(/^import .*$/gm, "").replaceAll("export ", "") +
    source("volcano").replace(/^import .*$/gm, "").replaceAll("export ", "") +
    source("main").replace(/^import .*$/gm, "");

const completion = "Squiggle Builds: pyramid complete! The Lost Pyramid awaits!";

function fixture() {
    const areas = new Set(), requests = [], logs = [], probes = [], timers = new Map();
    class ItemStack {
        constructor(typeId, amount = 1) { Object.assign(this, { typeId, amount }); }
    }
    const items = new Map(), chests = [];
    const inventory = { size: 27, emptySlotsCount: 27, setItem: (i, item) => items.set(i, item) };
    const events = {};
    const afterEvents = Object.fromEntries(["entityLoad", "itemStartUse", "worldLoad", "leverAction", "pressurePlatePush", "entityDie", "playerSpawn"].map(key =>
        [key, { subscribe(fn) { events[key] = fn; } }]));
    class BlockVolume {
        constructor(a, b) { this.a = a; this.b = b; }
    }
    const dimension = {
        heightRange: { min: -64, max: 320 },
        getPlayers: () => [player],
        getBlock({x, y, z}) {
            chests.push([x, y, z]);
            return { typeId: "minecraft:chest", getComponent: () => ({ container: inventory }) };
        },
        id: "minecraft:overworld",
        isChunkLoaded(point) { probes.push(point); return true; }
    };
    const manager = {
        hasCapacity: () => true,
        createTickingArea(id, bounds) {
            return new Promise((resolve, reject) => {
                requests.push({ id, bounds, reject, ready() { areas.add(id); resolve(); } });
            });
        },
        hasTickingArea: id => areas.has(id),
        removeTickingArea(id) { assert.ok(areas.delete(id)); }
    };
    class Player {
        location = { x: -0.5, y: 65.2, z: 0.1 };
        yaw = 0;
        dimension = dimension;
        isValid = true;
        messages = [];
        tags = new Set();
        commands = [];
        getRotation() { return { y: this.yaw }; }
        sendMessage(message) { this.messages.push(message); }
        addTag(tag) { this.tags.add(tag); return true; }
        removeTag(tag) { this.tags.delete(tag); }
        getTags() { return [...this.tags]; }
        hasTag(tag) { return this.tags.has(tag); }
        runCommand(cmd) {
            assert.equal(areas.size, 1);
            this.commands.push(cmd);
            assert.equal(this.tags.size, 1);
            this.armedTag = [...this.tags][0];
            this.tags.delete(this.armedTag);
            return { successCount: 1 };
        }
    }
    let receive;
    const system = {
        currentTick: 0,
        afterEvents: { scriptEventReceive: { subscribe(fn) { receive = fn; } } },
        runTimeout(fn, ticks) { timers.set(fn, ticks); return fn; },
        clearRun(fn) { timers.delete(fn); },
        waitTicks: async ticks => { assert.equal(ticks, 4); assert.equal(areas.size, 1); }
    };
    const log = (...args) => logs.push(args.join(" "));
    class MolangVariableMap {
        setColorRGB(name, rgb) { assert.equal(name, "variable.color"); this.rgb = rgb; }
    }
    runInNewContext(code, { MolangVariableMap, BlockVolume, Player, ItemStack, system, world: { afterEvents, tickingAreaManager: manager },
        console: { log, warn: log, error: log } });
    const player = new Player();
    const start = (sourceEntity = player, id = "squiggle:pyramid") => receive({ sourceEntity, id });
    function tick(ticks) {
        for (const [fn, delay] of [...timers]) {
            if (ticks === delay) { timers.delete(fn); fn(); }
        }
    }
    function clean() {
        assert.equal(areas.size + timers.size + player.tags.size, 0);
    }
    return { items, chests, events, system, player, Player, requests, manager, dimension, logs, probes, start, clean, tick };
}

test("all starting chunk offsets, headings and yaw ties use the original site and send one message", async () => {
    const { chests, items, player, requests, start, probes, logs, clean } = fixture();
    for (const [heading, dx, dz, angles] of [
        ["south", 0, 1, [-45, 0, 45]], ["west", -1, 0, [45.1, 90, 135]],
        ["north", 0, -1, [-180, -135.1, 135.1, 180]], ["east", 1, 0, [-135, -90, -45.1]]
    ]) {
        for (let i = 0; i < 256; i++) {
            const x = i%16-12, z = Math.floor(i/16)-9;
            player.location = { x: x+0.2, y: 65.5, z: z+0.7 };
            player.yaw = angles[i%angles.length];
            start();
            const { bounds: { from, to }, ready } = requests.pop();
            assert.deepEqual([from.x, from.y, from.z, to.x, to.y, to.z],
                [x+33*dx-30, 64, z+33*dz-30, x+33*dx+30, 102, z+33*dz+30]);
            player.yaw += 90;
            player.location.x += 0.9;
            assert.equal(player.commands.length, 0);
            ready();
            await setImmediate();
            assert.deepEqual(player.messages.splice(0), [completion]);
            assert.equal(player.commands.pop(), 'execute positioned ' + x + ' 65 ' + z +
                ' run function pyramid');
            assert.deepEqual(chests.pop(), [x+54*dx-14*dz, 67, z+54*dz+14*dx]);
            assert.equal(items.get(13).typeId, "minecraft:golden_helmet");
            assert.match(items.get(13).nameTag, /Crown of the Forgotten Pharaoh/);
            assert.equal(items.get(11).amount, 8);
            assert.equal(items.get(15).amount, 3);
            assert.equal(player.armedTag, 'sq_pyramid_' + heading);
            const expected = new Set();
            for (let a = from.x; a <= to.x; a++)
                for (let b = from.z; b <= to.z; b++) expected.add([a>>4,b>>4].join());
            assert.equal(probes.length, expected.size);
            assert.deepEqual(new Set(probes.splice(0).map(p => [p.x>>4,p.z>>4].join())), expected);
            clean();
        }
    }
    assert.deepEqual([...player.messages, ...logs], []);
});

test("timeout unlocks, late completion cannot release a newer area or construct", async () => {
    for (const late of ["ready", "reject"]) {
        const { player, Player, start, requests, tick, clean, logs } = fixture();
        start();
        const other = new Player();
        start(other);
        assert.equal(other.messages.length, 1);
        assert.equal(requests.length, 1);
        tick(200);
        await setImmediate();
        assert.match(player.messages[0], /timed out/);
        start();
        const [old, current] = requests;
        assert.notEqual(old.id, current.id);
        old[late](new Error("late rejection"));
        current.ready();
        await setImmediate();
        assert.equal(player.commands.length, 1);
        assert.deepEqual(player.messages.slice(1), [completion]);
        assert.match(logs[0], /timed out/);
        clean();
    }
});

test("ignore unrelated events and refuse invalid sites or insufficient capacity", () => {
    const { start, player, manager, requests, clean } = fixture();
    start({});
    start(player, "other:event");
    assert.equal(player.messages.length, 0);
    player.location.y = 283;
    start();
    player.location.y = -64;
    start();
    player.location.y = 65;
    manager.hasCapacity = () => false;
    start();
    assert.equal(player.messages.length, 3);
    assert.equal(requests.length, 0);
    clean();
});

test("abort before writes on invalid state and clean up command failures", async () => {
    for (const mode of ["disconnect", "dimension", "move", "chunk", "reject", "throw", "zero", "unfinished"]) {
        const { start, player, requests, dimension, logs, clean } = fixture();
        start();
        if (mode === "disconnect") player.isValid = false;
        if (mode === "dimension") player.dimension = { id: "minecraft:nether" };
        if (mode === "move") player.location.z = 3;
        if (mode === "chunk") dimension.isChunkLoaded = () => false;
        if (mode === "throw") player.runCommand = () => { throw Error("dispatch exception"); };
        if (mode === "zero") player.runCommand = () => ({ successCount: 0 });
        if (mode === "unfinished") player.runCommand = () => ({ successCount: 1 });
        if (mode === "reject") requests[0].reject(Error("load exception"));
        else requests[0].ready();
        await setImmediate();
        assert.equal(player.commands.length, 0);
        assert.ok(!player.messages.includes(completion));
        if (!["disconnect", "dimension", "move"].includes(mode)) {
            assert.equal(logs.length, 1);
            assert.doesNotMatch(logs[0], /dispatch exception|load exception/);
            assert.match(player.messages[0], /stopped/);
        }
        clean();
    }
});

test("transient cleanup error gets one bounded retry", async () => {
    const { start, manager, requests, logs, tick, clean } = fixture();
    const remove = manager.removeTickingArea;
    manager.removeTickingArea = () => { throw Error("cleanup exception"); };
    start();
    requests[0].ready();
    await setImmediate();
    assert.match(logs[0], /releasing area Error/);
    manager.removeTickingArea = remove;
    tick(1);
    clean();
});

test("completion waits for placement checks and skips disconnected players", async () => {
    for (const disconnect of [false, true]) {
        const { player, requests, start, system, clean, logs } = fixture();
        let finish;
        system.waitTicks = () => new Promise(resolve => { finish = resolve; });
        start();
        requests[0].ready();
        await setImmediate();
        assert.equal(player.commands.length, 1);
        assert.deepEqual(player.messages, []);
        player.isValid = !disconnect;
        finish();
        await setImmediate();
        assert.deepEqual(player.messages, disconnect ? [] : [completion]);
        assert.deepEqual(logs, []);
        clean();
    }
});

test("rejoining after an unacknowledged placement clears only pack dispatch tags", async () => {
    const f = fixture();
    f.player.runCommand = () => ({ successCount: 1 }); // no acknowledgement
    f.system.waitTicks = async () => { f.player.isValid = false; };
    f.start(f.player, "squiggle:arena");
    f.requests.shift().ready();
    await setImmediate();
    assert.deepEqual(f.player.messages, []);
    assert.deepEqual([...f.player.tags], ["sq_arena_raise_south"]);

    const player = new f.Player();
    player.tags = new Set([...f.player.tags, "sq_shrine", "sq_bunker_entry7_west",
        "sq_pyramid_north", "sq_atlantis_plant_south", "sq_maze_finish3_east",
        "sq_treehouse_grow_west", "sq_dungeon_keep_south", "sq_arena_team_south", "vip"]);
    f.events.playerSpawn({ player, initialSpawn: false });
    assert.ok(player.hasTag("sq_arena_raise_south"));
    f.events.playerSpawn({ player, initialSpawn: true });
    assert.deepEqual([...player.tags], ["sq_arena_team_south", "vip"]);
    player.runCommand = function (cmd) {
        assert.ok(this.hasTag("sq_arena_raise_south"));
        this.removeTag("sq_arena_raise_south");
        return { successCount: 1 };
    };
    f.system.waitTicks = async () => {};
    f.start(player, "squiggle:arena");
    assert.deepEqual(player.messages, []);
    f.requests.shift().ready();
    await setImmediate();
    assert.match(player.messages[0], /arena complete/);
    assert.deepEqual([...player.tags], ["sq_arena_team_south", "vip"]);
});

test("inaccessible neighbours on unrelated levers and plates cannot trigger puzzles", () => {
    const { events, player, logs, clean } = fixture();
    const block = { typeId: "minecraft:polished_blackstone_pressure_plate",
        below() { throw Error("outside world"); } };
    events.leverAction({ player, block });
    events.pressurePlatePush({ source: player, block });
    assert.equal(logs.length, 2);
    assert.deepEqual(player.messages, []);
    clean();
});

test("the shrine routes either lever edge to the original block and never rebuilds", () => {
    const { events, player, requests, clean, tick, logs } = fixture();
    const gem = { typeId: "minecraft:amethyst_block" };
    const empty = () => undefined;
    const block = {
        location: { x: 15, y: 30, z: -6 }, below: () => gem,
        north: empty, east: empty, south: empty, west: empty
    };
    let calls = 0;
    player.runCommand = command => {
        calls++;
        assert.equal(command, "execute positioned 15 30 -6 run function pyramid");
        assert.ok(player.hasTag("sq_shrine"));
        player.removeTag("sq_shrine");
    };
    events.leverAction({ player, block });
    assert.equal(calls, 0);
    block.west = () => gem;
    for (const isPowered of [true, false]) events.leverAction({ player, block, isPowered });
    assert.equal(calls, 2);
    assert.deepEqual(requests, []);
    assert.deepEqual(player.messages, []);
    clean();
    player.runCommand = () => { throw Error("failed dispatch"); };
    events.leverAction({ player, block });
    tick(4);
    assert.match(logs[0], /shrine interaction/);
    clean();
});

test("discovery is local to the player on the marked threshold", () => {
    const { events, player } = fixture();
    const messages = [];
    player.onScreenDisplay = { setActionBar: message => messages.push(message) };
    const block = {
        typeId: "minecraft:polished_blackstone_pressure_plate",
        below: () => ({ typeId: "minecraft:emerald_block" }), above: () => undefined
    };
    events.pressurePlatePush({ block, source: player });
    block.above = n => n === 3 && ({ typeId: "minecraft:amethyst_block" });
    events.pressurePlatePush({ block, source: {} });
    events.pressurePlatePush({ block, source: player });
    assert.equal(messages.length, 1);
    assert.match(messages[0], /Tomb of the Forgotten Pharaoh/);
});

test("never overwrite an occupied chest or claim success if furnishing failed", async () => {
    const { start, dimension, player, requests, clean } = fixture();
    let writes = 0;
    dimension.getBlock = () => ({
        typeId: "minecraft:chest",
        getComponent: () => ({ container: { size: 27, emptySlotsCount: 26, setItem() { writes++; } } })
    });
    start();
    requests[0].ready();
    await setImmediate();
    assert.equal(writes, 0);
    assert.equal(player.messages.length, 1);
    assert.match(player.messages[0], /stopped/);
    clean();
});

function bunkerSite(y) {
    const f = fixture();
    f.player.location = { x: 0, y, z: 0 };
    f.dimension.containsBlock = () => { throw new Error("Unexpected terrain scan"); };
    f.dimension.getBlock = ({ x, z }) => {
        assert.ok(f.player.armedTag?.includes("plant"), "Only verify the finished farm");
        const turn = ["south","west","north","east"].findIndex(h => f.player.armedTag.endsWith(h));
        const side = [x,z,-x,-z][turn];
        const ahead = [z,-x,-z,x][turn];
        assert.ok(ahead >= 24 && ahead <= 29 && [7,8,10].includes(side));
        return { typeId: side === 10 ? "minecraft:carrots" : "minecraft:wheat" };
    };
    f.player.phases = [];
    const run = f.player.runCommand.bind(f.player);
    f.player.runCommand = cmd => {
        f.player.phases.push([...f.player.tags][0]);
        return run(cmd);
    };
    return { ...f, bunker: () => f.start(f.player, "squiggle:bunker") };
}

test("one bunker ignores terrain and fits the original site at every heading and height", async () => {
    for (const [heading, yaw, dx, dz] of [
        ["south", 45, 0, 1], ["west", 90, -1, 0], ["north", 180, 0, -1], ["east", -90, 1, 0]
    ]) {
        for (const [y, floor, rise] of [[70,62,7], [-60,-63,2], [-64,-63,0], [319,309,7]]) {
            const f = bunkerSite(y);
            f.player.yaw = yaw;
            f.bunker();
            assert.deepEqual(f.player.commands, []);
            f.player.yaw += 90;
            const { from, to } = f.requests[0].bounds;
            assert.deepEqual([from.x,from.y,from.z,to.x,to.y,to.z],
                [dx ? Math.min(dx,40*dx) : -18, floor, dz ? Math.min(dz,40*dz) : -18,
                 dx ? Math.max(dx,40*dx) : 18, floor+10, dz ? Math.max(dz,40*dz) : 18]);
            f.requests[0].ready();
            await setImmediate();
            assert.deepEqual(f.player.phases, ["base","entry"+rise,"plant"].map(p => "sq_bunker_"+p+"_"+heading));
            assert.deepEqual(f.player.commands, Array(3).fill(`execute positioned 0 ${floor} 0 run function bunker`));
            assert.equal(f.player.messages.length, 1);
            assert.match(f.player.messages[0], /bunker complete!/);
            assert.deepEqual(f.logs, []);
            f.clean();
        }
    }
});

test("players in the build footprint are still protected", async () => {
    const f = bunkerSite(70);
    f.dimension.getPlayers = () => [{ location: { x: 1, z: 35 } }];
    f.bunker();
    f.requests[0].ready();
    await setImmediate();
    assert.deepEqual(f.player.commands, []);
    assert.match(f.player.messages[0], /step clear/);
    f.clean();
});

test("planting waits for placement and a missed crop check never reports success", async () => {
    const f = bunkerSite(70);
    const run = f.player.runCommand;
    f.player.runCommand = cmd => {
        const result = run(cmd);
        if (f.player.armedTag.includes("plant")) f.player.tags.add(f.player.armedTag);
        return result;
    };
    f.bunker();
    f.requests[0].ready();
    await setImmediate();
    assert.equal(f.player.commands.length, 3);
    assert.match(f.player.messages.join(), /stopped/);
    f.clean();
});

test("a carrot lost after planting prevents the completion message", async () => {
    const f = bunkerSite(70);
    const get = f.dimension.getBlock;
    f.dimension.getBlock = point => point.x === 10 && point.z === 26 && point.y === 64
        ? { typeId: "minecraft:air" } : get(point);
    f.bunker();
    f.requests[0].ready();
    await setImmediate();
    assert.match(f.logs[0], /checking finished build/);
    assert.deepEqual(f.player.messages, ["Build stopped. Check the site before retrying."]);
    f.clean();
});

test("pyramid and bunker share the lock and isolate late loads", async () => {
    const f = bunkerSite(70);
    f.bunker();
    f.start();
    assert.equal(f.requests.length, 1);
    f.tick(200);
    await setImmediate();
    f.requests[0].ready();
    await setImmediate();
    assert.deepEqual(f.player.commands, []);
    f.clean();
});

test("bunker stops before placement on missing chunks", async () => {
    const f = bunkerSite(70);
    f.dimension.isChunkLoaded = () => false;
    f.bunker();
    f.requests[0].ready();
    await setImmediate();
    assert.deepEqual(f.player.commands, []);
    assert.match(f.player.messages[0], /stopped/);
    assert.match(f.logs[0], /Missing chunk/);
    f.clean();
});

// Simulate persistent world blocks separately from each script VM.
const seals = [[-31,12,-6,"emerald_block"], [31,12,-3,"amethyst_block"],
               [-31,74,3,"diamond_block"], [31,74,6,"gold_block"]];
function sanctuary(dx, dz, offset, blocks = new Map(), near = false) {
    const pos = (s,y,f) => ({ x: offset+dz*s+dx*f, y: 80+y, z: dz*f-dx*s });
    const sounds = [];
    const dimension = {
        id: "minecraft:overworld",
        playSound(...args) { sounds.push(args); },
        isChunkLoaded: () => true,
        getBlock(location) {
            const key = [location.x,location.y,location.z].join();
            if (!blocks.has(key)) blocks.set(key, {
                dimension, location, typeId: "minecraft:air",
                below(n=1) { return dimension.getBlock({ ...location, y: location.y-n }); },
                setType(type) { this.typeId = type; }
            });
            return blocks.get(key);
        }
    };
    const at = (...p) => dimension.getBlock(pos(...p));
    const set = (s,y,f,id) => at(s,y,f).setType("minecraft:"+id);
    set(0,5,51,"lodestone");
    for (const x of [-2,2]) for (const z of [41,45]) set(x,0,z,"redstone_lamp");
    for (let x=-6;x<=6;x++) set(x,6,50,"redstone_lamp");
    for (let x=-1;x<=1;x++) for (let y=0;y<5;y++) set(x,y,51,"iron_block");
    const levers = seals.map(([s,f,i,gem]) => {
        if (near) {
            s = 21*Math.sign(s);
            set(s,0,f+1,"chiseled_stone_bricks");
        }
        set(s,0,f,"lodestone");
        set(s,-1,f,gem);
        set(s,1,f+1,gem);
        set(s,2,f+1,"redstone_lamp");
        set(i,1,50,gem);
        set(i,2,50,"redstone_lamp");
        return at(s,1,f);
    });
    function use(vm, i) {
        const feedback = [];
        vm.player.playSound = () => {};
        vm.player.onScreenDisplay = { setActionBar: message => feedback.push(message) };
        vm.events.leverAction({ player: vm.player, block: levers[i] });
        return feedback;
    }
    return { at, use, sounds };
}

test("a missing sanctuary chunk loads before the first flick and releases on every exit", async () => {
    for (const [dx,dz] of [[0,1],[-1,0],[0,-1],[1,0]]) {
        for (const outcome of ["success","disconnect","damage","unloaded","rejected"]) {
            const f = fixture();
            const site = sanctuary(dx,dz,-17);
            const gate = site.at(6,2,50);
            const dim = gate.dimension;
            const chunk = p => [Math.floor(p.x/16),Math.floor(p.z/16)].join();
            dim.isChunkLoaded = p => chunk(p)!==chunk(gate.location);
            const messages = site.use(f,0);
            assert.equal(messages.length,0);
            assert.equal(site.at(-31,2,13).typeId,"minecraft:redstone_lamp");
            const [load] = f.requests;
            const {from,to} = load.bounds;
            for (const x of [-6,6]) for (const z of [41,51]) {
                const p = site.at(x,0,z).location;
                assert.ok(from.x<=p.x && p.x<=to.x && from.z<=p.z && p.z<=to.z);
            }
            if (outcome==="disconnect") f.player.isValid = false;
            if (outcome==="damage") site.at(-6,1,50).typeId = "minecraft:air";
            if (outcome==="rejected") load.reject(Error("capacity"));
            else {
                if (outcome!=="unloaded") dim.isChunkLoaded = () => true;
                load.ready();
            }
            await setImmediate();
            f.clean();
            if (outcome==="success") {
                assert.match(messages[0],/1\/4/);
                assert.equal(site.at(-6,2,50).typeId,"minecraft:sea_lantern");
                assert.match(site.use(f,0)[0],/1\/4/);
                assert.equal(f.requests.length,1);
            } else {
                assert.equal(site.at(-6,2,50).typeId,"minecraft:redstone_lamp");
                assert.equal(f.player.messages.length,outcome==="disconnect" ? 0 : 1);
            }
        }
    }
});

test("alternate shrine sockets reach the same gate after reload in every heading", () => {
    for (const [dx,dz] of [[0,1],[-1,0],[0,-1],[1,0]]) {
        const site = sanctuary(dx,dz,0,new Map(),true);
        for (const [i,[s,f,x]] of seals.entries()) {
            site.use(fixture(), i);
            assert.equal(site.at(21*Math.sign(s),2,f+1).typeId, "minecraft:sea_lantern");
            assert.equal(site.at(x,2,50).typeId, "minecraft:sea_lantern");
        }
        assert.equal(site.at(0,0,51).typeId, "minecraft:air");
    }
});

test("all seal subsets, every next lever, reload, four headings and independent gates", () => {
    for (const [dx,dz] of [[0,1],[-1,0],[0,-1],[1,0]]) {
        const vm = fixture(), reload = fixture();
        for (let mask=0; mask<16; mask++) for (let i=0; i<4; i++) {
            const blocks = new Map();
            const one = sanctuary(dx,dz,0,blocks), other = sanctuary(dx,dz,110,blocks);
            for (let j=3;j>=0;j--) if (mask & 1<<j) one.use(vm,j);
            const state = mask | 1<<i;
            const [text] = one.use(reload,i);
            const open = state === 15;
            assert.equal(text.includes("gate is open"), open);
            one.use(reload,i);
            for (const f of [vm,reload]) {
                for (let t=1;t<=21;t+=4) f.tick(t);
                f.clean();
                assert.deepEqual(f.logs, []);
            }
            assert.equal(one.sounds.length, open ? 6 : 0);
            for (let j=0;j<4;j++) {
                const [s,f,x] = seals[j];
                const expected = state & 1<<j ? "minecraft:sea_lantern" : "minecraft:redstone_lamp";
                assert.equal(one.at(x,2,50).typeId, expected);
                assert.equal(one.at(s,2,f+1).typeId, expected);
                assert.equal(other.at(x,2,50).typeId, "minecraft:redstone_lamp");
            }
            for (let x=-1;x<=1;x++) for (let y=0;y<5;y++) {
                assert.equal(one.at(x,y,51).typeId, open ? "minecraft:air" : "minecraft:iron_block");
                assert.equal(other.at(x,y,51).typeId, "minecraft:iron_block");
            }
        }
    }
});

function mazeSite() {
    const f = fixture();
    const volumes = [], waits = [], phases = [];
    f.player.location = { x: -7.5, y: -60, z: 8.25 };
    const get = f.dimension.getBlock;
    f.dimension.getBlock = point => {
        if (point.y === -58) return { typeId: "minecraft:redstone_lamp" };
        if (point.y === -61) {
            const distances = [Math.abs(point.x+8), Math.abs(point.z-8)];
            if (distances.includes(20) || distances.includes(23)) return { typeId: "minecraft:daylight_detector_inverted" };
            if (distances.includes(25) || distances.includes(28)) return { typeId: "minecraft:daylight_detector" };
            return { typeId: "minecraft:sticky_piston" };
        }
        return get(point);
    };
    f.dimension.containsBlock = () => false;
    f.dimension.fillBlocks = ({ a,b }, type) => {
        assert.equal(type, "minecraft:air");
        assert.equal(f.probes.length, 36);
        assert.equal(f.player.messages.length, 0);
        volumes.push([a,b]);
    };
    const run = f.player.runCommand.bind(f.player);
    f.player.runCommand = command => {
        const result = run(command);
        phases.push(f.player.armedTag);
        return result;
    };
    f.system.waitTicks = async ticks => { waits.push(ticks); };
    return { ...f, volumes, waits, phases, maze: () => f.start(f.player,"squiggle:maze") };
}

test("maze fits exactly 36 chunks at every chunk offset and heading", () => {
    const f = mazeSite();
    let checks = 0;
    for (const [yaw,dx,dz] of [[0,0,1],[90,-1,0],[180,0,-1],[-90,1,0]]) {
        for (let x=-16; x<0; x++) for (let z=1; z<=16; z++) {
            f.player.location = { x:x+0.9, y:65, z:z+0.1 };
            f.player.yaw = yaw;
            f.manager.hasCapacity = ({from,to}) => {
                assert.deepEqual([from.x,from.y,from.z,to.x,to.y,to.z],
                    [x+43*dx-40,63,z+43*dz-40,x+43*dx+40,81,z+43*dz+40]);
                assert.equal(((to.x>>4)-(from.x>>4)+1)*((to.z>>4)-(from.z>>4)+1),36);
                checks++;
                return false;
            };
            f.maze();
        }
    }
    assert.equal(checks,1024);
    assert.ok(f.player.messages.every(m => m.includes("capacity")));
    assert.deepEqual(f.requests, []);
    assert.deepEqual(f.logs, []);
    f.clean();
});

test("maze carves only validated grid seams in batches at the captured heading", async () => {
    for (const [yaw,dx,dz,heading] of [[0,0,1,"south"],[90,-1,0,"west"],[180,0,-1,"north"],[-90,1,0,"east"]]) {
        const f = mazeSite();
        f.player.yaw = yaw;
        f.maze();
        f.player.yaw += 90;
        f.player.location.x += 0.1;
        assert.equal(f.player.commands.length,0);
        f.requests[0].ready();
        await setImmediate();
        assert.deepEqual(f.logs,[]);
        assert.equal(f.phases.length, 2);
        assert.equal(f.phases[0], "sq_maze_walls_"+heading);
        assert.match(f.phases[1], new RegExp("^sq_maze_finish[0-3]_"+heading+"$"));
        assert.deepEqual(f.waits,[4,1,1,1,1,4]);
        assert.equal(f.volumes.length, 152);
        const unique = new Set();
        for (const points of f.volumes) {
            const [[x,y,z],[u,v,t]] = points.map(p =>
                [dz*(p.x+8)-dx*(p.z-8),p.y+60,dx*(p.x+8)+dz*(p.z-8)]);
            assert.equal(y,0);
            assert.equal(v,3);
            const canal = z === t && x <= -35 && z > 43;
            assert.equal(Math.abs(u-x)+Math.abs(t-z),canal ? 3 : 2);
            assert.ok(x === u ? Math.abs(x)%5 === 4 : Math.abs(z-43)%5 === 4);
            assert.ok(Math.abs(x) <= 38 && Math.abs(z-43) <= 38);
            unique.add([x,z].join());
        }
        assert.equal(unique.size,152);
        assert.equal(f.chests.length,14);
        assert.equal(f.player.messages.length,1);
        assert.match(f.player.messages[0], /maze complete!/);
        f.clean();
    }
});

test("incomplete solar gates cannot produce a maze completion", async () => {
    const f = mazeSite();
    f.dimension.getBlock = () => ({ typeId: "minecraft:air" });
    f.maze();
    f.requests[0].ready();
    await setImmediate();
    assert.match(f.player.messages[0], /stopped/);
    assert.match(f.logs[0], /checking finished build/);
    assert.equal(f.chests.length,0);
    f.clean();
});

test("maze bedrock guard, failed cut, cancellation and timeout release the site", async () => {
    for (const mode of ["bedrock","timeout","missing","failed","disconnect","throw"]) {
        const f = mazeSite();
        if (mode === "bedrock") f.dimension.containsBlock = () => true;
        if (mode === "missing") f.dimension.isChunkLoaded = () => false;
        if (mode === "failed") f.dimension.containsBlock = (_,filter) => !!filter.excludeTypes;
        if (mode === "throw") f.dimension.fillBlocks = () => { throw Error("private message"); };
        if (mode === "disconnect") f.system.waitTicks = async t => { if (t===1) f.player.isValid=false; };
        f.maze();
        if (mode === "timeout") {
            f.tick(200);
            await setImmediate();
        }
        f.requests[0].ready();
        await setImmediate();
        assert.equal(f.player.commands.length,["failed","disconnect","throw"].includes(mode) ? 1 : 0);
        assert.equal(f.chests.length,0);
        assert.doesNotMatch(f.player.messages.join(), /complete!/);
        assert.doesNotMatch(f.logs.join(), /private message/);
        if (mode === "disconnect") assert.equal(f.volumes.length,32);
        f.clean();
    }
});

test("every landing plate and heading starts one local show only after all seals and gate opening", () => {
    for (const [dx,dz] of [[0,1],[-1,0],[0,-1],[1,0]]) {
        for (const lane of [-1,0,1]) for (const row of [75,76]) {
            const vm = fixture(), reload = fixture(), blocks = new Map(), titles = [], sparks = [];
            function landing(offset) {
                const site = sanctuary(dx,dz,offset,blocks);
                const {at} = site;
                const plate = at(lane,13,row);
                plate.typeId = "minecraft:stone_pressure_plate";
                plate.below().typeId = "minecraft:chiseled_stone_bricks";
                plate.dimension.heightRange = { max: 320 };
                plate.dimension.spawnParticle = (...args) => sparks.push(args);
                at(0,12,77).typeId = "minecraft:lodestone";
                seals.forEach((s,i) => at(2*i-3,12,78).typeId = "minecraft:"+s[3]);
                function step(f) {
                    f.player.onScreenDisplay = { setTitle: (text, options) => titles.push([text, options.subtitle]) };
                    f.events.pressurePlatePush({ block:plate, source:f.player });
                }
                return { ...site, step };
            }
            const a = landing(0), b = landing(110);
            a.step(vm);
            for (let i=0; i<3; i++) a.use(vm,i);
            a.step(vm);
            a.use(vm,3);
            a.at(1,4,51).typeId = "minecraft:iron_block";
            a.step(vm);
            a.at(1,4,51).typeId = "minecraft:air";
            assert.deepEqual(titles, []);
            a.step(vm);
            a.step(reload);
            b.step(reload);
            assert.deepEqual(titles, [["You have conquered", "the Living Labyrinth!"]]);
            assert.equal(b.at(0,12,77).typeId, "minecraft:lodestone");
            for (let t=1;t<=100;t++) vm.tick(t);
            assert.equal(a.sounds.filter(([id]) => id === "firework.blast").length, 7);
            assert.equal(new Set(sparks.filter(s => s[2]).map(s => s[2].rgb)).size,4);
            assert.ok(sparks.every(([,p]) => p.y > 93 && Math.abs(dx*(p.x-0.5)+dz*(p.z-0.5)-83)<0.001));
            a.step(reload);
            assert.equal(titles.length, 1);
            for (let i=0;i<4;i++) b.use(reload,i);
            b.step(reload);
            assert.equal(titles.length, 2);
            for (let t=1;t<=100;t++) reload.tick(t);
            for (const f of [vm,reload]) {
                assert.deepEqual(f.logs, []);
                f.clean();
            }
        }
    }
});

test("Lost Canopy loads its exact flat-world footprint and preserves the original heading", async () => {
    const f = fixture();
    for (const [yaw,dx,dz,heading] of [[0,0,1,"south"],[90,-1,0,"west"],[180,0,-1,"north"],[-90,1,0,"east"]]) {
        for (let x=-16;x<0;x++) for (let z=0;z<16;z++) {
            f.player.location = {x:x+0.25,y:-60,z:z+0.75};
            f.player.yaw = yaw;
            f.dimension.getBlock = point => {
                assert.deepEqual([point.x,point.y,point.z],[x+11*dz+20*dx,-25,z+20*dz-11*dx]);
                return { typeId: z%2 ? "minecraft:water" : "minecraft:flowing_water" };
            };
            f.start(f.player,"squiggle:treehouse");
            const {bounds:{from,to},ready} = f.requests.pop();
            assert.deepEqual([from.x,from.y,from.z,to.x,to.y,to.z],
                [x+31*dx-28,-62,z+31*dz-28,x+31*dx+28,-12,z+31*dz+28]);
            f.player.yaw += 90;
            assert.equal(f.player.commands.length,0);
            ready();
            await setImmediate();
            assert.equal(f.probes.splice(0).length, ((to.x>>4)-(from.x>>4)+1)*((to.z>>4)-(from.z>>4)+1));
            assert.equal(f.player.armedTag,"sq_treehouse_grow_"+heading);
            assert.deepEqual(f.player.commands.splice(0),[`execute positioned ${x} -60 ${z} run function treehouse`]);
            assert.equal(f.player.messages.length,1);
            assert.match(f.player.messages.pop(),/^Squiggle Builds: treehouse complete!/);
            f.clean();
        }
    }
});

test("treehouse shares the build lock and never announces a missing placement or late load", async () => {
    for (const late of [false,true]) {
        const f = fixture();
        f.player.runCommand = () => ({successCount:1}); // acknowledgement tag still present
        f.start(f.player,"squiggle:treehouse");
        f.start(f.player,"squiggle:pyramid");
        assert.equal(f.requests.length,1);
        assert.match(f.player.messages.shift(), /Another build is loading/);
        if (late) {
            f.tick(200);
            await setImmediate();
        }
        f.requests[0].ready();
        await setImmediate();
        assert.equal(f.player.messages.length,1);
        assert.match(f.player.messages[0], late ? /timed out/ : /stopped/);
        f.clean();
    }
});

test("a missing waterfall source prevents treehouse completion", async () => {
    const f = fixture();
    f.dimension.getBlock = () => ({ typeId: "minecraft:air" });
    f.start(f.player,"squiggle:treehouse");
    f.requests[0].ready();
    await setImmediate();
    assert.match(f.player.messages[0], /stopped/);
    assert.match(f.logs[0], /checking finished build/);
    f.clean();
});

test("Atlantis anchors to the surface or dry ground and checks the planted greenhouse before loot", async () => {
    for (const [feet, top, floor, missing] of [[61,62,47,37],[61,62,47,29],[61,62,47], [65,62,47], [-60,null,-61], [-59,-59,-61]]) {
        const f = fixture();
        f.player.location.y = feet;
        const chest = f.dimension.getBlock({});
        const conduit = { typeId: "minecraft:conduit", setWaterlogged(value) { this.isWaterlogged = value; } };
        f.dimension.getBlock = ({x,y,z}) => {
            if (z === 0) return { typeId: top !== null && y <= top ? "minecraft:water" : "minecraft:air" };
            if (x >= 18 && x <= 22 && y === floor+2 && [29,31,35,37].includes(z)) {
                if (x === 22 && z === missing) return { typeId: "minecraft:air" };
                return { typeId: z < 33 ? "minecraft:wheat" : "minecraft:carrots" };
            }
            if (x === 13 && y === floor+3 && z === 10) return conduit;
            if (x === -4 && y === floor && z === 9) return { typeId: "minecraft:water" };
            if (x === -26 && y === floor+1 && z === 30) return { typeId: "minecraft:bed" };
            if (x === 19 && y === floor+1 && z === 53) return chest;
        };
        f.start(f.player,"squiggle:atlantis");
        assert.equal(f.requests[0].bounds.from.y, floor-2);
        f.player.yaw = 90;
        f.requests[0].ready();
        await setImmediate();
        assert.deepEqual(f.player.commands, Array(3).fill("execute positioned -1 "+floor+" 0 run function atlantis"));
        assert.equal(f.player.armedTag, "sq_atlantis_plant_south");
        if (missing) {
            assert.match(f.player.messages[0], /Build stopped/);
            assert.equal(f.items.size, 0);
            f.clean();
            continue;
        }
        assert.equal(conduit.isWaterlogged, true);
        assert.equal(f.items.get(13).typeId, "minecraft:heart_of_the_sea");
        assert.match(f.player.messages[0], /atlantis complete!/);
        f.clean();
    }
});

test("Atlantis never drains an unconfirmed shell", async () => {
    const f = fixture();
    f.player.runCommand = cmd => { f.player.commands.push(cmd); return { successCount: 1 }; };
    f.start(f.player,"squiggle:atlantis");
    f.requests[0].ready();
    await setImmediate();
    assert.equal(f.player.commands.length,1);
    assert.match(f.player.messages[0], /Build stopped/);
    assert.equal(f.items.size,0);
    f.clean();
});

test("Colosseum captures its rectangular footprint and heading on shallow chunk edges", async () => {
    const f = fixture();
    for (const [yaw,dx,dz,heading] of [[0,0,1,"south"],[90,-1,0,"west"],[180,0,-1,"north"],[-90,1,0,"east"]]) {
        for (const x of [-17,-16,15,16]) {
            f.player.location = {x:x+0.25,y:-60,z:15.75};
            f.player.yaw = yaw;
            f.start(f.player,"squiggle:arena");
            const {bounds:{from,to},ready} = f.requests.pop();
            const w = dx ? 34 : 42, d = dx ? 42 : 34;
            assert.deepEqual([from.x,from.y,from.z,to.x,to.y,to.z],
                [x+37*dx-w,-61,15+37*dz-d,x+37*dx+w,-34,15+37*dz+d]);
            f.player.yaw += 90;
            ready();
            await setImmediate();
            assert.equal(f.probes.splice(0).length, ((to.x>>4)-(from.x>>4)+1)*((to.z>>4)-(from.z>>4)+1));
            assert.equal(f.player.armedTag,"sq_arena_raise_"+heading);
            assert.deepEqual(f.player.commands.splice(0),[`execute positioned ${x} -60 15 run function arena`]);
            assert.match(f.player.messages.pop(),/^Squiggle Builds: arena complete!/);
            f.clean();
        }
    }
});

test("bunkers use the local dimension and its height limits", async () => {
    for (const [id,max] of [["minecraft:nether",128],["minecraft:the_end",256]]) {
        const f = bunkerSite(max-1);
        Object.assign(f.dimension, { id, heightRange: { min:0, max } });
        f.bunker();
        const { bounds, ready } = f.requests[0];
        assert.equal(bounds.dimension, f.dimension);
        assert.equal(bounds.to.y, max-1);
        ready();
        await setImmediate();
        assert.match(f.player.messages[0], /bunker complete!/);
        f.clean();

        f.start(f.player,"squiggle:arena");
        assert.equal(f.requests.length,1);
        assert.match(f.player.messages.at(-1), /vertical space/);
        f.clean();
    }
});

test("volcano cycles hold the slopes, reject damaged outlets and reset after reload", async () => {
    const dark = "minecraft:red_glazed_terracotta", light = "minecraft:shroomlight";
    const air = "minecraft:air", lava = "minecraft:lava";
    const saved = new Map(), areas = new Set(), waits = [];
    function chamber(id) {
        const cells = new Map();
        const dimension = {
            id, heightRange: {max: id==="nether" ? 51 : 120}, playSound() {},
            peak:0,
            spawnParticle(name, pos) {
                assert.ok(pos.y<this.heightRange.max);
                this.peak = Math.max(this.peak,pos.y);
            },
            getBlock({x,y,z}) {
                return cells.get([Math.floor(x),y,Math.floor(z)].join()) ?? {typeId:"minecraft:basalt"};
            }
        };
        function put(x, y, z, typeId) {
            const b = { typeId, location:{x,y,z}, get isAir() { return this.typeId===air; },
                below() { return this.offset({x:0,y:-1,z:0}); },
                offset(d) { return dimension.getBlock({x:x+d.x,y:y+d.y,z:z+d.z}); },
                history:[], setType(value) { this.history.push(value); this.typeId = value; } };
            cells.set([x,y,z].join(), b);
            return b;
        }
        const base = put(0,-1,0,"minecraft:ancient_debris");
        const block = { dimension, location:{x:0,y:0,z:0}, below:()=>base };
        put(0,-2,0,"minecraft:lodestone");
        put(1,-2,0,"minecraft:gilded_blackstone");
        put(8,-1,0,"minecraft:crying_obsidian");
        put(8,36,0,lava);
        const core = put(7,0,0,dark);
        const floor = put(0,-2,2,dark);
        const replaced = put(7,4,0,"minecraft:diamond_block");
        const flow = Array.from({length:5}, (_,i) => put(1,37+i,-4,air));
        return {block,core,floor,replaced,flow,put};
    }
    const a = chamber("overworld"), b = chamber("nether");
    const world = {
        getDimension: id => id==="nether" ? b.block.dimension : a.block.dimension,
        getDynamicProperty: key => saved.get(key),
        setDynamicProperty: (key,v) => v===undefined ? saved.delete(key) : saved.set(key,v),
        getDynamicPropertyIds: () => [...saved.keys()],
        tickingAreaManager: {
            async createTickingArea(id) { assert.ok(!areas.has(id)); areas.add(id); },
            hasTickingArea: id => areas.has(id),
            removeTickingArea: id => areas.delete(id)
        }
    };
    const load = () => runInNewContext(source("volcano").replace(/^import .*$/gm,"")
        .replaceAll("export ", "") + "\n({awaken,restoreVolcanoes})", {
        world, channels:[[[[4,41,39]]]],
        system:{ async waitTicks(t) { waits.push(t); } }
    });
    const {awaken} = load();
    await Promise.all([awaken(a.block), awaken(a.block), awaken(b.block)]);
    assert.equal(waits.filter(t => t===6).length,20);
    for (const site of [a,b]) {
        assert.deepEqual(site.core.history,[light,dark]);
        assert.deepEqual(site.floor.history,[light,dark]);
        assert.deepEqual(site.flow[0].history,[lava,air]);
        assert.equal(site.replaced.typeId,"minecraft:diamond_block");
    }
    assert.ok(a.block.dimension.peak>52);
    assert.ok(b.block.dimension.peak>45);
    assert.ok(waits.filter(t => t===4).length*4 >= 2*800);
    await awaken(a.block);
    assert.deepEqual(a.flow[0].history,[lava,air,lava,air]);
    assert.deepEqual(b.flow[0].history,[lava,air]);
    a.put(1,36,-4,air);
    await awaken(a.block);
    assert.equal(a.flow[0].history.length,4);
    saved.set("sq:eruption_overworld_0_0_0",JSON.stringify({id:"overworld",x:0,y:0,z:0,dx:1,dz:0}));
    a.flow[0].setType(lava);
    a.core.setType(light);
    a.flow[1].setType("minecraft:stone");
    await load().restoreVolcanoes();
    assert.equal(a.core.typeId,dark);
    assert.equal(a.flow[0].typeId,air);
    assert.equal(a.flow[1].typeId,"minecraft:stone");
    assert.equal(areas.size+saved.size,0);
});

test("Serpent stations isolate dispatch, departure cleanup and stale carts on reload", async () => {
    const areas = new Set(), ticks = [], carts = [];
    const manager = {
        createTickingArea(id) { areas.add(id); },
        hasTickingArea(id) { return areas.has(id); },
        removeTickingArea(id) { areas.delete(id); }
    };
    const dim = {
        id:"minecraft:overworld",
        getBlock({x,z}) {
            if (z===24) return {typeId:x%200===0 ? "minecraft:golden_rail" : "minecraft:dark_prismarine"};
        },
        getEntities:() => [],
        spawnEntity(typeId,location) {
            const cart = {
                id:String(carts.length), typeId, location, isValid:true,
                addTag(tag) { this.tag = tag; },
                hasTag(tag) { return this.tag===tag; },
                getComponent() { return {addRider:() => true}; },
                applyImpulse() {},
                remove() { this.isValid = false; }
            };
            carts.push(cart);
            return cart;
        }
    };
    const load = () => runInNewContext(["volcano","rollercoaster"].map(name =>
        source(name).replace(/^import .*$/gm,"").replaceAll("export ","")).join("\n") +
        "\n({rideSerpent,retireSerpent})", {
        world:{tickingAreaManager:manager},
        system:{waitTicks:() => new Promise(resolve => ticks.push(resolve))}
    });
    const ride = load();
    const station = x => ({location:{x,y:2,z:22},dimension:dim,below:() => ({typeId:"minecraft:lodestone"})});
    const first = {isValid:true}, second = {isValid:true};
    const a = ride.rideSerpent(station(0),first);
    await ride.rideSerpent(station(0),second);
    const b = ride.rideSerpent(station(200),second);
    await setImmediate();
    assert.equal(carts.length,2);
    assert.equal(areas.size,2);
    first.isValid = false;
    ticks.shift()();
    await a;
    assert.equal(areas.size,1);
    assert.equal(carts[0].isValid,false);
    ride.retireSerpent({entity:carts[1]});
    assert.equal(carts[1].isValid,true);
    const reload = load();
    reload.retireSerpent({entity:carts[1]});
    assert.equal(carts[1].isValid,false);
    const ordinary = dim.spawnEntity("minecraft:minecart",{});
    reload.retireSerpent({entity:ordinary});
    assert.equal(ordinary.isValid,true);
    ticks.shift()();
    await b;
    assert.equal(areas.size,0);
});

test("Serpent bursts follow the passenger's gaze and stay in front of nearby walls", async () => {
    const sparks = [];
    const bloom = runInNewContext(source("rollercoaster").replace(/^import .*$/gm,"")
        .replaceAll("export ","")+"\nbloom", {
        MolangVariableMap:class { setColorRGB() {} },
        system:{waitTicks:async () => {}}
    });
    const dimension = {spawnParticle(type,p) { sparks.push(p); }};
    const eye = {x:-8,y:25,z:14};
    for (const [x,y,z] of [[1,0,0],[0,0,1],[-1,0,0],[0,0,-1],[0,.6,.8]]) {
        const player = {
            dimension, isValid:true, playSound() {},
            getViewDirection:() => ({x,y,z}), getHeadLocation:() => eye,
            getBlockFromViewDirection:() => ({
                block:{location:{x:eye.x+5*x,y:eye.y+5*y,z:eye.z+5*z}},
                faceLocation:{x:0,y:0,z:0}
            })
        };
        sparks.length = 0;
        await bloom(player,player,1);
        assert.ok(sparks.length>30);
        for (const p of sparks) {
            const dx=p.x-eye.x, dy=p.y-eye.y, dz=p.z-eye.z;
            const depth = dx*x+dy*y+dz*z;
            assert.ok(depth>1 && depth<5);
            assert.ok(depth/Math.hypot(dx,dy,dz)>Math.cos(Math.PI/6));
        }
    }
});

test("castle frames the original heading only while the builder stays at the approach", async () => {
    for (const [yaw, heading, moved] of [[0,"south",false],[90,"west",false],[180,"north",false],[-90,"east",false],[0,"south",true]]) {
        const { player, requests, start, clean } = fixture();
        player.yaw = yaw;
        const rotations = [];
        player.setRotation = ({x,y}) => rotations.push([x,y%360]);
        start(player,"squiggle:castle");
        const { bounds:{from,to}, ready } = requests.pop();
        assert.deepEqual([to.x-from.x,to.z-from.z].sort(), [60,86]);
        assert.deepEqual([from.y,to.y],[61,109]);
        if (moved) player.location.x += 2;
        ready();
        await setImmediate();
        assert.equal(player.armedTag,"sq_castle_raise_"+heading);
        assert.deepEqual(rotations,moved ? [] : [[-21,(yaw+360)%360]]);
        assert.equal(player.messages.length,1);
        clean();
    }
});

test("Sky Trials summit identifies the local plinth and celebrates only the lever user", () => {
    for (const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]) {
        const {player,Player,events,dimension,tick,clean} = fixture();
        const guest = new Player();
        let titles = 0, bursts = 0, marker = false;
        player.onScreenDisplay = {setTitle(name) { assert.equal(name,"Sky Trials"); titles++; }};
        guest.onScreenDisplay = {setTitle() { assert.fail("spectator title"); }};
        const block = {dimension,location:{x:10,y:120,z:30},
            below: (d=1) => ({typeId:"minecraft:"+["","lapis_block","diamond_block","gold_block"][d]})};
        dimension.getBlock = ({x,y,z}) => marker && x===10+dx && z===30+dz && y===118
            ? {typeId:"minecraft:chiseled_stone_bricks"} : undefined;
        dimension.playSound = () => {};
        dimension.spawnParticle = (id,pos) => {
            assert.equal((pos.x-10.5)*dx+(pos.z-30.5)*dz,17);
            if (id==="minecraft:totem_particle") bursts++;
        };
        events.leverAction({block,player});
        assert.equal(titles,0);
        marker = true;
        for (let i=1;i<=2;i++) {
            events.leverAction({block,player});
            for (let pass=0;pass<2;pass++)
                for (let t=0;t<150;t++) tick(t);
            assert.equal(titles,i);
            assert.equal(bursts,21*i);
            clean();
        }
    }
});

test("trial saves are personal, rotated, course-local and safe after a delayed load", async () => {
    for (const [dx,dz] of [[0,1],[1,0],[0,-1],[-1,0]]) {
        const {player,Player,events,dimension,requests,clean,logs,tick} = fixture();
        player.id = "runner";
        const other = new Player();
        other.id = "guest";
        const point = (x,y,z) => ({x:dz*x+dx*z,y:70+y,z:dz*z-dx*x});
        const destinations = [];
        player.tryTeleport = p => { destinations.push(p); return true; };
        other.tryTeleport = () => assert.fail("shared save");
        let landing,marker;
        dimension.getBlock = p => {
            if (p.y===marker.y && p.x===marker.x && p.z===marker.z)
                return {typeId:"minecraft:chiseled_stone_bricks"};
            if (p.y===landing.y && p.x===landing.x && p.z===landing.z)
                return {below:()=>({typeId:"minecraft:emerald_block"}),isAir:true,
                        above:()=>({isAir:true}),bottomCenter:()=>p};
        };
        function flip(who,x,y,z,id) {
            marker = point(x,y-1,z+1);
            who.location = point(x,y,z);
            events.leverAction({player:who,block:{dimension,location:who.location,
                below:(d=1)=>({typeId:"minecraft:"+["","lapis_block",id,"sea_lantern"][d]})}});
        }
        const recall = who => flip(who,-24,1,32,"obsidian");
        for (const [x,y,z,id] of [[24,10,32,"iron_block"],[24,19,80,"diamond_ore"],[-24,28,80,"coal_block"]]) {
            landing = point(Math.sign(x)*22,y-1,z===32?34:78);
            flip(player,x,y,z,id);
            recall(other);
            flip(player,76,1,32,"obsidian");
            assert.equal(destinations.length,0);
            recall(player);
            assert.deepEqual({...destinations.pop()},landing);
        }
        dimension.isChunkLoaded = () => false;
        recall(player);
        player.location.x+=20;
        requests.pop().ready();
        await setImmediate();
        assert.equal(destinations.length,0);
        recall(player);
        dimension.isChunkLoaded = () => true;
        requests.pop().ready();
        await setImmediate();
        assert.deepEqual({...destinations.pop()},landing);
        landing = point(-22,0,34);
        flip(player,7,37,51,"redstone_block");
        assert.deepEqual({...destinations.pop()},landing);
        recall(player);
        assert.equal(destinations.length,0);
        assert.deepEqual(logs,[]);
        player.isValid = other.isValid = false;
        tick(2);
        clean();
    }
});

test("lake returns require entry, respect personal saves and face the next jump", async () => {
    for (const [dx,dz] of [[0,1],[1,0],[0,-1],[-1,0]]) {
        const {player,Player,events,dimension,tick,clean,logs} = fixture();
        const point = (x,y,z) => ({x:dz*x+dx*z,y:70+y,z:dz*z-dx*x});
        const spectator = new Player();
        spectator.id = "watching";
        spectator.isInWater = true;
        spectator.location = point(0,-1,30);
        spectator.tryTeleport = () => assert.fail("spectator moved");
        player.id = "runner";
        const moves = [];
        let sounds = 0, sparks = 0, marker;
        player.tryTeleport = (pos,opts) => {
            moves.push([{...pos},opts.rotation.y]);
            return true;
        };
        player.playSound = () => sounds++;
        dimension.spawnParticle = () => sparks++;
        const same = (a,b) => a.x===b.x && a.y===b.y && a.z===b.z;
        dimension.getBlock = p => {
            if (same(p,point(-22,-2,30))) return {typeId:"minecraft:sea_lantern"};
            if (marker && same(p,marker)) return {typeId:"minecraft:chiseled_stone_bricks"};
            return {below:()=>({typeId:"minecraft:emerald_block"}),isAir:true,
                    above:()=>({isAir:true}),bottomCenter:()=>p};
        };
        function join() {
            player.location = point(-22,0,29);
            events.pressurePlatePush({source:player,block:{
                typeId:"minecraft:spruce_pressure_plate",location:player.location,dimension,
                below:(d=1)=>({typeId:d===1?"minecraft:emerald_block":"minecraft:lapis_block"})
            }});
        }
        join();
        function swim() {
            player.location = point(-22,0,34);
            player.isInWater = false;
            tick(2);
            player.location = point(0,-1,30);
            player.isInWater = true;
            tick(2);
            assert.equal(moves.length,0);
        }
        async function fall(x,y,z,fx,fz) {
            player.location = point(0,5,30);
            player.isInWater = false;
            tick(2);
            assert.equal(moves.length,0);
            player.location = point(0,-1,30);
            player.isInWater = true;
            tick(2);
            await setImmediate();
            tick(2); // No repeat while the water flag lingers.
            assert.equal(moves.length,1);
            const [dest,yaw] = moves.pop();
            assert.deepEqual(dest,point(x,y,z));
            assert.ok(Math.abs(-Math.sin(yaw*Math.PI/180)-fx)<1e-6);
            assert.ok(Math.abs(Math.cos(yaw*Math.PI/180)-fz)<1e-6);
        }
        await fall(-22,0,34,dz,-dx);
        for (const [x,y,z,id,fx,fz] of [[24,10,32,"iron_block",dx,dz],
            [24,19,80,"diamond_ore",-dz,dx],[-24,28,80,"coal_block",-dx,-dz]]) {
            marker = point(x,y-1,z+1);
            events.leverAction({player,block:{dimension,location:point(x,y,z),
                below:(d=1)=>({typeId:"minecraft:"+["","lapis_block",id,"sea_lantern"][d]})}});
            await fall(Math.sign(x)*22,y-1,z===32?34:78,fx,fz);
        }
        events.entityDie({deadEntity:player});
        swim();
        join();
        await fall(-22,27,78,-dx,-dz);
        marker = point(0,36,56);
        player.onScreenDisplay = {setTitle() {}};
        dimension.playSound = () => {};
        events.leverAction({player,block:{dimension,location:point(0,38,55),
            below:(d=1)=>({typeId:"minecraft:"+["","lapis_block","diamond_block","gold_block"][d]})}});
        await fall(-22,0,34,dz,-dx);
        swim();
        join();
        await fall(-22,0,34,dz,-dx);
        assert.equal(sounds,7);
        assert.equal(sparks,7);
        for (let pass=0;pass<2;pass++)
            for (let t=0;t<150;t++) tick(t);
        player.location = point(-32,0,40);
        tick(2);
        assert.deepEqual(logs,[]);
        clean();
    }
});
