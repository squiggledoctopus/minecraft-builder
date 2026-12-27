import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { runInNewContext } from "node:vm";

const code = readFileSync(new URL("../squiggle-builds/scripts/dungeon.js",import.meta.url),"utf8")
    .replace(/^import .*$/gm,"").replaceAll("export ","");

function fixture() {
    const mobs = new Map(), data = new Map(), blocks = new Map(), messages = [];
    let serial = 0;
    const player = { sendMessage: m => messages.push(m) };
    const world = {
        getEntity: id => mobs.get(id),
        getDifficulty: () => "Normal",
        setDynamicProperty: (k,v) => data.set(k,v),
        getDynamicProperty: k => data.get(k)
    };
    const dimension = {
        id:"minecraft:overworld", heightRange:{min:-64,max:320},
        getPlayers: () => [player], playSound() {}, isChunkLoaded: () => true,
        getBlock({x,y,z}) {
            const id = [this.id,x,y,z].join();
            if (!blocks.has(id)) blocks.set(id,{
                dimension:this, location:{x,y,z}, typeId:"minecraft:air",
                setType(t) { this.typeId=t; },
                get isAir() { return this.typeId==="minecraft:air"; },
                center() { return this.location; },
                bottomCenter() { return this.location; }
            });
            return blocks.get(id);
        },
        spawnEntity(typeId,location) {
            const id = String(++serial);
            const properties = new Map();
            const mob = { id,location,typeId,dimension:this,isValid:true,
                runCommand: () => ({successCount:1}), remove: () => mobs.delete(id),
                getDynamicProperty: k => properties.get(k),
                setDynamicProperty: (k,v) => properties.set(k,v)
            };
            mobs.set(id,mob);
            return mob;
        }
    };
    const reload = () => runInNewContext(code+"\n;({ dungeonLever,kingDied,dungeon })",
        { world, report: (stage,error) => { throw error; } });
    function room(x,dx,dz,site=dimension) {
        const at = (u,y,v) => site.getBlock({ x:x+dz*u+dx*v, y, z:dz*v-dx*u });
        at(0,-1,1).setType("minecraft:chiseled_deepslate");
        for (let u=-7;u<=-5;u++) for (let y=-1;y<=1;y++) at(u,y,10).setType("minecraft:iron_bars");
        return { press: () => reload().dungeonLever(at(0,0,0),player,"minecraft:gilded_blackstone"),
            locked: () => !at(-6,0,10).isAir };
    }
    return { world,dimension,mobs,messages,room,reload };
}

test("all rotations keep separate Kings across script reloads, repeated presses and deaths", () => {
    const { room,mobs,reload,messages } = fixture();
    const rooms = [[0,1],[1,0],[0,-1],[-1,0]].map(([dx,dz],i) => room(i*100,dx,dz));
    for (const r of rooms) { r.press(); r.press(); }
    assert.equal(mobs.size,4);
    const kings = [...mobs.values()];
    for (let i=0;i<4;i++) {
        const event = {deadEntity:kings[i]};
        reload().kingDied(event);
        reload().kingDied(event);
        rooms[i].press();
        assert.equal(mobs.size,4);
        assert.equal(messages.length,i+1);
        rooms.forEach((r,j) => assert.equal(r.locked(),j>i));
    }
});

test("Peaceful, absent Kings, unloaded chunks and stale death events", () => {
    const { room,world,mobs,dimension,reload } = fixture();
    const r = room(0,0,1);
    world.getDifficulty = () => "Peaceful";
    r.press();
    assert.equal(mobs.size,0);
    assert.ok(r.locked());
    world.getDifficulty = () => "Hard";
    r.press();
    const old = [...mobs.values()][0];
    old.remove();
    dimension.isChunkLoaded = () => false;
    r.press();
    assert.equal(mobs.size,0);
    dimension.isChunkLoaded = () => true;
    r.press();
    assert.equal(mobs.size,1);
    reload().kingDied({deadEntity:old});
    assert.ok(r.locked());
    reload().kingDied({deadEntity:[...mobs.values()][0]});
    assert.ok(!r.locked());
});

test("dungeon placement keeps the bottom layer and selects the matching approach", () => {
    const { dimension,reload } = fixture();
    for (const [y,h,path] of [[65,24,"road"],[-60,-61,"rise"],[-23,-24,"rise"],[-22,-63,"road"]]) {
        const plan = reload().dungeon.plan({origin:[0,y,0],bounds:{dimension}});
        assert.equal(y+plan.floor,h);
        assert.deepEqual([...plan.phases],["keep",path]);
    }
});

test("King retry checks every chunk of the throne room at every chunk alignment", () => {
    const { room, dimension } = fixture();
    const r = room(0,0,1);
    r.press();
    const probes = [];
    dimension.isChunkLoaded = point => { probes.push(point); return true; };
    r.press();
    // The 25 by 13 room extends three blocks behind the challenge lever.
    for (let x=0; x<16; x++) for (let z=0; z<16; z++) {
        const chunk = (u,v) => [(x+u)>>4,(z+v)>>4].join();
        const checked = new Set(probes.map(p => chunk(p.x,p.z)));
        for (let u=-12; u<=12; u++) for (let v=-3; v<=9; v++) {
            assert.ok(checked.has(chunk(u,v)));
        }
    }
});

test("matching coordinates keep separate vaults and legacy Overworld Kings", () => {
    const { room, dimension, world, mobs, reload } = fixture();
    const sites = [dimension, {...dimension,id:"minecraft:nether"}, {...dimension,id:"minecraft:the_end"}];
    const rooms = sites.map(site => room(0,0,1,site));
    for (const r of rooms) r.press();
    assert.equal(mobs.size,3);
    const [old,nether,end] = mobs.values();
    assert.equal(world.getDynamicProperty("sq:king_0_0_0"), old.id);
    old.setDynamicProperty("sq:throne", JSON.stringify({x:0,y:0,z:0,dx:0,dz:1}));
    reload().kingDied({deadEntity:old});
    assert.deepEqual(rooms.map(r=>r.locked()), [false,true,true]);
    nether.dimension = sites[2];
    reload().kingDied({deadEntity:nether});
    assert.deepEqual(rooms.map(r=>r.locked()), [false,true,true]);
    rooms[1].press();
    assert.deepEqual(rooms.map(r=>r.locked()), [false,false,true]);
    reload().kingDied({deadEntity:end});
    assert.ok(!rooms[2].locked());
});
