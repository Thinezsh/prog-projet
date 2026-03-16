import pygame as pg
import numpy as np
import ctypes
pg.display.init()
pg.font.init()
pg.base.init()
###############################################################################
class screen():
    size = (640, 480)
    flags = pg.RESIZABLE
    surface = pg.display.get_surface()

    @staticmethod
    def set_caption(caption:str) -> None:
        pg.display.set_caption(caption)
    @staticmethod
    def set_icon(icon:pg.Surface) -> None:
        pg.display.set_icon(icon)

    @staticmethod
    def setup() -> None:
        available = pg.display.get_desktop_sizes()[0]
        potential = np.array(pg.display.list_modes())
        potential = potential[np.argsort(potential[:, 1])]
        best = potential[potential[:, 1].searchsorted(available[1])]
        screen.size = best[0]

    @staticmethod
    def update_display() -> None:
        canvas.cxt = pg.display.set_mode(screen.size, screen.flags)
    
    @staticmethod
    def resize_handler(e:pg.event) -> None:
        screen.size = e.w, e.h
        canvas.resize()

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
            self.size = size
            self.data = pg.Surface(size)
            self.gradientVectors = np.random.uniform(0.0, np.pi*2,(tilePerRow+1,tilePerRow+1))
            self.data.fill('black')
            tileWidth = int(world.img.size[0] / tilePerRow)
            sampleWidth = int(tileWidth / int(samplesPerTile**0.5))
            samplesPerRow = int(samplesPerTile**0.5)
            productMax = (2**0.5)*tileWidth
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
                        point = corner1Position + pg.Vector2((s%samplesPerRow, int(s/samplesPerRow)))*sampleWidth
                        corner1Product = corner1Angle.dot(point - corner1Position)
                        corner2Product = corner2Angle.dot(point - corner2Position)
                        corner3Product = corner3Angle.dot(point - corner3Position)
                        corner4Product = corner4Angle.dot(point - corner4Position)
                        u = ((point - corner1Position) / tileWidth).x
                        u = max(0.0, min(1.0, cubic(u)))
                        v = ((point - corner1Position) / tileWidth).y
                        v = max(0.0, min(1.0, cubic(v)))
                        finalValue = pg.math.lerp(pg.math.lerp(corner1Product, corner2Product, u), pg.math.lerp(corner4Product, corner3Product, u), v)
                        finalValue = int(((finalValue + productMax)/(productMax*2))*255)
                        finalValue = max(0, min(255, ((finalValue>>3))<<3))
                        pg.draw.rect(self.data, pg.Color(finalValue, finalValue, finalValue), (point.x, point.y, sampleWidth, sampleWidth))
                        #du = ((pointCorner1Product-pointCorner2Product+pointCorner3Product-pointCorner4Product)*(v*v*(3-2*v)) + (pointCorner2Product-pointCorner1Product))*(6*u*(1-u))
                        #dv = ((pointCorner1Product-pointCorner2Product+pointCorner3Product-pointCorner4Product)*(u*u*(3-2*u)) + (pointCorner4Product-pointCorner1Product))*(6*v*(1-v))
                        #finalValueDeriv = int(max(min((pg.Vector2(du, dv).length()/1000)*255, 255), 0))
                        #finalValueDeriv = pg.Vector2(du, dv) / 10
                        #pg.draw.rect(self.data, pg.Color(finalValueDeriv, finalValueDeriv, finalValueDeriv), (point.x+512, point.y, sampleWidth, sampleWidth))
                        #displaceUVdraw = sampleWidth/2
                        #pg.draw.line(self.data, "blue", point+pg.Vector2(512, 0), point+pg.Vector2(512, 0)+finalValueDeriv)
            world.img.noiseMaps.append(self)

    class img():
        size = (512,512)
        noiseMaps = []
        data = None
        rect = None
        
        @staticmethod
        def generate_noise_texture(tilePerRow, samplesPerTile):
            world.noise(world.img.size, tilePerRow, samplesPerTile)
        
    @staticmethod
    def setup(sizeGrid:tuple=(16,16), sizeImg:tuple=(512,512)) -> pg.Surface:
        world.grid.width, world.grid.height = sizeGrid
        world.grid.data = np.zeros(sizeGrid)
        world.img.size = sizeImg
        world.img.data = pg.Surface(sizeImg)
        world.img.rect = world.img.data.get_rect()
        return world.img.data

class canvas():
    consoleFont = pg.font.SysFont('Arial', 20)
    cxt = None
    children = []
    
    @staticmethod
    #def draw_text(text:str, position:tuple=(0,0), mainColor:pg.Color="red", bgColor:pg.Color="black") -> pg.Surface:
    #    canvas.cxt.blit(, position)
    @staticmethod
    def clear() -> None:
        canvas.cxt.fill("grey")
    def draw():
        for el in canvas.children:
            #el.update()
            el.draw()
    def resize():
        for el in canvas.children:
            el.resize()

class DrawNode:
    def __init__(self, surface, position, parent=None):
        self.parent = parent
        self.children = []
        self.surface = surface
        self.rect = self.surface.get_rect()
        if self.parent:
            self.rect.topleft = self.parent.rect.topleft
        self.position = position
        self.rect.x += self.position[0]
        self.rect.y += self.position[1]
    def draw(self) -> None:
        return
    def resize(self) -> None:
        return

class NoiseNode(DrawNode):
    def __init__(self, surface, position, parent):
        super().__init__(surface, position, parent)
    def draw(self) -> None:
        canvas.cxt.blit(self.surface, self.rect)
    def resize(self) -> None:
        self.position = ((canvas.cxt.get_width()-self.rect.width)/2, (canvas.cxt.get_height()-self.rect.height)/2)
        self.rect.x, self.rect.y = self.position

class TextNode(DrawNode):
    def __init__(self, text, mainColor, bgColor, position, parent):
        super().__init__(canvas.consoleFont.render(text, False, mainColor, bgColor), position, parent)
        self.mainColor = mainColor
        self.bgColor = bgColor
    def draw(self) -> None:
        self.surface = canvas.consoleFont.render(str(int(logic.clock.get_fps()*10)/10), False, self.mainColor, self.bgColor)
        canvas.cxt.blit(self.surface, self.rect)
    def resize(self) -> None:
        return

screen.set_caption("SLIDESWIPE")
screen.update_display()
world.setup()
world.img.generate_noise_texture(4, 64)
canvas.children.append(NoiseNode(world.img.noiseMaps[0].data, (100, 50), None))
canvas.children.append(TextNode("TEST", "red", "black", (0,0), None))

while logic.running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            logic.running = False
        if event.type == pg.VIDEORESIZE:
            screen.resize_handler(event)
    
    canvas.clear()
    #canvas.draw_text(str(int(logic.clock.get_fps()*10)/10), (0, 0), "red", "black")
    canvas.draw()

    pg.display.flip()
    logic.clock.tick(10)
pg.quit()