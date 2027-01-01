// Disposable entry point. Static imports evaluate before the first marker.
import "./main.js";
import { system, world } from "@minecraft/server";

console.warn("SQ_BDS_MODULE_LOADED");

world.afterEvents.worldLoad.subscribe(() => {
    system.run(async () => {
        const dimension = world.getDimension("overworld");
        const manager = world.tickingAreaManager;
        const id = "sq_bds_probe";
        try {
            await manager.createTickingArea(id, {
                dimension, from: { x: -16, y: 197, z: 0 }, to: { x: 16, y: 222, z: 36 }
            });
            const samples = [
                [{ x: -6, y: 206, z: 16 }, "minecraft:spruce_log"],
                [{ x: 0, y: 199, z: 25 }, "minecraft:oak_planks"],
                [{ x: -3, y: 206, z: 22 }, "minecraft:bed"]
            ];
            const read = () => samples.map(([pos]) => dimension.getBlock(pos).typeId);
            const before = read();
            if (world.getAllPlayers().length || before.some(b => b !== "minecraft:air")) {
                throw Error("Expected an empty site and no players");
            }
            for (const name of ["house", "sq_bds_house"]) {
                try {
                    const result = dimension.runCommand("execute positioned 0 200 0 run function " + name);
                    console.warn("SQ_BDS_DISPATCH", name, String(result.successCount));
                } catch (error) {
                    if (name !== "house") throw error;
                    console.warn("SQ_BDS_PUBLIC_ERROR", String(error));
                }
                await system.waitTicks(4);
                const blocks = read();
                console.warn("SQ_BDS_SAMPLES", name, blocks.join(","));
                if (blocks.every((block, i) => block === samples[i][1])) {
                    console.warn("SQ_BDS_PLACED", name);
                    return;
                }
                if (blocks.some((block, i) => block !== before[i])) throw Error("Partial placement");
            }
            throw Error("No placement detected");
        } catch (error) {
            console.error("SQ_BDS_FAILED", String(error), error.stack);
        } finally {
            if (manager?.hasTickingArea(id)) manager.removeTickingArea(id);
            console.warn("SQ_BDS_FINISHED");
        }
    });
});
