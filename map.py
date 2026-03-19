import pygame as pg
import numpy as np
import os
pg.display.init()
pg.font.init()
pg.base.init()
main_dir = main_dir = os.path.split(os.path.abspath(__file__))[0]
img_dir = os.path.join(main_dir, "img")
icon = pg.image.load(os.path.join(img_dir, "icon.png"))
pointer = pg.image.load(os.path.join(img_dir, "pointer.png"))
###############################################################################
class screen():
    size = (640, 480)
    sizeWindowed = (640, 480)
    sizeFullscreen = (1200, 800)
    aspectRatio = "16:9"
    isWiderThanTall = True
    aspectRatioValues = {
        "16:9":16/9,
        "4:3":4/3,
    }
    WINDOWED = 0
    FULLSCREEN = 1
    mode = 0
    mousePos = (0, 0)
    flags = pg.RESIZABLE
    surface = pg.display.get_surface()

    def setup() -> None:
        pg.display.set_caption("SLIDESWIPE")
        pg.display.set_icon(icon)
        pg.mouse.set_visible(False)
        available = pg.display.get_desktop_sizes()[0]
        potential = np.array(pg.display.list_modes())
        potential = potential[np.argsort(potential[:, 1])]
        best = potential[potential[:, 1].searchsorted(available[1])]
        screen.sizeWindowed = potential[0]
        screen.sizeFullscreen = best
        screen.size = screen.sizeWindowed
        screen.mode = screen.WINDOWED
    
    def handle_resize(e:pg.event) -> None:
        screen.size = e.w, e.h
        if screen.mode == screen.WINDOWED:
            screen.sizeWindowed = screen.size
        canvas.setup()
        canvas.layout()
    
    def toggle_fullscreen():
        screen.mode = not screen.mode
        if(screen.mode == screen.FULLSCREEN):
            screen.flags = pg.NOFRAME | pg.FULLSCREEN
            screen.size = screen.sizeFullscreen
        else:
            screen.flags = pg.RESIZABLE
            screen.size = screen.sizeWindowed
        canvas.setup()
        canvas.layout()

    def handle_key(e:pg.event):
        if e.key == pg.K_F11:
            screen.toggle_fullscreen()
        if e.key == pg.K_ESCAPE:
            logic.running = False
    
    def handle_mouse(e:pg.event):
        screen.mousePos = e.pos

class logic():
    clock = pg.time.Clock()
    running = True

class world():
    class grid():
        width = 16
        height = 16
        data = []
    
    class noise():
        def __init__(self, size, tilePerRow, samplesPerTile):
            def cubic(w) -> float: return (3 - 2*w ) * w * w
            def cubicD(w) -> float: return 6*w*(1-w)
            def derivModifier(w) -> float: return 1/(1+8*w)
            self.size = size
            self.data = pg.Surface(size)
            self.gradientVectors = np.random.uniform(0.0, np.pi*2,(tilePerRow+1,tilePerRow+1))
            self.data.fill('black')
            tileWidth = int(world.img.size[0] / tilePerRow)
            sampleWidth = int(tileWidth / int(samplesPerTile**0.5))
            samplesPerRow = int(samplesPerTile**0.5)
            productMax = (0.71*sampleWidth)*(0.71*sampleWidth)#productMax = (size[0]//samplesPerRow)*2
            derivMax = 2.1213*tileWidth
            for y in range(tilePerRow):
                for x in range(tilePerRow):
                    corner1Angle = self.gradientVectors[y, x]
                    corner2Angle = self.gradientVectors[y, x+1]
                    corner3Angle = self.gradientVectors[y+1, x+1]
                    corner4Angle = self.gradientVectors[y+1, x]
                    corner1Angle = pg.Vector2(np.cos(corner1Angle), np.sin(corner1Angle))
                    corner2Angle = pg.Vector2(np.cos(corner2Angle), np.sin(corner2Angle))
                    corner3Angle = pg.Vector2(np.cos(corner3Angle), np.sin(corner3Angle))
                    corner4Angle = pg.Vector2(np.cos(corner4Angle), np.sin(corner4Angle))
                    corner1Position = pg.Vector2((x*tileWidth, y*tileWidth))
                    corner2Position = pg.Vector2(((x+1)*tileWidth, y*tileWidth))
                    corner3Position = pg.Vector2(((x+1)*tileWidth, (y+1)*tileWidth))
                    corner4Position = pg.Vector2((x*tileWidth, (y+1)*tileWidth))
                    for s in range(samplesPerTile):
                        point = corner1Position + pg.Vector2(sampleWidth>>1, sampleWidth>>1) + pg.Vector2((s%samplesPerRow, int(s/samplesPerRow)))*sampleWidth
                        corner1Product = corner1Angle.dot(-(point - corner1Position))
                        corner2Product = corner2Angle.dot(-(point - corner2Position))
                        corner3Product = corner3Angle.dot(-(point - corner3Position))
                        corner4Product = corner4Angle.dot(-(point - corner4Position))
                        u = max(0.0, min(1.0, ((point - corner1Position) / tileWidth).x))
                        v = max(0.0, min(1.0, ((point - corner1Position) / tileWidth).y))
                        du = ((corner1Product-corner2Product+corner3Product-corner4Product)*(cubic(v)) + (corner2Product-corner1Product))*cubicD(u)
                        dv = ((corner1Product-corner2Product+corner3Product-corner4Product)*(cubic(u)) + (corner4Product-corner1Product))*cubicD(v)
                        u = cubic(u)
                        v = cubic(v)
                        finalValue = pg.math.lerp(pg.math.lerp(corner1Product, corner2Product, u), pg.math.lerp(corner4Product, corner3Product, u), v)
                        finalValueDeriv = derivModifier((pg.Vector2(du, dv) / derivMax).length())
                        finalValue = int(((finalValue + productMax)/(productMax*2))*finalValueDeriv*255)
                        finalValue = max(0, min(255, finalValue))
                        pg.draw.rect(self.data, pg.Color(finalValue, finalValue, finalValue), (point.x-(sampleWidth>>1), point.y-(sampleWidth>>1), sampleWidth, sampleWidth))
            world.img.noiseMaps.append(self)

    class img():
        size = (512,512)
        noiseMaps = []
        data = None
        rect = None
        
        def generate_noise_texture(tilePerRow, samplesPerTile):
            world.noise(world.img.size, tilePerRow, samplesPerTile)
        
    def setup(sizeGrid:tuple=(16,16), sizeImg:tuple=(512,512)) -> None:
        world.grid.width, world.grid.height = sizeGrid
        world.grid.data = np.zeros(sizeGrid)
        world.img.size = sizeImg
        world.img.data = pg.Surface(sizeImg)
        world.img.rect = world.img.data.get_rect()
        #return world.img.data

class canvas():
    consoleFont = pg.font.SysFont('Arial', 20)
    cxt = None
    rect = None
    children = []
    borderSize = 0
    crossAxisSize = 0

    def setup():
        canvas.cxt = pg.display.set_mode(screen.size, screen.flags)
        canvas.rect = canvas.cxt.get_rect()
        canvas.fit_screen()

    def fit_screen() -> None:
        aspectRatioRaw = canvas.rect.width/canvas.rect.height
        if screen.aspectRatioValues[screen.aspectRatio] < aspectRatioRaw:   # 16/9 > 15/9 more wide than tall
            screen.isWiderThanTall = True
            widthRaw = canvas.rect.width
            widthTarget = int(canvas.rect.height*(screen.aspectRatioValues[screen.aspectRatio]))
            canvas.borderSize = int((widthRaw - widthTarget)/2)
            canvas.crossAxisSize = widthRaw
            canvas.rect.left = canvas.borderSize
            canvas.rect.width = widthTarget
        else:                                                               # 4/3 > 16/9 more tall than wide
            screen.isWiderThanTall = False
            heightRaw = canvas.rect.height
            heightTarget = int(canvas.rect.width/(screen.aspectRatioValues[screen.aspectRatio]))
            canvas.borderSize = int((heightRaw - heightTarget)/2)
            canvas.crossAxisSize = heightRaw
            canvas.rect.top = canvas.borderSize
            canvas.rect.height = heightTarget

    def draw():
        canvas.cxt.fill("grey")
        stack = canvas.children[:]
        while len(stack):
            thing = stack.pop()
            thing.update()
            stack += thing.draw()
        if screen.isWiderThanTall:
            pg.draw.rect(canvas.cxt, "black", ((0,0),(canvas.borderSize, canvas.rect.height)))
            pg.draw.rect(canvas.cxt, "black", ((canvas.rect.width+canvas.borderSize,0),(canvas.borderSize+1, canvas.rect.height)))
        else:
            pg.draw.rect(canvas.cxt, "black", ((0,0),(canvas.rect.width, canvas.borderSize)))
            pg.draw.rect(canvas.cxt, "black", ((0, canvas.rect.height+canvas.borderSize),(canvas.rect.width, canvas.borderSize+1)))
        canvas.cxt.blit(pointer, screen.mousePos)
        pg.display.flip()
        
    def layout():
        stack = canvas.children[:]
        while len(stack):
            thing = stack.pop()
            stack += thing.layout()
    

class DrawNode:
    def __init__(self, surface, position, parent, alignment=0):
        self.parent = parent
        self.children = []
        self.surface = surface
        self.alignment = alignment
        self.rect = self.surface.get_rect()
        self.position = position
        self.layout()
        self.parent.children.append(self)

    def layout(self) -> None:
        if not self.alignment:
            self.rect.topleft = (self.parent.rect.left+self.position[0], self.parent.rect.top+self.position[1])
            #print(self.rect.topleft)
        else:
            self.position = (self.parent.rect.left+(self.parent.rect.width - self.rect.width)/2, self.parent.rect.top+(self.parent.rect.height - self.rect.height)/2)
            self.rect.topleft = self.position
        return self.children

    def draw(self) -> None:
        canvas.cxt.blit(self.surface, self.rect)
        return self.children

    def update(self) -> None:
        return

class TextNode(DrawNode):
    def __init__(self, text, mainColor, bgColor, position, parent, alignment=0):
        super().__init__(canvas.consoleFont.render(text, False, mainColor, bgColor), position, parent, alignment)
        self.mainColor = mainColor
        self.bgColor = bgColor
        self.text = text
    def update(self) -> None:
        self.text = str(int(logic.clock.get_fps()*10)/10)
        self.surface = canvas.consoleFont.render(self.text, False, self.mainColor, self.bgColor)

screen.setup()
canvas.setup()
world.setup()
world.img.generate_noise_texture(4, 256)
board = DrawNode(world.img.noiseMaps[0].data, (100, 50), canvas, 1)
fpscounter = TextNode("TEST", "red", "black", (0,0), canvas, 0)
debugText = TextNode("TEST2", "red", "black", (0,0), board, 0)

while logic.running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            logic.running = False
        if event.type == pg.VIDEORESIZE:
            screen.handle_resize(event)
        if event.type == pg.KEYDOWN:
            screen.handle_key(event)
        if event.type == pg.MOUSEMOTION:
            screen.handle_mouse(event)

    canvas.draw()

    logic.clock.tick(30)
pg.quit()