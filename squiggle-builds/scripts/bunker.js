// Only the entrance length changes near the world floor. Keep the
// bottommost layer intact and fit all eleven layers below the ceiling.
function plan({ origin, bounds: { dimension } }) {
    const { min, max } = dimension.heightRange;
    const floor = Math.min(max - 11, Math.max(min + 1, origin[1] - 8));
    const rise = Math.min(7, Math.max(0, origin[1] - floor - 1));
    return { floor: floor - origin[1], phases: ["base", "entry" + rise, "plant"] };
}

// Check all rows after the planting function has had time for block updates.
function verifyFarm(at, { floor }) {
    for (const x of [7, 8, 10]) {
        const crop = x === 10 ? "minecraft:carrots" : "minecraft:wheat";
        for (let z = 24; z <= 29; z++) {
            if (at(x, floor+2, z)?.typeId !== crop) {
                throw new Error("Crop placement failed");
            }
        }
    }
}

export const bunker = {
    verify: verifyFarm,
    name: "bunker", side: [-18, 18], forward: [1, 40], height: [0, 10], plan,
    hint: "Pull the lever on the gold doorframe. The lamp lights when the door opens."
};
