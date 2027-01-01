// Only build-time opt-in. Never log players, coordinates or event payloads.
const DEBUG = false;
const LOAD_TICKS = 200;
const prefix = "[Squiggle Builds]";

function debug(message) {
    if (DEBUG) console.log(prefix, message);
}

class ConstructionError extends Error {}

export function report(stage, error) {
    // Native exception text can include world or entity details. Keep only
    // the exception type, API reason and our own source locations.
    const frames = String(error?.stack ?? "").match(/(?:main|construction|dungeon|bunker|maze|volcano|labyrinth)\.js:\d+(?::\d+)?/g);
    const detail = error instanceof ConstructionError ? error.message : error?.reason;
    console.error(prefix, stage, error?.name ?? "Error", detail ?? "", frames?.join(", ") ?? "");
}

function siteFor(player, spec) {
    const { x, y, z } = player.location;
    const origin = [x, y, z].map(Math.floor);
    const yaw = player.getRotation().y;
    const turn = Math.abs(yaw) <= 45 ? 0 : Math.abs(yaw) > 135 ? 2 : yaw > 0 ? 1 : 3;
    const heading = ["south", "west", "north", "east"][turn];
    const [dx, dz] = [[0, 1], [-1, 0], [0, -1], [1, 0]][turn];
    const xs = spec.side.map((s, i) => origin[0] + dx*spec.forward[i] + dz*s);
    const zs = spec.side.map((s, i) => origin[2] + dz*spec.forward[i] - dx*s);
    const from = { x: Math.min(...xs), y: origin[1]+spec.height[0], z: Math.min(...zs) };
    const to = { x: Math.max(...xs), y: origin[1]+spec.height[1], z: Math.max(...zs) };
    const position = (side, up, ahead) => ({
        x: origin[0]+dx*ahead+dz*side, y: origin[1]+up, z: origin[2]+dz*ahead-dx*side
    });
    const dimension = player.dimension;
    const at = (...args) => dimension.getBlock(position(...args));
    return { origin, heading, at, position, bounds: { dimension, from, to } };
}

function checkChunks({ dimension, from, to }) {
    // Visit each intersected chunk exactly once, including at negative coordinates.
    for (let x = Math.floor(from.x/16); x <= Math.floor(to.x/16); x++) {
        for (let z = Math.floor(from.z/16); z <= Math.floor(to.z/16); z++) {
            if (!dimension.isChunkLoaded({ x: x*16, y: from.y, z: z*16 })) {
                throw new ConstructionError("Missing chunk after ticking area creation");
            }
        }
    }
}

async function place(system, player, name, { origin, heading }, floor, phase) {
    const suffix = phase ? phase + "_" + heading : heading;
    const tag = "sq_" + name + "_" + suffix;
    const anchor = [...origin];
    anchor[1] += floor;
    try {
        if (!player.addTag(tag)) throw new ConstructionError("Could not arm placement");
        const result = player.runCommand(
            "execute positioned " + anchor.join(" ") + " run function " + name
        );
        if (!result.successCount) throw new ConstructionError("Function dispatch failed");
        // Only the final block checks can acknowledge placement by removing the tag.
        await system.waitTicks(4);
        if (player.isValid && player.hasTag(tag)) throw new ConstructionError("Placement was not confirmed");
    } finally {
        if (player.isValid) player.removeTag(tag);
    }
}

export function construction(system, world) {
    let busy = false;
    let sequence = 0;

    return async function build(player, spec) {
        if (busy) return player.sendMessage("Another build is loading. Try again shortly.");
        busy = true;
        const id = "sq_build_" + (++sequence);
        let stage = "checking site";
        let manager;

        function release(retry = true) {
            try {
                if (manager.hasTickingArea(id)) manager.removeTickingArea(id);
            } catch (error) {
                report("releasing area", error);
                if (retry) system.runTimeout(() => release(false), 1);
            }
        }

        try {
            const site = siteFor(player, spec);
            const { dimension, from, to } = site.bounds;
            const { min, max } = dimension.heightRange;
            const plan = spec.plan?.(site) ?? { floor: 0, phases: [null] };
            if (plan.seed !== undefined) debug("Maze seed " + plan.seed);
            from.y += plan.floor;
            to.y += plan.floor;
            if (from.y < min || to.y >= max || from.y > to.y) {
                return player.sendMessage("This build needs more vertical space. Try a different height.");
            }
            manager = world.tickingAreaManager;
            if (!manager.hasCapacity(site.bounds)) {
                return player.sendMessage("No loading capacity available. Try again shortly.");
            }

            stage = "loading chunks";
            const start = system.currentTick;
            debug("Loading " + spec.name + " " + site.heading);
            const pending = manager.createTickingArea(id, site.bounds);
            let timer;
            try {
                const timeout = new Promise(resolve => {
                    timer = system.runTimeout(() => resolve(false), LOAD_TICKS);
                });
                if (!await Promise.race([pending.then(() => true), timeout])) {
                    // Bedrock cannot cancel creation. Never resume construction on late
                    // completion, and never touch a subsequent request's area.
                    pending.then(() => release(), error => {
                        report("late load failure", error);
                        release();
                    });
                    console.warn(prefix, "Chunk loading timed out");
                    if (player.isValid) player.sendMessage("Loading timed out. Try again.");
                    return;
                }
            } finally {
                system.clearRun(timer);
            }

            if (!player.isValid) return;
            if (player.dimension.id !== dimension.id) {
                return player.sendMessage("Build cancelled because you changed dimensions. Try again.");
            }
            // The bunker path starts in the next block. Allow standing on
            // the edge of the original block while the path is placed.
            const inside = ({ x, z }) => spec.plan
                ? x >= from.x && x < to.x+1 && z >= from.z && z < to.z+1
                : x >= from.x-0.3 && x <= to.x+1.3 && z >= from.z-0.3 && z <= to.z+1.3;
            if (inside(player.location)) {
                return player.sendMessage("You entered the build site. Step outside and try again.");
            }
            checkChunks(site.bounds);
            debug("Chunks ready after " + (system.currentTick-start) + " ticks");
            if (spec.plan && dimension.getPlayers().some(other => inside(other.location))) {
                return player.sendMessage("Ask everyone to step clear of the build site and retry.");
            }
            stage = "checking foundation";
            const conflict = spec.checkGround?.(site);
            if (conflict) return player.sendMessage(conflict);
            const active = () => player.isValid && player.dimension.id === dimension.id;
            stage = "running function";
            for (const phase of plan.phases) {
                if (!active()) return;
                if (typeof phase === "function") await phase(site, system, active);
                else await place(system, player, spec.name, site, plan.floor + (plan.phaseOffsets?.[phase] ?? 0), phase);
            }
            if (!player.isValid || player.dimension.id !== dimension.id) return;
            if (spec.verify) {
                stage = "checking finished build";
                spec.verify(site.at, plan);
            }
            if (spec.furnish) {
                stage = "furnishing";
                spec.furnish(site.at, plan);
            }
            if (spec.arrivalPitch !== undefined && Math.floor(player.location.x) === site.origin[0] &&
                Math.floor(player.location.z) === site.origin[2]) {
                const yaw = ["south","west","north","east"].indexOf(site.heading)*90;
                player.setRotation({x:spec.arrivalPitch,y:yaw});
            }
            player.sendMessage("Squiggle Builds: " + spec.name + " complete! " + spec.hint);
            debug("Function returned after " + (system.currentTick-start) + " ticks");
        } catch (error) {
            report(stage, error);
            if (player.isValid) player.sendMessage("Build stopped. Check the site before retrying.");
        } finally {
            busy = false;
            if (manager) release();
        }
    };
}
