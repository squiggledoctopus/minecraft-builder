// Separate test pack. Run the shipped function as a south-facing player.
import { GameMode, system, world } from "@minecraft/server";
import { spawnSimulatedPlayer } from "@minecraft/server-gametest";

console.warn("SQ_BDS_PLAYER_MODULE");
world.afterEvents.worldLoad.subscribe(() => {
    system.run(async () => {
        const dimension = world.getDimension("overworld");
        const manager = world.tickingAreaManager;
        const id = "sq_bds_player";
        let player;
        try {
            await manager.createTickingArea(id, {
                dimension, from: { x: -7, y: 199, z: 0 }, to: { x: 7, y: 215, z: 19 }
            });
            dimension.getBlock({ x: 0, y: 199, z: 0 }).setType("minecraft:stone");
            const read = () => [[-6,200,8], [0,199,12], [-3,204,9]].map(
                ([x,y,z]) => dimension.getBlock({ x,y,z }).typeId).join(",");
            if (world.getAllPlayers().length || read() !== "minecraft:air,minecraft:air,minecraft:air") {
                throw Error("Expected empty site and no players");
            }
            const origin = { dimension, x: 0.5, y: 200, z: 0.5 };
            player = spawnSimulatedPlayer(origin, "Builder", GameMode.Creative);
            await system.waitTicks(4);
            player.teleport(origin, { rotation: { x: 0, y: 0 } });
            console.warn("SQ_BDS_PLAYER", player.typeId, String(player.getRotation().y));
            player.runCommand("function house");
            await system.waitTicks(20);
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
