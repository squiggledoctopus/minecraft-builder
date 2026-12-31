"""Shared Bedrock curve, slope and brake states."""


def rails(p, route):
    # Ordinary curves between powered runs. The last six rails are brakes.
    east,west,south,north = (1,0),(-1,0),(0,1),(0,-1)
    bends = [set(pair) for pair in [(south,east),(south,west),(north,west),(north,east)]]
    for i,(x,y,z) in enumerate(route):
        neighbours = route[max(0,i-1):i+2]
        ends = {(a-x,c-z) for a,b,c in neighbours if (a,c)!=(x,z)}
        direction = int(east in ends or west in ends)
        if ends in bends:
            direction = 6+bends.index(ends)
        for a,b,c in neighbours:
            if b>y:
                direction = 2+[east,west,north,south].index((a-x,c-z))
        rail = "rail" if direction>=6 or i==len(route)-7 else "golden_rail"
        p.put(x,y,z,f'{rail} ["rail_direction"={direction}]')
