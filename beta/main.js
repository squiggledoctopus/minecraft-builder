import { system, world, Player } from "@minecraft/server";

const area = "sq_pyramid_beta";
let busy = false;

async function build(player) {
    const manager = world.tickingAreaManager;
    const dimension = player.dimension;
    const { x, y, z } = player.location;
    const origin = [x, y, z].map(Math.floor);
    const yaw = player.getRotation().y;
    const heading = Math.abs(yaw) <= 45 ? 0 : Math.abs(yaw) > 135 ? 2 : yaw > 0 ? 1 : 3;
    const [dx, dz] = [[0, 1], [-1, 0], [0, -1], [1, 0]][heading];
    const tag = "sq_beta_build_" + heading;
    function point(side, forward) {
        return { x: origin[0] + dx*forward + dz*side, y: origin[1],
                 z: origin[2] + dz*forward - dx*side };
    }
    const a = point(-30, 3), b = point(30, 63);
    const from = { x: Math.min(a.x,b.x), y: a.y-1, z: Math.min(a.z,b.z) };
    const to = { x: Math.max(a.x,b.x), y: a.y+37, z: Math.max(a.z,b.z) };
    if (dimension.id !== "minecraft:overworld" || from.y < -64 || to.y > 319) {
        return player.sendMessage("Choose a flat Overworld site with 38 blocks of headroom.");
    }

    const start = system.currentTick;
    player.sendMessage("Loading the Lost Pyramid…");
    try {
        await manager.createTickingArea(area, { dimension, from, to });
        if (!player.isValid || player.dimension.id !== dimension.id) return;
        // Keep the original site even if the player turns while waiting.
        const now = player.location;
        if ((now.x-origin[0])*dx + (now.z-origin[2])*dz >= 2) {
            return player.sendMessage("Stopped because you walked into the build site.");
        }
        for (let side = -30; side <= 30; side += 15) {
            for (let forward = 3; forward <= 63; forward += 15) {
                if (!dimension.isChunkLoaded(point(side, forward))) throw Error("Chunk unavailable");
            }
        }
        player.addTag(tag);
        player.runCommand("execute positioned " + origin.join(" ") + " run function sq_beta/site" + heading);
        // Keep the area alive through function execution and initial block updates.
        await system.waitTicks(4);
        if (player.isValid && player.hasTag(tag)) throw Error("Function did not finish");
    } finally {
        if (manager.hasTickingArea(area)) manager.removeTickingArea(area);
        if (player.isValid) player.removeTag(tag);
    }
    if (player.isValid) player.sendMessage("Pyramid function finished in " +
        (system.currentTick-start) + " ticks. Temporary area released.");
}

system.afterEvents.scriptEventReceive.subscribe(event => {
    const player = event.sourceEntity;
    if (event.id !== "squiggle:pyramid" || !(player instanceof Player)) return;
    if (busy) return player.sendMessage("A pyramid is already loading.");
    busy = true;
    build(player).catch(error => {
        if (player.isValid) player.sendMessage("Pyramid beta error: " + error);
    }).finally(() => { busy = false; });
});
