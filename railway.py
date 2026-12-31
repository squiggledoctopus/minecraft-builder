"""Shared Bedrock curve, slope and brake states."""


def rails(p, route, *, compact=False):
    spans = []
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
        state = f'{rail} ["rail_direction"={direction}]'
        if compact and direction < 2 and spans and spans[-1][2] == state:
            spans[-1][1] = (x,y,z)
        else:
            spans.append([(x,y,z),(x,y,z),state])
    for first,last,state in spans:
        if first == last:
            p.put(*first,state)
        else:
            p.box(*map(min,first,last),*map(max,first,last),state)


def foundation(p, route, material):
    # Powered rails relay power along each straight. Group level spans to
    # keep the four rotations inside the public function command budget.
    start = 0
    for i,(x,y,z) in enumerate(route):
        a,b,c = route[start]
        if i+1==len(route) or route[i+1][1]!=y or (route[i+1][0]!=a and route[i+1][2]!=c):
            p.box(min(a,x),b-1,min(c,z),max(a,x),y-1,max(c,z),material)
            start = i+1
