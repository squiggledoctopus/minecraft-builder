// Cell 0 touches the sanctuary. Cells run outwards on a mirrored 5-block grid.
// Reserve two horizontal walls for solar shortcuts, never for the spanning tree.
export const realms = [
    { x: -1, z: -1, name: "Overgrowth", gem: "emerald_block", indicator: -6 },
    { x: 1, z: -1, name: "Shadows", gem: "amethyst_block", indicator: -3 },
    { x: -1, z: 1, name: "Flooded Ruins", gem: "diamond_block", indicator: 3 },
    { x: 1, z: 1, name: "Sun Temple", gem: "gold_block", indicator: 6 }
];

const edges = [];
for (let i = 0; i < 36; i++) {
    if (i%6 < 5) edges.push([i, i+1]);
    if (i < 30 && i !== 8 && i !== 21) edges.push([i, i+6]);
}

function network(links) {
    const graph = Array.from({ length: 36 }, () => []);
    for (const [a,b] of links) {
        graph[a].push(b);
        graph[b].push(a);
    }
    return graph;
}

function distances(graph, start) {
    const queue = [start], distance = [];
    distance[start] = 0;
    for (const a of queue) {
        for (const b of graph[a]) {
            if (distance[b] !== undefined) continue;
            distance[b] = distance[a]+1;
            queue.push(b);
        }
    }
    return distance;
}

function grow(random) {
    const neighbors = network(edges);
    const stack = [0], seen = new Set(stack), links = [];
    while (stack.length) {
        const a = stack[stack.length-1];
        const choices = neighbors[a].filter(b => !seen.has(b));
        if (!choices.length) {
            stack.pop();
            continue;
        }
        const b = choices[Math.floor(random()*choices.length)];
        links.push([Math.min(a,b), Math.max(a,b)]);
        stack.push(b);
        seen.add(b);
    }
    // Add loops without consuming the remaining dead ends.
    const extra = edges.filter(([a,b]) => !links.some(([u,v]) => u === a && v === b));
    for (let i = 0; i < 3; i++) {
        const graph = network(links);
        const candidates = extra.filter(([a,b]) => graph[a].length > 1 && graph[b].length > 1);
        const pool = candidates.length ? candidates : extra;
        const edge = pool[Math.floor(random()*pool.length)];
        extra.splice(extra.indexOf(edge), 1);
        links.push(edge);
    }
    return links;
}

export function validateMaze(layout) {
    if (layout.length !== 4) throw Error("Missing realm");
    for (const links of layout) {
        if (links.length !== 38 || new Set(links.map(pair => pair.join())).size !== 38 ||
            links.some(([a,b]) => !edges.some(([u,v]) => u === a && v === b))) {
            throw Error("Invalid passage");
        }
        // Both doors shut is the least connected state. Any subset of
        // open doors (including asynchronous transitions) only adds edges.
        if (distances(network(links), 0).filter(Number.isFinite).length !== 36) {
            throw Error("Disconnected realm");
        }
    }
}

export function generateMaze(seed) {
    let n = seed >>> 0;
    const random = () => {
        n = (Math.imul(n, 1664525) + 1013904223) >>> 0;
        return n / 4294967296;
    };
    const layout = realms.map(() => grow(random));
    validateMaze(layout);
    return layout;
}

// Every cut crosses one wall and stops short of its two corner pillars.
export function passages(layout) {
    return layout.flatMap((links, i) => {
        const { x, z } = realms[i];
        return links.map(([a,b]) => {
            const u = 10 + a%6*5, v = 10 + Math.floor(a/6)*5;
            return b === a+1
                ? [[x*(u+4), 0, 43+z*v], [x*(u+4), 4, 43+z*(v+3)]]
                : [[x*u, 0, 43+z*(v+4)], [x*(u+3), 4, 43+z*(v+4)]];
        });
    });
}

// Each socket is one cell corner in the Python template. Prefer the
// longest permanent route, so the bonus follows the generated topology.
export function caches(links) {
    const distance = distances(network(links), 0);
    return [23,31,4].sort((a,b) => distance[b]-distance[a]).map(cell =>
        [10+5*(cell%6), 11+5*Math.floor(cell/6)]);
}
