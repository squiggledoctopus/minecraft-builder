"""Decode the shipped rail states independently of the generator."""


from itertools import product


def check_rails(self, route, w, selected, dx, dz, bed):
    # Decode the shipped states in world coordinates independently of rotate_state.
    rails = {}
    for line in selected:
        if 'rail_direction' in line:
            pos = tuple(int(s[1:] or 0) for s in line.split()[1:4])
            end = tuple(int(s[1:] or 0) for s in line.split()[4:7]) if line.startswith("fill ") else pos
            for point in product(*(range(a,b+1) for a,b in zip(pos,end))):
                self.assertNotIn(point,rails)
                rails[point] = int(line.split('=')[-1][0])
    self.assertEqual(len(route),len(rails))
    east,west,south,north = (1,0),(-1,0),(0,1),(0,-1)
    ends = [(north,south),(west,east),(west,east),(west,east),(north,south),
            (north,south),(south,east),(south,west),(north,west),(north,east)]
    for i,(x,y,z) in enumerate(route):
        code = rails[x*dz+z*dx,y,z*dz-x*dx]
        for a,b,c in route[max(0,i-1):i+2]:
            if (a,b,c)==(x,y,z):
                continue
            delta = ((a-x)*dz+(c-z)*dx,(c-z)*dz-(a-x)*dx)
            self.assertIn(delta,ends[code],(i,code))
            if b>y:
                self.assertEqual(b,y+1)
                self.assertEqual(code,2+[east,west,north,south].index(delta))
        for h in range(1,4):
            self.assertEqual(w[x,y+h,z],"air")
        kind = "rail" if code>=6 or i==len(route)-7 else "golden_rail"
        self.assertEqual(w[x,y,z],kind)
        self.assertEqual(w[x,y-1,z],"redstone_block" if i<len(route)-7 and i%5==0 else bed)
