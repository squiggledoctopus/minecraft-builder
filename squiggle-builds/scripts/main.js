import { Player, system, world } from "@minecraft/server";
import { construction } from "./construction.js";

const build = construction(system, world);
const pyramid = {
    name: "pyramid", side: [-30, 30], forward: [3, 63], height: [-1, 37],
    hint: "Walk between the guardians to enter the Lost Pyramid."
};

system.afterEvents.scriptEventReceive.subscribe(({ id, sourceEntity }) => {
    if (id === "squiggle:pyramid" && sourceEntity instanceof Player) {
        build(sourceEntity, pyramid);
    }
});
