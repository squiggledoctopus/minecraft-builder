import { system } from "@minecraft/server";

// The pedestal points at the throat. Only change the matching insets.
const pulsing = new Set();
export async function awaken(block, player) {
    const {dimension, location: {x,y,z}} = block;
    const key = [dimension.id,x,y,z].join(":");
    if (pulsing.has(key) || block.below()?.typeId !== "minecraft:ancient_debris") return;
    const at = (u,v,w) => dimension.getBlock({x:x+u,y:y+v,z:z+w});
    if (at(0,-2,0)?.typeId !== "minecraft:lodestone") return;
    const axis = [[1,0],[-1,0],[0,1],[0,-1]].find(([i,j]) =>
        at(i,-2,j)?.typeId === "minecraft:gilded_blackstone" &&
        at(i*8,-1,j*8)?.typeId === "minecraft:crying_obsidian");
    if (!axis) return;
    const [dx,dz] = axis;
    const cell = (s,h,f) => at(dx*f+dz*s,h,dz*f-dx*s);
    const dark = "minecraft:red_glazed_terracotta", bright = "minecraft:shroomlight";
    const lighting = cell(0,0,7)?.typeId !== bright;
    const change = b => {
        if (b?.typeId === (lighting ? dark : bright)) b.setType(lighting ? bright : dark);
    };
    pulsing.add(key);
    try {
        for (let i=0; i<10; i++) {
            if (at(0,-1,0)?.typeId !== "minecraft:ancient_debris") return;
            for (const side of [-2,2]) change(cell(side,-2,i));
            if (i%3 === 0) dimension.playSound("mob.enderdragon.flap", block.location, {pitch:0.55+i/20});
            await system.waitTicks(6);
        }
        for (let h=0; h<=32; h++) {
            const b = cell(0,h,7);
            change(b);
            if (lighting && b?.typeId === bright) {
                dimension.spawnParticle("minecraft:basic_flame_particle",
                    {x:x+7*dx+0.5-dx,y:y+h+0.5,z:z+7*dz+0.5-dz});
            }
            if (h%6 === 0) dimension.playSound("beacon.activate",block.location,{pitch:0.5+h/24});
            await system.waitTicks(2);
        }
        if (player?.isValid) player.onScreenDisplay.setActionBar("Gold lever: ride to camp");
        await erupt(dimension, x+8*dx+.5, y, z+8*dz+.5);
    } finally {
        pulsing.delete(key);
    }
}

// The gold dispatch lever faces across the platform to a backed launch rail.
export async function depart(block, player) {
    const {dimension, location:{x,y,z}} = block;
    const at = (u,h,v) => dimension.getBlock({x:x+u,y:y+h,z:z+v})?.typeId;
    if (at(0,-2,0) !== "minecraft:lodestone") return;
    const axis = [[1,0],[-1,0],[0,1],[0,-1]].find(([i,j]) =>
        at(2*i,-1,2*j) === "minecraft:golden_rail" &&
        at(2*i-j,-1,2*j+i) === "minecraft:polished_blackstone_bricks" &&
        at(-j,-2,i) === "minecraft:cut_copper");
    if (!axis) return;
    const [dx,dz] = axis;
    const location = {x:x+2*dx+.5,y:y-.9,z:z+2*dz+.5};
    if (dimension.getEntities({type:"minecraft:minecart",location,maxDistance:3}).length) return;
    const cart = dimension.spawnEntity("minecraft:minecart", location);
    const seat = cart.getComponent("minecraft:rideable");
    if (!seat.addRider(player)) {
        cart.remove();
        return;
    }
    cart.applyImpulse({x:.25*dz,y:0,z:-.25*dx});
    // Only retire our own empty cart, including an early dismount.
    for (let i=0; i<120 && cart.isValid; i++) {
        await system.waitTicks(10);
        if (cart.isValid && !seat.getRiders().length) {
            cart.remove();
            return;
        }
    }
}

// Staggered fountains above the pool. Leave all terrain and fluids untouched.
async function erupt(dimension, x, y, z) {
    for (let tick=0; tick<800; tick+=4) {
        if (dimension.getBlock({x,y:y+36,z})?.typeId !== "minecraft:lava") return;
        if (tick%80===0) dimension.playSound("mob.enderdragon.growl", {x,y:y+44,z}, {volume:4,pitch:.6});
        for (let jet=0; jet<8; jet++) {
            const t = ((tick+jet*9)%64)/64;
            const angle = jet*2.4 + tick/90;
            const radius = 1+13*t;
            const h = y+38+(18+jet%4*3)*4*t*(1-t);
            if (h>=dimension.heightRange.max) continue;
            const plume = {x:x+radius*Math.cos(angle),y:h,z:z+radius*Math.sin(angle)};
            dimension.spawnParticle("minecraft:lava_particle",plume);
            dimension.spawnParticle("minecraft:basic_flame_particle",plume);
            if (jet%2===0) dimension.spawnParticle("minecraft:campfire_tall_smoke_particle",plume);
            if (tick%12===0 && jet===7) dimension.spawnParticle("minecraft:huge_explosion_emitter",plume);
        }
        await system.waitTicks(4);
    }
}
