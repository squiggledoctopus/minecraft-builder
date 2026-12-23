import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import { setImmediate } from "node:timers/promises";

let receive, load, active, bounds, loaded = true;
const system = {
    currentTick: 0,
    waitTicks: setImmediate,
    afterEvents: { scriptEventReceive: { subscribe(fn) { receive = fn; } } }
};
const world = { tickingAreaManager: {
    createTickingArea(id, box) {
        assert.equal(active, undefined);
        active = id;
        bounds = box;
        return new Promise(resolve => { load = resolve; });
    },
    hasTickingArea(id) { return active === id; },
    removeTickingArea(id) { assert.equal(active, id); active = undefined; }
}};
class Player {
    isValid = true;
    location = { x: -0.5, y: 64, z: 0.1 };
    dimension = { id: "minecraft:overworld", isChunkLoaded: () => loaded };
    getRotation() { return { y: this.yaw }; }
    sendMessage(message) { this.message = message; }
    addTag(tag) { this.tag = tag; }
    hasTag(tag) { return this.tag === tag; }
    removeTag() { this.tag = undefined; }
    runCommand(command) {
        assert.ok(active);
        this.command = command;
        if (this.fail) throw Error("command failed");
        this.removeTag();
    }
}
const code = readFileSync(new URL("main.js", import.meta.url), "utf8");
runInNewContext(code.replace(/^import .*?;/, ""), { system, world, Player });
for (const [heading, yaw] of [0, 90, 180, -90].entries()) {
    for (const mode of ["success", "failed", "unloaded", "disconnect", "walk"]) {
        const player = new Player();
        player.yaw = yaw;
        player.fail = mode === "failed";
        loaded = mode !== "unloaded";
        const event = { id: "squiggle:pyramid", sourceEntity: player };
        receive(event);
        receive(event);
        assert.match(player.message, /already loading/);
        assert.equal(player.command, undefined);
        assert.equal(bounds.to.x - bounds.from.x, 60);
        assert.equal(bounds.to.z - bounds.from.z, 60);
        player.yaw += 90;
        if (mode === "disconnect") player.isValid = false;
        if (mode === "walk") player.location = bounds.to.x < -1 || bounds.to.z < 0 ? bounds.from : bounds.to;
        load();
        await setImmediate();
        await setImmediate();
        assert.equal(active, undefined);
        assert.equal(player.tag, undefined);
        if (mode === "success") {
            assert.equal(player.command, "execute positioned -1 64 0 run function sq_beta/site" + heading);
            assert.match(player.message, /released/);
        } else if (mode === "failed") assert.match(player.message, /command failed/);
        else assert.equal(player.command, undefined);
    }
}
