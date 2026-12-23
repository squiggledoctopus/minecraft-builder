import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { setImmediate } from "node:timers/promises";
import { runInNewContext } from "node:vm";

// Load the actual entry point against a small Bedrock test double.
const scripts = new URL("../squiggle-builds/scripts/", import.meta.url);
const source = name => readFileSync(new URL(name + ".js", scripts), "utf8");
const code = source("construction").replace("export function", "function") +
    source("main").replace(/^import .*$/gm, "");

const completion = "Squiggle Builds: pyramid complete! Walk between the guardians to enter the Lost Pyramid.";

function fixture() {
    const areas = new Set(), requests = [], logs = [], probes = [], timers = new Map();
    const dimension = {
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
    runInNewContext(code, { Player, system, world: { tickingAreaManager: manager },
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
    return { system, player, Player, requests, manager, dimension, logs, probes, start, clean, tick };
}

test("all starting chunk offsets, headings and yaw ties use the original site and send one message", async () => {
    const { player, requests, start, probes, logs, clean } = fixture();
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
