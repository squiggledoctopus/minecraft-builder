import { system } from "@minecraft/server";

// The pedestal points at the throat. Only change the matching insets.
const pulsing = new Set();
export async function awaken(block) {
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
    const lighting = cell(0,0,8)?.typeId !== bright;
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
            const b = cell(0,h,8);
            change(b);
            if (lighting && b?.typeId === bright) {
                dimension.spawnParticle("minecraft:basic_flame_particle",
                    {x:x+8*dx+0.5-dx,y:y+h+0.5,z:z+8*dz+0.5-dz});
            }
            if (h%6 === 0) dimension.playSound("beacon.activate",block.location,{pitch:0.5+h/24});
            await system.waitTicks(2);
        }
    } finally {
        pulsing.delete(key);
    }
}
