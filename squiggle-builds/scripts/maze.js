import { BlockVolume, ItemStack } from "@minecraft/server";
import { generateMaze, passages, realms } from "./labyrinth.js";

function mazePlan() {
    const seed = Math.floor(Math.random() * 4294967296);
    const cuts = passages(generateMaze(seed));
    return { floor: 0, seed, phases: ["walls", async (site, system, active) => {
        const { position, bounds: { dimension } } = site;
        for (let i = 0; i < cuts.length; i++) {
            if (i && i%32 === 0) {
                await system.waitTicks(1);
                if (!active()) return;
            }
            const [a,b] = cuts[i];
            const volume = new BlockVolume(position(...a), position(...b));
            dimension.fillBlocks(volume, "minecraft:air");
            if (dimension.containsBlock(volume, { excludeTypes: ["minecraft:air"] })) {
                throw Error("Blocked maze corridor");
            }
        }
    }, "plant"] };
}

function checkGround({ position, bounds: { dimension } }) {
    // Limit native queries to strips below the fill volume ceiling.
    for (let z = 3; z <= 83; z += 20) {
        const strip = new BlockVolume(position(-40,-2,z), position(40,16,Math.min(83,z+19)));
        if (dimension.containsBlock(strip, { includeTypes: ["minecraft:bedrock"] })) {
            return "Bedrock in the labyrinth site. Try higher ground.";
        }
    }
}

export const maze = {
    name: "maze", side: [-40,40], forward: [3,83], height: [-2,16],
    plan: mazePlan, checkGround,
    hint: "Follow the lanterns to the fountain. Light all four seals!"
};
