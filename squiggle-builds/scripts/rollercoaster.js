import { report } from "./construction.js";
import { system, world, MolangVariableMap } from "@minecraft/server";
import { launchCart } from "./volcano.js";

const approach = 32;

export const rollercoaster = {
    name:"rollercoaster", side:[-48,48], forward:[3,105+approach], height:[-1,65],
    plan:() => ({floor:0, phases:["ride"]}),
    furnish(at) {
        stockReef((x,y,z) => at(x,y,z+approach));
    },
    hint:"The Sky Serpent awaits!"
};

function stockReef(at) {
    // One bounded school per tank, including after rebuilds and repeat rides.
    const type = "minecraft:tropicalfish";
    const centre = at(0,7,40);
    const school = centre.dimension.getEntities({
        type, tags:["sq_reef"], location:centre.center(), maxDistance:25
    });
    const varieties = ["clownfish","blue_dory","yellow_tang","parrot_fish",
        "red_snapper","queen_angel_fish","butterfly_fish"];
    for (let i=school.length; i<28; i++) {
        const x = 3*(Math.floor(i/2)-7)+1;
        const water = at(x,3+i%3,i%2 ? 43 : 37);
        if (!water.isLiquid) throw Error("Incomplete aquarium");
        const fish = water.dimension.spawnEntity(type,water.center(),{initialPersistence:true});
        fish.addTag("sq_reef");
        fish.triggerEvent("minecraft:become_"+varieties[i%varieties.length]);
    }
}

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
            stage = showCue(stage,side,p.y-y+2,forward,dimension,position,player,cart);
        }
    } finally {
        activeCarts.delete(id);
        if (cart.isValid) cart.remove();
        dispatches.delete(key);
        if (manager.hasTickingArea(area)) manager.removeTickingArea(area);
    }
}

// Fixed launch sites let spectators follow the cart around the last bends.
const colours = [[0.08,1,0.93],[1,0.21,0.38],[1,0.77,0.08],[0.65,0.26,1]];
function tracer(dim, index) {
    const tint = new MolangVariableMap();
    const [red,green,blue] = colours[index%colours.length];
    tint.setColorRGB("variable.color",{red,green,blue});
    return p => dim.spawnParticle("minecraft:colored_flame_particle",p,tint);
}

async function burst(dim, position, s, f, height, colour) {
    const spark = tracer(dim,colour);
    const origin = position(s,height,f-22);
    dim.playSound("firework.launch",position(s,4,f-22),{volume:2,pitch:1+colour/8});
    for (let h=3; h<height; h+=2) {
        spark(position(s,h,f-22));
        spark(position(s,h+1,f-22));
        await system.waitTicks(1);
    }
    dim.playSound("firework.large_blast",origin,{volume:3,pitch:0.8+colour/6});
    dim.spawnParticle("minecraft:sonic_explosion",origin);
    for (let r=1; r<=5; r++) {
        for (let i=0; i<20; i++) {
            const angle = Math.PI*i/10;
            spark(position(s+r*Math.cos(angle),height+r*Math.sin(angle)-r*r/16,
                f-22+Math.sin(3*angle)*r*.55));
        }
        await system.waitTicks(2);
    }
    dim.playSound("firework.twinkle",origin,{volume:2});
}

// Bedrock does not turn the passenger's camera with the cart. Aim each
// bloom once, then leave it in world space so the rider passes through it.
async function bloom(player,cart,index) {
    if (!player.isValid || !cart.isValid || player.dimension.id !== cart.dimension.id) return;
    const eye = player.getHeadLocation(), view = player.getViewDirection();
    const wall = player.getBlockFromViewDirection({maxDistance:14});
    const range = wall ? Math.hypot(...["x","y","z"].map(k =>
        wall.block.location[k]+wall.faceLocation[k]-eye[k])) : 14;
    if (range<2) return;
    const distance = Math.min(11,range*.72);
    const horizontal = Math.hypot(view.x,view.z);
    const right = horizontal>.01 ? {x:view.z/horizontal,z:-view.x/horizontal} : {x:1,z:0};
    const dim = player.dimension;
    const spark = tracer(dim,index), core = tracer(dim,index+2);
    const offset = (index%2 ? 1 : -1)*.16;
    const point = (u,v) => ({
        x:eye.x+distance*(view.x+right.x*(u+offset)+view.y*right.z*v),
        y:eye.y+distance*(view.y+horizontal*v),
        z:eye.z+distance*(view.z+right.z*(u+offset)-view.y*right.x*v)
    });
    player.playSound("firework.blast",{pitch:1+index%4*.16,volume:.7});
    for (let r=1; r<=6; r++) {
        for (let j=0; j<18; j++) {
            const a = j*Math.PI/9+index;
            const x = Math.cos(a)*r*.044, y = Math.sin(a)*r*.044;
            spark(point(x,.12+y-r*r*.002));
            if (j%3===0) core(point(x*.55,.12+y*.55));
        }
        await system.waitTicks(1);
    }
}

async function curtain(player,cart,count) {
    for (let i=0; i<count; i++) {
        if (!cart.isValid || !player.isValid) return;
        await bloom(player,cart,i);
        await system.waitTicks(6);
    }
}

function showCue(stage,s,h,f,dim,position,player,cart) {
    const volley = (...args) => burst(dim,position,...args).catch(error => report("Sky Serpent sparks",error));
    const fan = count => curtain(player,cart,count).catch(error => report("Sky Serpent fan",error));
    switch (stage) {
        case 0:
            if (h<59) return stage;
            player.playSound("beacon.activate",{pitch:.65});
            break;
        case 1:
            if (f<93 || s>29) return stage;
            player.playSound("mob.enderdragon.flap",{pitch:.65});
            break;
        case 2:
            if (s>-13) return stage;
            player.playSound("mob.enderdragon.growl",{volume:.55,pitch:.8});
            break;
        case 3:
            if (f>83) return stage;
            player.playSound("chime.amethyst_block",{pitch:.6});
            break;
        case 4:
            if (s<-18) return stage;
            player.playSound("chime.amethyst_block",{pitch:1.55});
            break;
        case 5:
            if (f>42 || s>23) return stage;
            player.playSound("ambient.underwater.enter");
            // Bedrock can unload the school while the rider is on the far hill.
            try {
                stockReef((x,y,z) => dim.getBlock(position(x,y,z-22)));
            } catch (error) { report("Sky Serpent reef",error); }
            break;
        case 6:
            if (s>-22) return stage;
            player.playSound("ambient.underwater.exit");
            break;
        case 7:
            if (h<40) return stage;
            player.playSound("beacon.activate",{pitch:1.3});
            break;
        case 8:
            if (s>-41 || f>46) return stage;
            volley(-36,19,24,0);
            fan(4);
            break;
        case 9:
            if (f>24) return stage;
            volley(-23,6,16,1);
            volley(-30,7,21,2);
            fan(4);
            break;
        case 10:
            if (s<-24) return stage;
            volley(-10,22,17,3);
            volley(-6,13,13,0);
            fan(4);
            break;
        case 11:
            if (f<28) return stage;
            volley(-2,33,16,2);
            volley(6,29,12,1);
            volley(-8,34,12,0);
            fan(3);
            break;
        case 12:
            if (s<-6) return stage;
            volley(11,24,22,0);
            volley(16,31,18,3);
            volley(9,12,17,2);
            fan(6);
            break;
        default: return stage;
    }
    return stage+1;
}
