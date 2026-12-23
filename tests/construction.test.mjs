import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { setImmediate } from "node:timers/promises";
import { runInNewContext } from "node:vm";

// Load the actual entry point against a small Bedrock test double.
const scripts = new URL("../squiggle-builds/scripts/", import.meta.url);
const source = name => readFileSync(new URL(name + ".js", scripts), "utf8");
const code = source("construction").replaceAll("export function", "function") +
    source("bunker").replace(/^import .*$/gm, "").replace("export const", "const") +
    source("main").replace(/^import .*$/gm, "");

const completion = "Squiggle Builds: pyramid complete! Walk between the guardians to enter the Lost Pyramid.";

function fixture() {
    const areas = new Set(), requests = [], logs = [], probes = [], timers = new Map();
    class ItemStack {
        constructor(typeId, amount = 1) { Object.assign(this, { typeId, amount }); }
    }
    const items = new Map(), chests = [];
    const inventory = { size: 27, emptySlotsCount: 27, setItem: (i, item) => items.set(i, item) };
    const events = {};
    const afterEvents = Object.fromEntries(["leverAction", "pressurePlatePush"].map(key =>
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
    runInNewContext(code, { BlockVolume, Player, ItemStack, system, world: { afterEvents, tickingAreaManager: manager },
        console: { log, warn: log, error: log } });
    const player = new Player();
    const start = (sourceEntity = player, id = "squiggle:pyramid") => receive({ sourceEntity, id });
    function tick(ticks) {
        for (const [fn, delay] of timers) {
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

// Simulate the native volume filter against terrain cells in world coordinates.
function terrain(y, depth, overrides = new Map()) {
    const f = fixture();
    f.player.location = { x: 0, y, z: 0 };
    const seen = new Set();
    f.dimension.containsBlock = ({ a, b }, { includeTypes }) => {
        assert.equal(f.requests.length, 1);
        assert.ok(f.probes.length, "terrain read before loaded chunks verified");
        const matching = new Set(includeTypes);
        for (let x = Math.min(a.x,b.x); x <= Math.max(a.x,b.x); x++)
            for (let z = Math.min(a.z,b.z); z <= Math.max(a.z,b.z); z++)
                for (let h = a.y; h <= b.y; h++) {
                    const { min, max } = f.dimension.heightRange;
                    assert.ok(h >= min && h < max);
                    const key = [x, h-y, z].join();
                    seen.add(key);
                    const type = overrides.get(key) ??
                        (h >= y ? "air" : h < y-depth ? "bedrock" : "dirt");
                    if (matching.has("minecraft:" + type)) return true;
                }
        return false;
    };
    return { ...f, seen, bunker: () => f.start(f.player, "squiggle:bunker") };
}

test("bunker inspects loaded terrain and preserves both layouts in all headings", async () => {
    for (const [heading, yaw, dx, dz] of [
        ["south", 45, 0, 1], ["west", 90, -1, 0], ["north", 180, 0, -1], ["east", -90, 1, 0]
    ]) {
        for (const [y, depth, layout] of [[70, 30, "deep"], [-60, 3, "hill"], [80, 5, "hill"], [-45, 9, "deep"]]) {
            const f = terrain(y, depth);
            f.player.yaw = yaw;
            f.bunker();
            assert.equal(f.seen.size, 0);
            assert.deepEqual(f.player.commands, []);
            f.player.yaw += 90;
            f.player.location.x = -0.5;
            const { from, to } = f.requests[0].bounds;
            assert.deepEqual([from.x, from.z, to.x, to.z],
                [22*dx-(dx ? 20 : 19), 22*dz-(dz ? 20 : 19),
                 22*dx+(dx ? 20 : 19), 22*dz+(dz ? 20 : 19)]);
            f.requests[0].ready();
            await setImmediate();
            assert.equal(f.player.armedTag, 'sq_bunker_' + layout + '_' + heading);
            assert.deepEqual(f.player.commands, [
                'execute positioned 0 ' + (y-(layout === "deep" ? 8 : 1)) + ' 0 run function bunker'
            ]);
            for (const [side, forward] of [[0,3],[8,41],[12,33],[-12,11]]) {
                assert.ok(f.seen.has([dx*forward+dz*side, layout === "deep" ? -2 : -1, dz*forward-dx*side].join()));
            }
            assert.equal(f.player.messages.length, 1);
            assert.match(f.player.messages[0], /bunker complete!/);
            assert.deepEqual(f.logs, []);
            f.clean();
        }
    }
});

test("caves, gravel, plants and slopes can be excavated, including at the stairs", async () => {
    for (const [depth, layout] of [[20, "deep"], [3, "hill"]]) {
        const site = new Map([["-2,-7,4","air"], ["9,-1,41","air"], ["0,1,4","stone"],
            ["0,0,3","tall_grass"], ["8,2,39","dirt"], ["-18,-2,3","air"], ["0,-1,15","air"]]);
        for (let x = -10; x <= 10; x++)
            for (let z = 12; z <= 28; z++)
                for (let h = -9; h <= -3; h++)
                    site.set([x,h,z].join(), h === -3 ? "gravel" : "air");
        const f = terrain(70, depth, site);
        f.bunker();
        f.requests[0].ready();
        await setImmediate();
        assert.equal(f.player.armedTag, "sq_bunker_" + layout + "_south");
        f.clean();
    }
});

test("a completely unsupported site cannot float above the void", async () => {
    const f = terrain(70, 20);
    f.dimension.containsBlock = () => false; // every queried cell is air
    f.bunker();
    f.requests[0].ready();
    await setImmediate();
    assert.deepEqual(f.player.commands, []);
    assert.match(f.player.messages[0], /dry land/);
    f.clean();
});

test("obstructions under either exit or the main room select a hill without digging", async () => {
    for (const [key, type] of [["9,-6,41","bedrock"],["12,-8,33","water"],
        ["0,-4,20","lava"],["-7,-3,14","chest"]]) {
        const f = terrain(64, 20, new Map([[key,type]]));
        f.bunker();
        f.requests[0].ready();
        await setImmediate();
        assert.equal(f.player.armedTag, "sq_bunker_hill_south");
        f.clean();
    }
});

test("unsafe bunker sites stop before writes, including custom height limits and occupied sites", async () => {
    for (const [key, type] of [["0,-1,3","bedrock"], ["18,7,41","bedrock"], ["8,0,41","water"],
        ["8,1,42","water"], ["0,1,2","flowing_lava"], ["0,1,16","chest"], ["limits"], ["player"]]) {
        const f = terrain(10, 3, new Map([[key,type]]));
        if (key === "limits") f.dimension.heightRange = { min: 7, max: 17 };
        if (key === "player") f.dimension.getPlayers = () => [{ location: { x: 1, z: 35 } }];
        f.bunker();
        f.requests[0].ready();
        await setImmediate();
        assert.deepEqual(f.player.commands, []);
        assert.equal(f.player.messages.length, 1);
        assert.match(f.player.messages[0], /dry land|step clear/);
        assert.deepEqual(f.logs, []);
        f.clean();
    }
});

test("pyramid and bunker share the lock and isolate late loads", async () => {
    const f = terrain(70, 12);
    f.bunker();
    f.start();
    assert.equal(f.requests.length, 1);
    f.tick(200);
    await setImmediate();
    f.requests[0].ready();
    await setImmediate();
    assert.equal(f.seen.size, 0);
    assert.deepEqual(f.player.commands, []);
    f.clean();
});

test("bunker fails closed on missing chunks or failed terrain queries", async () => {
    for (const missing of [true, false]) {
        const f = terrain(70, 12);
        f.dimension.isChunkLoaded = () => !missing;
        f.dimension.containsBlock = () => { throw new Error("private terrain details"); };
        f.bunker();
        f.requests[0].ready();
        await setImmediate();
        assert.deepEqual(f.player.commands, []);
        assert.equal(f.player.messages.length, 1);
        assert.match(f.player.messages[0], /stopped/);
        assert.equal(f.logs.length, 1);
        assert.match(f.logs[0], missing ? /Missing chunk/ : /checking terrain/);
        assert.doesNotMatch(f.logs[0], /private terrain details/);
        f.clean();
    }
});
