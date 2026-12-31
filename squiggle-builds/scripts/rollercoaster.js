import { system } from "@minecraft/server";
import { launchCart } from "./volcano.js";

export const rollercoaster = {
    name:"rollercoaster", side:[-48,48], forward:[3,105], height:[-1,65],
    plan:() => ({floor:0, phases:["ride"]}),
    hint:"The Sky Serpent awaits!"
};

const dispatches = new Set();

export async function rideSerpent(block, player) {
    const {dimension,location:{x,y,z}} = block;
    if (block.below(2)?.typeId !== "minecraft:lodestone") return;
    const axis = [[1,0],[-1,0],[0,1],[0,-1]].find(([i,j]) =>
        dimension.getBlock({x:x+2*i,y:y-1,z:z+2*j})?.typeId === "minecraft:golden_rail" &&
        dimension.getBlock({x:x+2*i-j,y:y-1,z:z+2*j+i})?.typeId === "minecraft:dark_prismarine");
    if (!axis) return;
    const [dx,dz] = axis;
    const key = [dimension.id,x,y,z].join("/");
    if (dispatches.has(key)) return;
    const position = (s,h,f) => ({x:x+.5+dz*s+dx*f,y:y-2+h,z:z+.5-dx*s+dz*f});
    const cart = launchCart(player,dimension,position(0,1.1,2),dz,-dx);
    if (!cart) return;
    dispatches.add(key);
    cart.addTag("sq_serpent");
    try {
        for (let t=0; t<3200; t+=5) {
            await system.waitTicks(5);
            if (!cart.isValid || !player.isValid || !cart.getComponent("minecraft:rideable").getRiders().length) break;
        }
    } finally {
        if (cart.isValid) cart.remove();
        dispatches.delete(key);
    }
}
