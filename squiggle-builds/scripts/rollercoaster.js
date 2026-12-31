import { report } from "./construction.js";
import { system, world, MolangVariableMap } from "@minecraft/server";
import { launchCart } from "./volcano.js";

export const rollercoaster = {
    name:"rollercoaster", side:[-48,48], forward:[3,105], height:[-1,65],
    plan:() => ({floor:0, phases:["ride"]}),
    furnish(at) {
        for (const x of [-16,-8,0,8,16]) {
            const water = at(x,7,40);
            if (!water.isLiquid) throw Error("Incomplete aquarium");
            const location = water.center();
            const type = "minecraft:tropicalfish";
            if (!water.dimension.getEntities({type,location,maxDistance:6}).length) {
                water.dimension.spawnEntity(type,location);
            }
        }
    },
    hint:"The Sky Serpent awaits!"
};

const dispatches = new Set();
const activeCarts = new Set();

export function retireSerpent({entity}) {
    if (entity.typeId === "minecraft:minecart" && entity.hasTag("sq_serpent") && !activeCarts.has(entity.id)) {
        entity.remove();
    }
}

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
    const id = cart.id;
    activeCarts.add(id);
    cart.addTag("sq_serpent");
    const manager = world.tickingAreaManager;
    const area = "sq_serpent_"+key.replace(/[:\/]/g,"_");
    let stage = 0;
    try {
        const station = block.location;
        await manager.createTickingArea(area,{dimension,from:station,to:station});
        for (let t=0; t<3200; t+=5) {
            await system.waitTicks(5);
            if (!cart.isValid || !player.isValid || player.dimension.id !== dimension.id) break;
            const p = cart.location;
            const side = (p.x-x-.5)*dz-(p.z-z-.5)*dx;
            const forward = 22+(p.x-x-.5)*dx+(p.z-z-.5)*dz;
            if (!cart.getComponent("minecraft:rideable").getRiders().some(r => r.id === player.id)) {
                // A dismount on the lift or inside the tank has no walkable exit.
                const q = player.location;
                if (Math.hypot(q.x-p.x,q.y-p.y,q.z-p.z)<6 &&
                    (forward<29 || forward>31 || side < -8)) {
                    player.tryTeleport(position(0,1,-2),{checkForBlocks:true});
                }
                break;
            }
            stage = showCue(stage,side,p.y-y+2,forward,dimension,position,player);
        }
    } finally {
        activeCarts.delete(id);
        if (cart.isValid) cart.remove();
        dispatches.delete(key);
        if (manager.hasTickingArea(area)) manager.removeTickingArea(area);
    }
}

// Colour individual sparks instead of spawning explosive rockets near riders.
// The four volleys travel with the train and finish above the viewing terrace.
const colours = [[0.08,1,0.93],[1,0.21,0.38],[1,0.77,0.08],[0.65,0.26,1]];
async function burst(dim, position, s, f, height, colour) {
    const tint = new MolangVariableMap();
    const [red,green,blue] = colours[colour];
    tint.setColorRGB("variable.color",{red,green,blue});
    const spark = (x,h,z) => dim.spawnParticle("minecraft:colored_flame_particle",
        position(s+x,h,f-22+z),tint);
    const origin = position(s,height,f-22);
    dim.playSound("firework.launch",position(s,4,f-22),{volume:2,pitch:1+colour/8});
    for (let h=3; h<height; h+=2) {
        spark(0,h,0);
        spark(0,h+1,0);
        await system.waitTicks(1);
    }
    dim.playSound("firework.large_blast",origin,{volume:3,pitch:0.8+colour/6});
    dim.spawnParticle("minecraft:sonic_explosion",origin);
    for (let r=1; r<=5; r++) {
        for (let i=0; i<16; i++) {
            const angle = Math.PI*i/8;
            spark(r*Math.cos(angle),height+r*Math.sin(angle)-r*r/16,Math.sin(3*angle)*r*.55);
        }
        await system.waitTicks(2);
    }
    dim.playSound("firework.twinkle",origin,{volume:2});
}

function showCue(stage,s,h,f,dim,position,player) {
    const volley = (...args) => burst(dim,position,...args).catch(error => report("Sky Serpent sparks",error));
    switch (stage) {
        case 0:
            if (h<59) return stage;
            player.playSound("beacon.activate",{pitch:.65});
            break;
        case 1:
            if (s>-32 || h>11) return stage;
            player.playSound("mob.enderdragon.growl",{volume:.4,pitch:.8});
            break;
        case 2:
            if (f>60) return stage;
            player.playSound("random.orb",{pitch:.7});
            break;
        case 3:
            if (f>42 || s>21) return stage;
            player.playSound("beacon.ambient",{pitch:1.75});
            break;
        case 4:
            if (s>-41 || f>46) return stage;
            volley(-36,19,24,0);
            break;
        case 5:
            if (f>24) return stage;
            volley(-23,6,16,1);
            volley(-30,7,21,2);
            break;
        case 6:
            if (s<-24) return stage;
            volley(-10,22,17,3);
            volley(-6,13,13,0);
            break;
        case 7:
            if (f<28) return stage;
            volley(-2,33,16,2);
            volley(6,29,12,1);
            volley(-8,34,12,0);
            break;
    }
    return stage+1;
}
