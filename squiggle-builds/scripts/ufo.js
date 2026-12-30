import { ItemStack, system } from "@minecraft/server";

const pulseKey = "squiggle:star_pulse";
export const ufo = {
    name: "ufo", side: [-32,32], forward: [3,65], height: [-2,72],
    plan: () => ({ floor: 0, phases: ["land"] }),
    furnish(at) {
        const locker = at(-4,0,40)?.getComponent("minecraft:inventory")?.container;
        if (!locker || locker.emptySlotsCount !== locker.size) throw Error("Check the star locker");
        const lens = new ItemStack("minecraft:spyglass");
        lens.nameTag = "Starfire • Pulse Blaster";
        lens.setLore(["Aim and use to pulse at monsters."]);
        lens.setDynamicProperty(pulseKey, true);
        locker.setItem(13, lens);
        // Brief distress signal during the approach. Never hold chunks open.
        let flashes = 32;
        function flash() {
            try {
                if (at(0,1,33)?.typeId !== "minecraft:black_concrete") return;
                const lit = flashes % 2 === 0;
                for (const z of [11,15,19]) {
                    replaceStar(at(2,2,z), lit ? "shroomlight" : "red_stained_glass",
                        lit ? "red_stained_glass" : "shroomlight");
                }
                if (--flashes) system.runTimeout(flash, lit ? 7 : 27);
            } catch {
                // The crew left the site and it unloaded.
            }
        }
        system.runTimeout(flash, 12);
    },
    hint: "Something is still blinking inside."
};

const cooling = new Set();
const targets = new Set(["zombie","husk","drowned","skeleton","stray","creeper","witch",
    "pillager","vindicator","evocation_illager","blaze","wither_skeleton","phantom","slime","magma_cube"]
    .map(name => "minecraft:" + name));

export function firePulse({source, itemStack}) {
    if (itemStack?.typeId !== "minecraft:spyglass" || !itemStack.getDynamicProperty(pulseKey)) return;
    const id = source.id;
    if (cooling.has(id)) return;
    cooling.add(id);
    system.runTimeout(() => cooling.delete(id), 16);

    const origin = source.getHeadLocation(), aim = source.getViewDirection();
    const wall = source.getBlockFromViewDirection({maxDistance:24, includePassableBlocks:true});
    const range = wall ? Math.hypot(...["x","y","z"].map(k =>
        wall.block.location[k] + wall.faceLocation[k] - origin[k])) : 24;
    const hit = source.getEntitiesFromViewDirection({maxDistance:24})
        .sort((a,b) => a.distance-b.distance)[0];
    const end = Math.min(range, hit?.distance ?? 24);
    source.dimension.playSound("mob.guardian.attack", origin, {pitch:1.9});
    for (let d = 0.6; d < end; d += 0.45) {
        source.dimension.spawnParticle("minecraft:endrod", {
            x:origin.x+aim.x*d, y:origin.y+aim.y*d-0.18*(1-d/end), z:origin.z+aim.z*d
        });
    }
    if (end === range && wall?.block.typeId === "minecraft:target") {
        source.playSound("random.orb", {pitch:1.6});
    }
    if (hit && hit.distance < range && targets.has(hit.entity.typeId)) {
        hit.entity.applyDamage(9, {damagingEntity:source, cause:"magic"});
    }
}

// Read the local coordinate frame from the plinth. No saved player or world coordinates.
function station(block) {
    const {x,y,z} = block.location, dim = block.dimension;
    const plate = block.typeId === "minecraft:polished_blackstone_pressure_plate";
    const floor = y - (plate ? 1 : 2);
    if (dim.getBlock({x,y:floor,z})?.typeId !== "minecraft:lodestone") return;
    for (const [dx,dz] of [[0,1],[1,0],[0,-1],[-1,0]]) {
        const at = (s,h,f) => dim.getBlock({x:x+s*dz+f*dx, y:floor+1+h, z:z-s*dx+f*dz});
        if (at(0,-1,1)?.typeId === "minecraft:crying_obsidian") return at;
    }
}

function replaceStar(block, before, after) {
    if (block?.typeId === "minecraft:" + before) block.setType("minecraft:" + after);
}

async function beam(player, block, at, height, forward, facing) {
    const dim = block.dimension;
    dim.playSound("beacon.activate", block.center(), {pitch:1.7});
    for (let i=0; i<4; i++) {
        if (!player.isValid || player.dimension.id !== dim.id || !block.isValid) return;
        const p = player.location;
        if (Math.hypot(p.x-block.x-0.5,p.y-block.y,p.z-block.z-0.5)>6) return;
        for (let j=0; j<12; j++) dim.spawnParticle("minecraft:endrod", {
            x:p.x+0.65*Math.cos(j+i), y:p.y+i*0.5, z:p.z+0.65*Math.sin(j+i)
        });
        await system.waitTicks(3);
    }
    if (!player.isValid || player.dimension.id !== dim.id || !block.isValid) return;
    const p = player.location;
    if (Math.hypot(p.x-block.x-0.5,p.y-block.y,p.z-block.z-0.5)>6) return;
    const feet = at(0,height,forward);
    if (!feet?.isAir || !feet.above()?.isAir || feet.below()?.typeId !== "minecraft:sea_lantern" ||
        !player.tryTeleport(feet.bottomCenter(), {checkForBlocks:true,
            facingLocation:at(0,height+1,forward+facing).center()})) {
        player.sendMessage("Clear the landing light and try again.");
        return;
    }
    dim.playSound("mob.endermen.portal", player.location);
}

export async function starControl(block, player, base) {
    if (!["minecraft:gold_block","minecraft:diamond_block","minecraft:emerald_block",
        "minecraft:amethyst_block"].includes(base)) return;
    const at = station(block);
    if (!at) return;
    if (base === "minecraft:gold_block") {
        if (at(0,0,3)?.typeId !== "minecraft:iron_block") return;
        for (let h=1; h<=5; h++) {
            replaceStar(at(0,h,3),"black_concrete","sea_lantern");
            block.dimension.playSound("beacon.activate", block.center(), {pitch:0.45+h/4});
            await system.waitTicks(5);
        }
        for (const x of [-3,3]) for (let z=-12; z<=12; z+=3) {
            replaceStar(at(x,-1,z),"black_concrete","sea_lantern");
        }
        for (let x=-2; x<=2; x++) for (let h=0; h<4; h++) {
            replaceStar(at(x,h,6),"iron_block","air");
        }
        replaceStar(at(0,0,14),"iron_block","diamond_block");
    } else if (base === "minecraft:amethyst_block") {
        for (let x=-7; x<=-1; x++) {
            for (let h=0; h<6; h++) replaceStar(at(x,h,-3),"black_concrete","air");
            block.dimension.playSound("random.orb",block.center(),{pitch:1+x/11});
            await system.waitTicks(3);
        }
    } else {
        const up = base === "minecraft:diamond_block";
        const dy = up ? 52 : -52;
        if (at(0,dy,0)?.typeId === (up ? "minecraft:emerald_block" : "minecraft:diamond_block")
            && at(0,dy+1,0)?.typeId === "minecraft:lever") {
            await beam(player,block,at,dy,-2,up ? -4 : -3);
        } else player.sendMessage("Check the other transmitter.");
    }
}

export async function crossGate(block, player) {
    const at = station(block);
    if (!at) return;
    const outward = at(1,-1,0)?.typeId === "minecraft:gold_block";
    if (!outward && at(1,-1,0)?.typeId !== "minecraft:emerald_block") return;
    if (at(0,0,outward ? -6 : 6)?.typeId !== "minecraft:polished_blackstone_pressure_plate") return;
    if (outward && !at(0,0,-1)?.isAir) return;
    await beam(player,block,at,0,outward ? -9 : 10,outward ? -4 : 5);
}
