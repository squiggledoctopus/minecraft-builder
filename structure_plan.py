"""Floor-relative placement commands shared by generated builds."""


class Plan:
    def __init__(self):
        self.lines = []

    @staticmethod
    def point(x, y, z):
        return f"~{x} ~{y} ~{z}"

    def box(self, x, y, z, a, b, c, block):
        assert x <= a and y <= b and z <= c
        assert (a-x+1)*(b-y+1)*(c-z+1) <= 32768
        self.lines.append(f"fill {self.point(x,y,z)} {self.point(a,b,c)} minecraft:{block}")

    def put(self, x, y, z, block):
        self.lines.append(f"setblock {self.point(x,y,z)} minecraft:{block}")

    def air(self, *bounds):
        self.box(*bounds, "air")
