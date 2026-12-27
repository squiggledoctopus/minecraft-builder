import { ItemStack, world } from "@minecraft/server";
import { report } from "./construction.js";

function stock(block, supplies) {
    const chest = block?.getComponent("minecraft:inventory")?.container;
    if (block?.typeId !== "minecraft:chest" || !chest || chest.emptySlotsCount !== chest.size) {
        throw Error("Missing or occupied dungeon chest");
    }
    supplies.forEach(([item, amount], index) =>
        chest.setItem(index, new ItemStack("minecraft:" + item, amount ?? 1)));
}

function peaceful() {
    return world.getDifficulty() === "Peaceful";
}

export const dungeon = {
    name: "dungeon", side: [-24,24], forward: [3,100], height: [0,50],
    plan({ origin, bounds: { dimension } }) {
        const raised = origin[1] - 41 <= dimension.heightRange.min;
        return { floor: raised ? -1 : -41, phases: ["keep", raised ? "rise" : "road"] };
    },
    furnish(at, { floor }) {
        stock(at(11,floor+25,57), [["iron_sword"],["shield"],["bread",12],["iron_chestplate"],["torch",32]]);
        stock(at(-17,floor+25,78), [["golden_apple",2],["bow"],["arrow",32]]);
        stock(at(8,floor+18,88), [["lapis_lazuli",32],["book",6],["experience_bottle",32]]);
        stock(at(-9,floor+18,84), [["blaze_powder",8],["nether_wart",6],["glass_bottle",6],["glistering_melon_slice",4],["water_bucket"]]);
        // Stock once during construction. Neither lever presses nor deaths issue loot.
        stock(at(-3,floor+5,96), [["diamond",8],["netherite_ingot"],["enchanted_golden_apple"],["emerald",24]]);
        const lever = at(0,floor+6,84);
        const throne = key(lever.location, lever.dimension.id);
        if (world.getDynamicProperty(throne) === "defeated") world.setDynamicProperty(throne, undefined);
        if (!peaceful()) {
            for (const x of [-9,9]) {
                const cell = at(x,floor+25,75);
                const point = cell.bottomCenter();
                if (!cell.dimension.getEntities({ type: "minecraft:zombie", location: point, maxDistance: 4 }).length) {
                    cell.dimension.spawnEntity("minecraft:zombie", point).nameTag = "The Last Watch";
                }
            }
        }
    },
    hint: "Descend the spiral. Follow the violet stones to the altar. The golden lever challenges the King."
};

// Coordinates relative to the lever, oriented by its neighbouring carved stone.
function offset({ x,y,z,dx,dz }, side, up, ahead) {
    return { x: x+dz*side+dx*ahead, y: y+up, z: z-dx*side+dz*ahead };
}

function station(block) {
    for (const [dx,dz] of [[0,1],[1,0],[0,-1],[-1,0]]) {
        const anchor = { ...block.location, dx, dz };
        if (block.dimension.getBlock(offset(anchor,0,-1,1))?.typeId === "minecraft:chiseled_deepslate") {
            return anchor;
        }
    }
}

function key({x,y,z}, dimensionId) {
    // Preserve the saved keys of existing Overworld dungeons.
    const suffix = dimensionId === "minecraft:overworld" ? "" : "_" + dimensionId.replace(":", "_");
    return `sq:king_${x}_${y}_${z}${suffix}`;
}

function open(dimension, anchor, side, ahead, height, material) {
    const gate = [];
    for (let u = -1; u <= 1; u++) {
        for (let h = -1; h < height-1; h++) {
            const block = dimension.getBlock(offset(anchor,side+u,h,ahead));
            if (block?.typeId !== "minecraft:" + material && !block?.isAir) return false;
            if (!block.isAir) gate.push(block);
        }
    }
    for (const block of gate) block.setType("minecraft:air");
    return gate.length > 0;
}

function vault(dimension, anchor) {
    return open(dimension,anchor,-6,10,3,"iron_bars");
}

function challenge(player, dimension, anchor) {
    const lock = dimension.getBlock(offset(anchor,-6,0,10));
    if (lock?.typeId !== "minecraft:iron_bars") return;
    if (peaceful()) {
        player.sendMessage("The King sleeps in Peaceful. Look through the vault window behind the throne.");
        return;
    }
    const id = key(anchor, dimension.id);
    const previous = world.getDynamicProperty(id);
    if (previous === "defeated") {
        vault(dimension, anchor);
        return;
    }
    if (previous) {
        // An unloaded king must not be mistaken for a missing one.
        for (const x of [-12,0,12]) {
            for (const z of [-3,9]) {
                if (!dimension.isChunkLoaded(offset(anchor,x,0,z))) {
                    player.sendMessage("Wait for the throne room to load and try again.");
                    return;
                }
            }
        }
        if (world.getEntity(previous)?.isValid) return;
    }
    const spawn = dimension.getBlock(offset(anchor,0,-1,4));
    const king = dimension.spawnEntity("minecraft:wither_skeleton", spawn.bottomCenter());
    try {
        king.nameTag = "The Forgotten King";
        king.setDynamicProperty("sq:throne", JSON.stringify({ ...anchor, dimensionId: dimension.id }));
        // Vanilla mobs may lack the equippable component. Only target this entity.
        for (const [slot,item] of [["armor.head","golden_helmet"],["armor.chest","diamond_chestplate"],
                                   ["armor.legs","iron_leggings"],["armor.feet","iron_boots"],["weapon.mainhand","iron_sword"]]) {
            const result = king.runCommand(`replaceitem entity @s slot.${slot} 0 minecraft:${item}`);
            if (!result.successCount) throw Error("King equipment");
        }
        world.setDynamicProperty(id, king.id);
    } catch (error) {
        king.remove();
        throw error;
    }
    dimension.playSound("ambient.cave", spawn.center());
}

export function dungeonLever(block, player, base) {
    if (!["minecraft:crying_obsidian","minecraft:gilded_blackstone","minecraft:polished_diorite"].includes(base)) return;
    const dimension = block.dimension;
    const anchor = station(block);
    if (!anchor) return;
    if (base === "minecraft:gilded_blackstone") {
        challenge(player, dimension, anchor);
    } else {
        const moved = base === "minecraft:crying_obsidian"
            ? open(dimension,anchor,0,7,3,"iron_bars")
            : open(dimension,anchor,0,3,2,"deepslate_bricks");
        if (moved) {
            dimension.playSound("ambient.cave", block.center());
            dimension.spawnParticle("minecraft:basic_smoke_particle", block.center());
        }
    }
}

export function kingDied({ deadEntity }) {
    if (deadEntity.typeId !== "minecraft:wither_skeleton") return;
    try {
        const home = deadEntity.getDynamicProperty("sq:throne");
        if (!home) return;
        const anchor = JSON.parse(home);
        const id = key(anchor, anchor.dimensionId ?? "minecraft:overworld");
        if (world.getDynamicProperty(id) !== deadEntity.id) return;
        world.setDynamicProperty(id, "defeated");
        const dimension = deadEntity.dimension;
        // If the King crossed a portal, the home lever can release the vault later.
        if (dimension.id !== (anchor.dimensionId ?? "minecraft:overworld")) return;
        if (vault(dimension, anchor)) {
            for (const player of dimension.getPlayers({ location: deadEntity.location, maxDistance: 24 })) {
                player.sendMessage("The Forgotten King has fallen! The royal vault is open.");
            }
        }
    } catch (error) {
        report("royal vault", error);
    }
}
