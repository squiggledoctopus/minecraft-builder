import { ItemStack, Player, system, world } from "@minecraft/server";
import { construction, report } from "./construction.js";

import { maze, activateSeal, reachSummit } from "./maze.js";
import { bunker } from "./bunker.js";
import { dungeon, dungeonLever, kingDied } from "./dungeon.js";

const build = construction(system, world);
const atlantis = {
    name: "atlantis", side: [-28,28], forward: [3,60], height: [-2,21],
    plan({ origin, at, bounds: { dimension } }) {
        // Only sample the player's loaded column. Keep the dock just
        // above the surface even if the player starts below it.
        const { min, max } = dimension.heightRange;
        const y = origin[1];
        const wet = offset => /^minecraft:(water|flowing_water|bubble_column|kelp|seagrass)$/.test(
            at(0,offset,0)?.typeId);
        let surface = 0;
        while (surface >= -3 && y+surface >= min && !wet(surface)) surface--;
        let floor = -1;
        if (surface >= -3 && y+surface >= min) {
            while (y+surface+1 < max && wet(surface+1)) surface++;
            floor = surface+1-16;
        }
        return { floor: Math.max(min+3-y, floor), phases: ["seal", "open"] };
    },
    verify(at, { floor }) {
        const conduit = at(14,floor+3,10);
        if (conduit?.typeId !== "minecraft:conduit") throw Error("Missing conduit");
        if (!conduit.isWaterlogged) conduit.setWaterlogged(true);
        if (!conduit.isWaterlogged || at(-3,floor,9)?.typeId !== "minecraft:water" ||
            at(-25,floor+1,30)?.typeId !== "minecraft:bed") throw Error("Incomplete habitat");
    },
    furnish(at, { floor }) {
        const loot = at(20,floor+1,53)?.getComponent("minecraft:inventory")?.container;
        if (!loot || loot.emptySlotsCount !== loot.size) throw Error("Missing or occupied treasury");
        loot.setItem(13, new ItemStack("minecraft:heart_of_the_sea"));
        loot.setItem(11, new ItemStack("minecraft:nautilus_shell", 8));
        loot.setItem(15, new ItemStack("minecraft:prismarine_crystals", 16));
    },
    hint: "Climb to the dock. Drop on blue, ride bubbles on green or use the centre ladder."
};

const arena = {
    name: "arena", side: [-42,42], forward: [3,71], height: [-1,26],
    plan: () => ({ floor: 0, phases: ["raise"] }),
    hint: "Take the side stairs for the stands or follow the red path to the cells. Fighter gates are at either end."
};

const treehouse = {
    name: "treehouse", side: [-28,28], forward: [3,59], height: [-2,48],
    plan: () => ({ floor: 0, phases: ["grow"] }),
    verify(at) {
        // A neighbour update can change the block ID before the first fluid tick.
        if (!["minecraft:water", "minecraft:flowing_water"].includes(at(11,35,20)?.typeId)) {
            throw Error("Missing waterfall source");
        }
    },
    hint: "Follow the lanterns into the roots. Check for bubbles before riding up. Take the stairs down."
};

const pyramid = {
    name: "pyramid", side: [-30, 30], forward: [3, 63], height: [-1, 37],
    furnish(at) {
        const chest = at(-14, 2, 54);
        const inventory = chest?.getComponent("minecraft:inventory")?.container;
        if (chest?.typeId !== "minecraft:chest" || !inventory || inventory.emptySlotsCount !== inventory.size) {
            throw new Error("Missing or occupied chest");
        }
        const crown = new ItemStack("minecraft:golden_helmet");
        crown.nameTag = "§6Crown of the Forgotten Pharaoh";
        inventory.setItem(13, crown);
        inventory.setItem(11, new ItemStack("minecraft:emerald", 8));
        inventory.setItem(15, new ItemStack("minecraft:diamond", 3));
    },
    hint: "Walk between the guardians to enter the Lost Pyramid."
};

system.afterEvents.scriptEventReceive.subscribe(({ id, sourceEntity }) => {
    if (!(sourceEntity instanceof Player)) return;
    if (id === "squiggle:atlantis") build(sourceEntity, atlantis);
    if (id === "squiggle:dungeon") build(sourceEntity, dungeon);
    if (id === "squiggle:arena") build(sourceEntity, arena);
    if (id === "squiggle:treehouse") build(sourceEntity, treehouse);
    if (id === "squiggle:pyramid") build(sourceEntity, pyramid);
    if (id === "squiggle:maze") build(sourceEntity, maze);
    if (id === "squiggle:bunker") build(sourceEntity, bunker);
});

// Both lever edges count. The function checks the shrine, shutters and seal
// in the world, so no coordinates or puzzle state need saving between visits.
world.afterEvents.entityDie.subscribe(kingDied);

world.afterEvents.leverAction.subscribe(({ block, player }) => {
    if (!(player instanceof Player)) return;
    const base = block.below()?.typeId;
    try {
        dungeonLever(block, player, base);
    } catch (error) {
        report("dungeon lever", error);
        player.sendMessage("Check the dungeon gate and try again.");
    }
    if (base === "minecraft:lodestone") {
        try {
            activateSeal(system, player, block);
        } catch (error) {
            report("labyrinth seal", error);
            if (player.isValid) player.sendMessage("Check the sanctuary gate and try the seal again.");
        }
        return;
    }
    if (base !== "minecraft:amethyst_block") return;
    // Ignore the other amethyst station and unrelated levers without a shrine.
    if (!["north", "east", "south", "west"].some(side =>
        block[side]()?.typeId === "minecraft:amethyst_block")) return;
    if (player.getTags().some(tag => tag.startsWith("sq_pyramid_"))) return;
    const { x, y, z } = block.location;
    if (!player.addTag("sq_shrine")) return;
    try {
        player.runCommand(`execute positioned ${x} ${y} ${z} run function pyramid`);
    } catch (error) {
        report("shrine interaction", error);
    } finally {
        // The function consumes its own tag. Allow queued commands to run
        // before clearing a leftover tag on failure.
        if (player.isValid && player.hasTag("sq_shrine")) {
            system.runTimeout(() => {
                if (player.isValid) player.removeTag("sq_shrine");
            }, 4);
        }
    }
});

world.afterEvents.pressurePlatePush.subscribe(({ block, source }) => {
    if (!(source instanceof Player)) return;
    if (block.typeId === "minecraft:stone_pressure_plate") {
        try {
            reachSummit(system, source, block);
        } catch (error) {
            report("labyrinth summit", error);
        }
        return;
    }
    if (block.typeId !== "minecraft:polished_blackstone_pressure_plate") return;
    if (block.below()?.typeId !== "minecraft:emerald_block" ||
        block.above(3)?.typeId !== "minecraft:amethyst_block") return;
    source.onScreenDisplay.setActionBar("§6✦ You have discovered the Tomb of the Forgotten Pharaoh!");
});
