import assert from "node:assert/strict";
import { test } from "node:test";
import { generateMaze, passages, shrineCell, validateMaze } from "../squiggle-builds/scripts/labyrinth.js";

test("1,024 reproducible layouts, each realm connected with any combination of shortcuts", () => {
    const variants = new Set();
    let moderate = 0, faster = 0;
    for (let seed = 0; seed < 1024; seed++) {
        const layout = generateMaze(seed);
        assert.deepEqual(layout, generateMaze(seed));
        variants.add(JSON.stringify(layout));
        assert.equal(passages(layout).length, 152);
        for (const [index,links] of layout.entries()) {
            let baseline;
            assert.equal(links.length, 38);
            for (let mask = 0; mask < 4; mask++) {
                const neighbors = Array.from({ length: 36 }, () => []);
                const edges = links.slice();
                if (mask & 1) edges.push([8,14]);
                if (mask & 2) edges.push([21,27]);
                for (const [a,b] of edges) {
                    assert.equal(Math.abs(a%6-b%6)+Math.abs((a/6|0)-(b/6|0)), 1);
                    neighbors[a].push(b);
                    neighbors[b].push(a);
                }
                const seen = new Set([0]);
                const steps = [0];
                for (const v of seen) for (const n of neighbors[v]) {
                    if (!seen.has(n)) steps[n] = steps[v]+1;
                    seen.add(n);
                }
                const walk = steps[shrineCell(seed,index)];
                if (!mask) {
                    baseline = walk;
                    if (walk >= 10 && walk <= 18) moderate++;
                } else if (mask === 3 && walk < baseline) {
                    faster++;
                }
                assert.equal(seen.size, 36);
                if (!mask) {
                    assert.ok(neighbors.some(ns => ns.length === 1));
                    assert.ok(neighbors.some(ns => ns.length >= 3));
                    assert.ok(!neighbors[8].includes(14) && !neighbors[21].includes(27));
                }
            }
        }
    }
    assert.equal(variants.size, 1024);
    // Guard the overall balance without requiring every garden to play alike.
    assert.ok(moderate > 0.85*4096);
    assert.ok(faster > 0.4*4096);
});

test("reject malformed or disconnected graphs even with the correct edge count", () => {
    const layout = generateMaze(42);
    assert.throws(() => validateMaze(layout.slice(1)));
    for (const edge of [[0,35], [8,14], layout[0][1]]) {
        const copy = structuredClone(layout);
        copy[0][0] = edge;
        assert.throws(() => validateMaze(copy));
    }
    const isolated = layout[0].filter(([a]) => a !== 0);
    for (let i=1; isolated.length<38; i++) {
        if (i%6 !== 5 && !isolated.some(([u,v]) => u===i && v===i+1)) isolated.push([i,i+1]);
    }
    assert.throws(() => validateMaze([isolated,...layout.slice(1)]), /Disconnected/);
});
