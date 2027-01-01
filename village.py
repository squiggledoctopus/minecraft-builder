"""Lantern Hollow. Local +Z runs from the town gate to the clock tower."""
from cottage import BEAM, LEAVES, LIGHT, stair
from structure_plan import Plan


class Town(Plan):
    def load(self, name, x, y, z):
        self.lines.append(f"structure load squiggle:{name} {self.point(x,y,z)}")

    def doors(self, x, y, z):
        self.air(x,y,z,x+1,y+1,z)
        self.load("door_right",x,y,z)
        self.load("door_left",x+1,y,z)

    def stock(self, x, y, z, item, count):
        self.put(x,y,z,"barrel")
        self.lines.append(f"replaceitem block {self.point(x,y,z)} slot.container 13 minecraft:{item} {count}")

    def lamp(self, x, z):
        self.put(x,0,z,"stone_bricks")
        self.box(x,1,z,x,3,z,"spruce_fence")
        self.put(x,4,z,"lantern")

    def tree(self, x, z, h):
        self.box(x,0,z,x,h,z,"oak_log")
        self.box(x-2,h-1,z-1,x+2,h,z+1,LEAVES)
        self.box(x-1,h-1,z-2,x+1,h,z+2,LEAVES)
        self.box(x-1,h+1,z-1,x+1,h+1,z+1,LEAVES)
        self.put(x,h+2,z,LEAVES)
        self.box(x-2,0,z,x-1,0,z,LEAVES)
        self.put(x+1,0,z,"poppy")
        self.put(x,0,z-1,"oxeye_daisy")

    def gable(self, x, z, r, back, base, tile):
        """Project the eaves two blocks past the end trusses."""
        for a in (x-r,x+r):
            self.box(a,base,z,a,base,back,"spruce_log")
        for dx in range(-r-1,r+2):
            a = x+dx
            y = base+r+1-abs(dx)
            self.box(a,y,z-2,a,y,back+2,tile)
            if dx:
                self.box(a,y+1,z-2,a,y+1,back+2,stair(int(dx>0),"dark_oak"))
            else:
                self.box(a,y+1,z-3,a,y+1,back+3,"spruce_log")
            for end,edge in ((z,z-2),(back,back+2)):
                if y>base:
                    self.box(a,base,end,a,y-1,end,"white_terracotta" if dx else "oak_log")
                self.put(a,y,edge,"spruce_planks")
                if dx:
                    self.put(a,y+1,edge,stair(int(dx>0)))
                if abs(dx)==r+1:
                    self.put(a,y,edge,"oak_log")
                    self.put(a,y-1,edge,LIGHT)
        for end in (z,back):
            self.box(x-r,base,end,x+r,base,end,BEAM)
            for dx in (-2,2):
                self.box(x+dx,base+1,end,x+dx,base+3,end,"glass")
            self.put(x,base+3,end,"ochre_froglight")
            # Tie beams and braces break up the plaster above the windows.
            self.box(x-r+2,base+4,end,x+r-2,base+4,end,BEAM)
            for sign in (-1,1):
                for i in range(3):
                    self.put(x+sign*(r-1-i),base+1+i,end,"spruce_log")
                self.put(x+sign*3,base+2,end,"oak_log")
        for end in (z-3,back+3):
            self.put(x,base+r+2,end,"oak_log")
            self.put(x,base+r+1,end,LIGHT)
            self.put(x,base+r+3,end,"spruce_fence")

    def frame(self, x, z, r, back, floor, h, plaster):
        """Perimeter only, leaving the full centre of the hall clear."""
        top = floor+h
        self.box(x-r,floor-1,z,x+r,floor-1,back,"oak_planks")
        for end in (z,back):
            self.box(x-r,floor,end,x+r,top-1,end,plaster)
            self.box(x-r,top-1,end,x+r,top-1,end,BEAM)
            for dx in (-r,-2,2,r):
                self.box(x+dx,floor,end,x+dx,top-1,end,"spruce_log")
            for a,b in ((x-r+1,x-3),(x+3,x+r-1)):
                self.box(a,floor+1,end,b,top-3,end,"glass")
                self.box(a,floor,end,b,floor,end,"stone_bricks")
        for a in (x-r,x+r):
            self.box(a,floor,z+1,a,top-1,back-1,plaster)
            outside = a+1 if a>x else a-1
            for c in range(z+2,back-2,5):
                self.box(a,floor+1,c,a,top-3,c+2,"glass")
                self.box(a,floor,c-1,a,top-1,c-1,"oak_log")
                if floor:
                    self.box(outside,floor,c,outside,floor,c+2,"spruce_planks")
                    self.load("pot_poppy",outside,floor+1,c)
                    self.load("pot_cornflower",outside,floor+1,c+2)
                    self.put(outside,top-2,c-1,stair(int(a>x),"spruce",True))
                elif not (a==31 and z==70):
                    self.box(outside,0,c,outside,0,c+2,LEAVES)
                    self.put(outside,top-2,c-1,"oak_log")
                    self.put(outside,top-3,c-1,LIGHT)
        for c in (z+3,back-3):
            self.box(x-r+1,top-1,c,x+r-1,top-1,c,BEAM)
            for a in (x-r+3,x+r-3):
                self.put(a,top-2,c,LIGHT)

    def chimney(self,x,z,h):
        self.box(x,0,z,x+1,h,z+1,"brick_block")
        self.box(x-1,h,z-1,x+2,h,z+2,"stone_bricks")
        self.put(x,h+1,z,"campfire")
        self.put(x,h+2,z,"stone_brick_slab")

    def canopy(self,x,z,width,depth,y,colour):
        for a in (x,x+width-1):
            for c in (z,z+depth-1):
                self.box(a,0,c,a,y-1,c,"spruce_fence")
        for i in range(width):
            self.box(x+i,y,z,x+i,y,z+depth-1,colour if i%2==0 else "white_wool")
            self.put(x+i,y-1,z,colour if i%2==0 else "white_wool")
        self.put(x+1,y-2,z,LIGHT)


def streets(p):
    for y in range(0,40,4):
        p.air(-43,y,3,43,y+3,90)
    p.box(-43,-2,3,43,-2,90,"stone")
    p.box(-43,-1,3,43,-1,90,"grass_block")
    # Broad bends enter the square a little off axis to reveal the fountain.
    for centre,start,end in ((0,3,21),(2,20,26),(4,25,36),(0,49,65),
                             (-7,58,77),(-10,74,84)):
        p.box(centre-4,-1,start,centre+4,-1,end,"andesite")
        p.box(centre-3,-1,start,centre+3,-1,end,"gravel")
    for a,b,c in ((-32,-2,9),(0,32,12),(-33,4,34),(0,34,37),
                  (-35,0,40),(-29,30,61),(0,28,64),(-32,-7,79)):
        p.box(a,-1,c-2,b,-1,c+2,"gravel")
    p.box(-16,-1,30,16,-1,56,"stone_bricks")
    p.box(-15,-1,31,15,-1,55,"andesite")
    for a in range(-12,13,6):
        p.box(a,-1,31,a,-1,55,"polished_andesite")
    for c in range(32,56,5):
        p.box(-15,-1,c,15,-1,c,"polished_andesite")
    for x,start,end in ((-24,9,33),(25,12,35),(-26,40,44),(27,37,62),(24,62,69)):
        p.box(x-2,-1,start,x+2,-1,end,"gravel")
    p.box(-3,-1,53,3,-1,60,"stone_bricks")
    for a,c in ((-6,5),(6,5),(-6,20),(9,23),(-9,33),(10,32),
                (-9,54),(9,54),(-15,65),(14,64),(-36,38),(36,36),
                (-36,68),(35,61),(-12,83),(12,83)):
        p.lamp(a,c)
    for i,(x,z) in enumerate(((-16,6),(17,6),(-39,13),(39,21),(-39,31),
                              (40,44),(-12,25),(13,28),(-39,55),(38,56),
                              (-38,77),(37,76),(-30,86),(-18,87),
                              (16,87),(31,86),(-4,86),(6,86))):
        p.tree(x,z,5+i%3)


def gateway(p):
    for side in (-1,1):
        x=side*7
        p.box(x-1,0,13,x+1,2,16,"stone_bricks")
        for z in (13,16):
            p.box(x,3,z,x,10,z,"oak_log")
            p.put(x,2,z,"chiseled_stone_bricks")
        p.box(x-1,10,12,x+1,10,17,"dark_oak_planks")
        p.box(x,11,13,x,13,16,"spruce_log")

        p.box(x,3,14,x,8,15,"cyan_wool")
        for i in range(3):
            a=side*(6-i)
            p.box(a,5+i,13,a,8,16,"spruce_planks")
            p.put(a,4+i,13,LIGHT)

    p.box(-7,8,13,7,9,16,"dark_oak_planks")
    for i in range(4):
        for z in (11+i,18-i):
            p.box(-9,9+i,z,9,9+i,z,"dark_prismarine")
    p.box(-9,13,14,9,13,15,"spruce_log")
    for side in (-1,1):
        p.box(7*side,10,13,7*side,14,13,"oak_log")
        p.put(7*side,15,13,"lantern")
        p.box(8*side,5,12,8*side,8,12,"red_wool")
        p.put(8*side,6,12,"gold_block")
    for z in (12,17):
        p.box(-2,8,z,2,10,z,"stripped_spruce_log")
        p.put(0,9,z,"ochre_froglight")
        p.put(0,7,z,LIGHT)


def market(p):
    # Octagonal stepped basin. The water curtain falls inside the stone lip.
    for dz,w in enumerate((2,3,4,4,4,4,4,3,2),-4):
        p.box(-w,0,43+dz,w,0,43+dz,"stone_bricks")
        if abs(dz)<4:
            p.box(1-w,0,43+dz,w-1,0,43+dz,"water")
    p.box(-1,0,42,1,1,44,"dark_prismarine")
    for x in (-2,2):
        for z in (41,45):
            p.put(x,-1,z,"sea_lantern")
    p.box(0,2,43,0,4,43,"chiseled_stone_bricks")
    p.box(-1,4,42,1,4,44,"prismarine_bricks")
    p.put(0,5,43,"water")
    for x,z in ((-3,40),(3,40),(-3,46),(3,46)):
        p.put(x,1,z,"lantern")
    for x,z,colour,goods in ((-15,34,"red","apple"),(10,38,"yellow","honey_bottle"),
                              (-15,48,"cyan","lapis_lazuli"),(10,50,"purple","amethyst_shard")):
        p.canopy(x,z,6,5,5,colour+"_wool")
        p.box(x+1,0,z+2,x+4,0,z+2,"spruce_planks")
        p.stock(x+1,0,z+2,goods,3)
        p.load("pot_poppy",x+4,1,z+2)
    for x in (-12,12):
        p.box(x,0,44,x,0,46,stair(int(x<0)))
        p.put(x,0,43,LEAVES)
        p.put(x,0,47,LEAVES)


def inn(p):
    # The upper gallery projects over the tavern porch.
    p.frame(-26,45,9,63,0,8,"stone_bricks")
    p.frame(-26,44,10,64,8,6,"white_terracotta")
    p.gable(-26,44,10,64,14,"deepslate_tiles")
    p.doors(-26,0,45)
    p.doors(-26,8,44)
    p.box(-34,7,41,-18,7,43,"spruce_planks")
    p.box(-34,8,41,-18,8,41,"spruce_fence")
    for a in (-34,-30,-22,-18):
        p.box(a,0,41,a,7,41,"oak_log")
        p.put(a,8,41,"spruce_log")
        p.put(a,9,41,"lantern")
    for a in (-34,-18):
        p.box(a,8,42,a,8,43,"spruce_fence")
    # Clear both the roof beam and the upstairs floor above the stair.
    p.air(-21,6,49,-19,7,56)
    for i in range(8):
        p.box(-21,i,49+i,-19,i,49+i,stair(2))
        if i:
            p.box(-21,i-1,49+i,-19,i-1,49+i,stair(3,"dark_oak",True))
    for a in (-22,-18):
        p.box(a,8,48,a,8,56,"spruce_fence")
    p.box(-21,8,48,-19,8,48,"spruce_fence")
    p.chimney(-31,60,24)
    p.box(-32,0,59,-29,3,61,"brick_block")
    p.box(-31,0,59,-30,2,60,"air")
    p.box(-31,0,60,-30,0,60,"campfire")
    p.box(-31,0,59,-30,0,59,"iron_bars")
    p.box(-32,2,59,-29,2,59,BEAM)
    for z in (51,56):
        p.box(-32,0,z,-28,0,z,'spruce_slab ["minecraft:vertical_half"="top"]')
        for x in (-32,-28):
            p.put(x,0,z,stair(int(x==-32),"dark_oak",True))
        for x in (-31,-29):
            p.put(x,0,z+2,stair(2))
        p.put(-30,1,z,"cake")
    p.box(-27,0,49,-25,0,59,"red_carpet")
    p.box(-26,0,49,-26,0,59,"orange_carpet")
    p.put(-26,6,52,"dark_oak_fence")
    for x in range(-28,-23):
        p.put(x,5,52,"spruce_fence")
        if x%2==0:
            p.put(x,4,52,LIGHT)
    p.box(-26,0,61,-20,0,61,"spruce_planks")
    p.stock(-23,0,61,"bread",5)
    p.put(-25,0,61,"smoker")
    # Oak braces under the overhanging gallery and a hanging inn sign.
    for a in (-34,-30,-22,-18):
        for dx in (-1,1):
            p.put(a+dx,6,41,stair(int(dx>0),"spruce",True))
    p.box(-22,6,38,-22,6,41,"spruce_log")
    p.box(-22,4,38,-22,5,39,"red_wool")
    p.put(-22,3,38,LIGHT)
    for x in (-34,-21):
        p.box(x,8,43,x+2,8,43,LEAVES)
    # Two suites off a wide gallery.
    p.box(-27,8,45,-27,12,63,"spruce_planks")
    p.box(-35,8,54,-28,12,54,"white_terracotta")
    for z in (49,58):
        p.air(-27,8,z,-27,11,z+2)
        p.load("beds_north",-34,8,z-2)
        p.stock(-34,8,z+2,"torch",6)
        p.box(-30,8,z,-29,8,z+2,"cyan_carpet")
        p.put(-28,8,z-1,"bookshelf")
        p.put(-28,9,z-1,"lantern")


def clock(p):
    # Three broad flights switch back around a pair of solid spines.
    p.box(-8,-2,61,8,17,78,"stone_bricks")
    p.air(-7,0,62,7,17,77)
    for x in (-8,8):
        for z in (61,78):
            p.box(x-1,0,z-1,x+1,3,z+1,"mossy_stone_bricks")
            p.box(x,4,z,x,20,z,"chiseled_stone_bricks")
            p.put(x,21,z,"lantern")
        for z in (64,70,74):
            p.box(x,2,z,x,15,z+1,"glass")
    for x in (-5,4):
        for z in (61,78):
            p.box(x,2,z,x+1,15,z,"glass")
            for y in (5,11,16):
                p.box(x,y,z,x+1,y,z,"spruce_planks")
    p.air(-2,0,61,2,5,61)
    p.box(-3,6,60,3,6,60,BEAM)
    for x in (-3,3):
        p.box(x,0,60,x,5,60,"spruce_log")
    for z in (60,79):
        for y in (7,13,17):
            p.box(-8,y,z,8,y,z,BEAM)
            for x in (-3,3):
                p.put(x,y-1,z,LIGHT)
    for x in (-2,2):
        p.box(x,0,67,x,17,72,"spruce_planks")
        for z in (67,72):
            p.box(x,0,z,x,17,z,"oak_log")
    for start,y,forward in ((-5,0,True),(-1,6,False),(3,12,True)):
        for i in range(6):
            z = 67+i if forward else 72-i
            p.box(start,y+i,z,start+2,y+i,z,stair(2 if forward else 3))
    # Full floor landings, with rails only around the descending stairwell.
    for y,x,z in ((5,-5,73),(11,-1,62)):
        p.box(-7,y,z,7,y,z+4,"oak_planks")
        edge = 73 if z==73 else 66
        for a,b in ((-7,x-1),(x+7,7)):
            if a<=b:
                p.box(a,y+1,edge,b,y+1,edge,"spruce_fence")
        for a in (-6,6):
            p.put(a,y+1,z+2,"lantern")
    for x,top in ((-6,6),(6,18)):
        p.box(x,0,67,x,top-1,72,"stone_bricks")
    for x in (-8,8):
        for y in (4,10,16):
            p.put(x, y, 65, "ochre_froglight")
            p.put(x,y,75,"ochre_froglight")
    p.box(-10,17,59,10,17,80,"spruce_planks")
    p.air(3,17,67,5,17,71)
    p.box(3,17,72,5,17,72,stair(2))
    for x in (2,6):
        p.box(x,18,66,x,18,72,"spruce_fence")
    p.box(3,18,66,5,18,66,"spruce_fence")
    for x in (-10,10):
        p.box(x,18,59,x,18,80,"spruce_fence")
    for z in (59,80):
        p.box(-10,18,z,10,18,z,"spruce_fence")
    for x in (-7,7):
        for z in (62,77):
            p.box(x,18,z,x,28,z,"oak_log")
            p.box(x-1,18,z-1,x+1,18,z+1,"stone_bricks")
            p.put(x,19,z-1,"lantern")
    # Corbels anchor the balcony. The narrower top stage leaves a clear sightline.
    for side in (-1,1):
        for z in (63,69,76):
            p.box(9*side,14,z,9*side,16,z,"spruce_log")
            p.put(10*side,16,z,stair(int(side>0),"dark_oak",True))
        for x in (4*side,7*side):
            p.box(x,14,60,x,16,60,"spruce_log")
            p.put(x,16,59,stair(2,"dark_oak",True))
        p.box(side*6,7,60,side*6,12,60,"cyan_wool")
        p.put(side*6,8,60,"gold_block")
    for z in (62,77):
        p.box(-7,23,z,7,23,z,BEAM)
        for x in (-6,6):
            p.put(x,22,z,stair(int(x>0),"spruce",True))
        for x in (-4,4):
            p.put(x,22,z,LIGHT)
    # Four illuminated clock faces.
    p.box(-8,24,61,8,32,78,"dark_oak_planks")
    for i,w in enumerate((1,2,3,3,3,2,1)):
        for z in (60,79):
            p.box(-w,25+i,z,w,25+i,z,"ochre_froglight")
        for x in (-9,9):
            p.box(x,25+i,69-w,x,25+i,69+w,"ochre_froglight")
    # Nine o’clock from outside each wall.
    for z,start in ((60,1),(79,-2)):
        p.box(0,28,z,0,30,z,"black_concrete")
        p.box(start,28,z,start+1,28,z,"black_concrete")
    for x,start in ((-9,67),(9,70)):
        p.box(x,28,69,x,30,69,"black_concrete")
        p.box(x,28,start,x,28,start+1,"black_concrete")
    for i,r in enumerate((10,8,6,4,3,2,1)):
        p.box(-r,32+i,69-r,r,32+i,70+r,"dark_prismarine" if i%2==0 else "warped_planks")
    p.put(0,39,69,"gold_block")


def farm(p):
    p.frame(-24,14,7,27,0,6,"white_terracotta")
    p.gable(-24,14,7,27,6,"spruce_planks")
    p.doors(-24,0,14)
    p.doors(-24,0,27)
    p.load("beds_north",-30,0,16)
    p.box(-30,0,24,-26,0,24,"oak_planks")
    p.put(-29,0,24,"crafting_table")
    p.stock(-27,0,24,"carrot",5)
    p.put(-18,0,23,"composter")
    p.put(-18,0,17,"loom")
    p.box(-22,0,20,-21,0,22,"green_carpet")
    p.box(-18,0,18,-18,0,20,stair(0))
    p.box(-30,0,29,-27,1,30,"hay_block")
    p.canopy(-31,11,6,3,5,"green_wool")
    p.stock(-29,0,12,"wheat_seeds",8)
    p.put(-28,0,12,"composter")
    # Orchard trail and irrigated allotments behind the inn.
    p.box(-16,-1,28,-12,-1,80,"gravel")
    p.box(-33,-1,69,-12,-1,73,"gravel")
    for x in (-31,-22):
        for z in (69,75):
            p.box(x-1,-1,z-1,x+5,-1,z+4,"spruce_planks")
            p.box(x,-1,z,x+4,-1,z+3,'farmland ["moisturized_amount"=7]')
            p.box(x+2,-1,z,x+2,-1,z+3,"water")
            p.put(x+2,0,z-1,"lantern")
            p.put(x+2,0,z+4,"lantern")
    p.put(-25,0,71,"composter")


def forge(p):
    # Open-sided smithy with a stone furnace wall and a covered work yard.
    p.box(17,-2,17,33,-1,31,"stone_bricks")
    for x in (17,33):
        for z in (17,24,31):
            p.box(x,0,z,x,1,z,"chiseled_stone_bricks")
            p.box(x,2,z,x,7,z,"spruce_log")
        p.box(x,7,17,x,7,31,"spruce_planks")
    for z in (17,31):
        p.box(17,7,z,33,7,z,BEAM)
        for x in (20,30):
            p.put(x,6,z,LIGHT)
    p.gable(25,17,8,31,8,"blackstone")
    p.box(32,0,18,33,6,30,"stone_bricks")
    for z in (20,26):
        p.chimney(31,z,16)
        p.box(30,0,z-1,30,3,z+2,"brick_block")
        p.box(30,0,z,30,1,z+1,"air")
        p.box(30,0,z,30,0,z+1,"campfire")
        p.box(29,0,z,29,1,z+1,"iron_bars")
        p.put(29,0,z-1,"blast_furnace")
        p.put(26,0,z,"smithing_table")
        p.put(26,0,z+1,"anvil")
    p.box(18,0,21,19,0,25,"spruce_planks")
    p.put(18,0,22,"grindstone")
    p.put(19,0,24,"cauldron")
    p.stock(19,0,21,"iron_ingot",3)
    # Street-facing hoist and an iron-bound coal bin.
    p.box(17,5,22,17,5,26,"spruce_log")
    p.box(15,5,24,17,5,24,BEAM)
    p.box(15,3,24,15,4,24,"iron_bars")
    p.put(15,2,24,LIGHT)
    p.box(21,0,29,23,0,30,"coal_block")
    p.box(21,0,28,23,0,28,"iron_bars")
    p.box(24,7,18,24,7,30,"spruce_log")
    for z in (21,27):
        p.put(24,6,z,LIGHT)


def bakery(p):
    p.frame(27,43,7,55,0,6,"yellow_terracotta")
    p.gable(27,43,7,55,6,"brick_block")
    p.canopy(21,39,13,4,5,"red_wool")
    p.doors(27,0,43)
    p.doors(27,0,55)
    p.chimney(32,51,15)
    p.box(31,0,46,31,0,53,"oak_planks")
    for z in (47,50,52):
        p.put(31,0,z,'smoker ["minecraft:cardinal_direction"="west"]')
    p.box(22,0,47,24,0,47,"spruce_planks")
    p.box(22,0,48,22,0,51,"spruce_planks")
    p.put(23,1,47,"cake")
    p.stock(22,0,50,"cookie",8)
    p.put(22,1,49,"cake")
    for x in (23,31):
        p.box(x,0,41,x+1,0,41,"spruce_planks")
        p.put(x,1,41,"cake")
    p.box(24,0,52,25,0,52,stair(2))


def lodge(p):
    # Bookseller's house with a planted veranda and an attached glass reading room.
    p.frame(24,70,7,83,0,7,"white_terracotta")
    p.gable(24,70,7,83,7,"dark_prismarine")
    p.doors(24,0,70)
    p.box(16,-1,67,32,-1,69,"spruce_planks")
    p.box(16,5,67,32,5,69,"dark_oak_planks")
    for a in (16,21,28,32):
        p.box(a,0,67,a,4,67,"oak_log")
        p.put(a+1 if a<32 else 31,4,68,LIGHT)
    for x in (18,29):
        p.box(x,0,67,x+1,0,67,LEAVES)
        p.load("beds_north",x,0,80)
    p.box(18,0,73,18,3,77,"bookshelf")
    p.box(22,0,74,26,0,78,"cyan_carpet")
    p.put(20,0,75,"lectern")
    p.stock(20,0,81,"book",5)
    p.box(31,0,73,39,5,80,"glass")
    p.air(31,0,74,38,4,79)
    p.box(31,-1,73,39,-1,80,"oak_planks")
    for x in (31,35,39):
        for z in (73,80):
            p.box(x,0,z,x,5,z,"oak_log")
    p.box(38,0,75,38,0,78,stair(0))
    p.put(36,5,76,"oak_log")
    p.put(36,4,76,LIGHT)
    p.put(36,0,78,"spruce_planks")
    p.load("pot_cornflower",36,1,78)


def plans():
    town = Town()
    for build in (streets,gateway,market,inn,clock,farm,forge,bakery,lodge):
        build(town)
    plant = Town()
    for x in (-31,-22):
        for z in (69,75):
            for dx in (0,3):
                plant.box(x+dx,0,z,x+dx+1,0,z+3,"wheat" if x==-31 else "carrots")
    return {
        "raise": (town.lines, [(0,39,69,"gold_block"),(-26,7,42,"spruce_planks"),
                               (25,-1,25,"stone_bricks"),(31,0,47,"smoker"),
                               (36,5,76,"oak_log"),(0,2,43,"chiseled_stone_bricks")]),
        "plant": (plant.lines, [(-31,0,69,"wheat"),(-18,0,78,"carrots")])
    }
