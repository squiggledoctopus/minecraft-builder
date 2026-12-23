// Cell 0 touches the sanctuary. Cells run outwards on a mirrored 5-block grid.
// Reserve two horizontal walls for solar shortcuts, never for the spanning tree.
export const realms = [
    { x: -1, z: -1, name: "Overgrowth", gem: "emerald_block", indicator: -6 },
    { x: 1, z: -1, name: "Shadows", gem: "amethyst_block", indicator: -3 },
    { x: -1, z: 1, name: "Flooded Ruins", gem: "diamond_block", indicator: 3 },
    { x: 1, z: 1, name: "Sun Temple", gem: "gold_block", indicator: 6 }
];

// Keep the gate and the wall on either side free of permanent crossings.
// A closed shortcut must require a detour beyond the neighbouring cells.
const reserved = new Set([7, 8, 9, 20, 21, 22]);
const edges = [];
for (let i = 0; i < 36; i++) {
    if (i%6 < 5) edges.push([i, i+1]);
    if (i < 30 && !reserved.has(i)) edges.push([i, i+6]);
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
        // Both gates raised is the least connected state. Any subset of
        // lowered gates (including asynchronous transitions) only adds edges.
        if (distances(network(links), 0).filter(Number.isFinite).length !== 36) {
            throw Error("Disconnected realm");
        }
    }
}

// Match the four finish templates in maze.py. Two shrines move in by two cells.
export function shrineCell(seed, index) {
    return (seed + index)%4 < 2 ? 26 : 28;
}

function gardenRoutes(random, target) {
    // Prefer a moderate walk.
    // Three tries bound the work and every candidate is playable.
    let best, lowest = Infinity;
    for (let i = 0; i < 3; i++) {
        const links = grow(random);
        const graph = network(links);
        const walk = distances(graph, 0)[target];
        const score = Math.abs(walk - 13);
        if (score < lowest) {
            best = links;
            lowest = score;
        }
        if (!score) break;
    }
    return best;
}

export function generateMaze(seed) {
    let n = seed >>> 0;
    const random = () => {
        n = (Math.imul(n, 1664525) + 1013904223) >>> 0;
        return n / 4294967296;
    };
    const layout = realms.map((_, i) => gardenRoutes(random, shrineCell(seed, i)));
    validateMaze(layout);
    return layout;
}

// Every cut crosses one wall and stops short of its two corner pillars.
export function passages(layout) {
    return layout.flatMap((links, i) => {
        const { x, z } = realms[i];
        return links.map(([a,b]) => {
            const u = 10 + a%6*5, v = 10 + Math.floor(a/6)*5;
            // Stagger openings to break long sightlines. Keep both dry
            // banks at canal crossings, including beside the stepping stones.
            const offset = (a + Math.floor(a/6)) % 2;
            if (b === a+1) {
                return [[x*(u+4), 0, 43+z*(v+offset)], [x*(u+4), 3, 43+z*(v+offset+2)]];
            }
            const canal = i === 2 && a%6 === 5;
            const start = canal ? u : u+offset;
            return [[x*start, 0, 43+z*(v+4)], [x*(canal ? u+3 : start+2), 3, 43+z*(v+4)]];
        });
    });
}

// Each socket is one cell corner in the Python template. Prefer the
// longest permanent route, so the bonus follows the generated topology.
export function caches(links) {
    const distance = distances(network(links), 0);
    return [22,31,4].sort((a,b) => distance[b]-distance[a]).map(cell =>
        [10+5*(cell%6), 11+5*Math.floor(cell/6)]);
}
