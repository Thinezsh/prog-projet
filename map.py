import pygame as pg
import numpy as np
import ctypes
pg.display.init()
pg.font.init()
pg.base.init()
###############################################################################
class screen():
    width = 800
    height = 600
    flags = pg.RESIZABLE
    fullscreen = False

    @staticmethod
    def set_caption(caption:str) -> None:
        pg.display.set_caption(caption)
    @staticmethod
    def set_icon(icon:pg.Surface) -> None:
        pg.display.set_icon(icon)

    @staticmethod
    def setup() -> None:
        available = pg.display.get_desktop_sizes()
        potential = pg.display.list_modes()

    @staticmethod
    def update_display() -> None:
        canvas.cxt = pg.display.set_mode((screen.width, screen.height), screen.flags)

class world():
    class grid():
        width = 16
        height = 16
        data = np.zeros((width, height))

    class img():
        width = 512
        height = 512
        noiseMaps = []
        data = None
        rect = None

        @staticmethod
        def create_surface() -> pg.Surface:
            return pg.Surface((world.img.width, world.img.height))
        
        @staticmethod
        def generate_noise_texture(tilePerRow, samplesPerTile):
            def interpolate(v1, v2, w):
                return (v2-v1) * (3 - w * 2 ) * w * w + v1
            
            img = world.img.create_surface()
            img.fill('black')
            gradientVectors = np.random.uniform(0.0, np.pi*2,(tilePerRow+1,tilePerRow+1))
            tileWidth = int(world.img.width / tilePerRow)
            sampleWidth = int(tileWidth / int(samplesPerTile**0.5))
            samplesPerRow = int(samplesPerTile**0.5)
            productMax = (2**0.5)*tileWidth
            print("p", productMax)
            for y in range(tilePerRow):
                for x in range(tilePerRow):
                    pointCorner1Angle = gradientVectors[y, x]
                    pointCorner2Angle = gradientVectors[y, x+1]
                    pointCorner3Angle = gradientVectors[y+1, x+1]
                    pointCorner4Angle = gradientVectors[y+1, x]
                    pointCorner1Angle = pg.Vector2(np.cos(pointCorner1Angle), np.sin(pointCorner1Angle))
                    pointCorner2Angle = pg.Vector2(np.cos(pointCorner2Angle), np.sin(pointCorner2Angle))
                    pointCorner3Angle = pg.Vector2(np.cos(pointCorner3Angle), np.sin(pointCorner3Angle))
                    pointCorner4Angle = pg.Vector2(np.cos(pointCorner4Angle), np.sin(pointCorner4Angle))
                    
                    PointCorner1Position = pg.Vector2((x*tileWidth, y*tileWidth))
                    PointCorner2Position = pg.Vector2(((x+1)*tileWidth, y*tileWidth))
                    PointCorner3Position = pg.Vector2(((x+1)*tileWidth, (y+1)*tileWidth))
                    PointCorner4Position = pg.Vector2((x*tileWidth, (y+1)*tileWidth))

                    for s in range(samplesPerTile):
                        point = PointCorner1Position + pg.Vector2((s%samplesPerRow, int(s/samplesPerRow)))*sampleWidth

                        pointCorner1Product = pointCorner1Angle.dot(point - PointCorner1Position)
                        pointCorner2Product = pointCorner2Angle.dot(point - PointCorner2Position)
                        pointCorner3Product = pointCorner3Angle.dot(point - PointCorner3Position)
                        pointCorner4Product = pointCorner4Angle.dot(point - PointCorner4Position)

                        u = ((point - PointCorner1Position) / tileWidth).x
                        u = max(0.0, min(1.0, u))
                        v = ((point - PointCorner1Position) / tileWidth).y
                        v = max(0.0, min(1.0, v))

                        ix0 = interpolate(pointCorner1Product, pointCorner2Product, u)
                        ix1 = interpolate(pointCorner4Product, pointCorner3Product, u)
                        finalValue = interpolate(ix0, ix1, v)
                        #print(finalValue, point)
                        finalValue = int(((finalValue + productMax)/(2*productMax))*255)
                        finalValue = max(0, min(255, finalValue))
                        #print(pointCorner1Product, pointCorner2Product, pointCorner3Product, pointCorner4Product)

                        pg.draw.rect(img, pg.Color(finalValue, finalValue, finalValue), (point.x, point.y, sampleWidth, sampleWidth))
            world.img.noiseMaps.append(img)
        
        @staticmethod
        def setup() -> None:
            world.img.data = world.img.create_surface()
            world.img.rect = world.img.data.get_rect()

class logic():
    clock = pg.time.Clock()
    running = True

class canvas():
    consoleFont = pg.font.SysFont('Arial', 20)
    cxt = None
    
    @staticmethod
    def draw_text(text:str, x:int, y:int, mainColor:pg.Color, bgColor:pg.Color) -> pg.Surface:
        canvas.cxt.blit(canvas.consoleFont.render(text, False, mainColor, bgColor), (0, 0))
    @staticmethod
    def clear() -> None:
        canvas.cxt.fill("grey")
    def draw_map():
        canvas.cxt.blit(world.img.noiseMaps[0], (100, 50))

screen.set_caption("SLIDESWIPE")
screen.update_display()
world.img.generate_noise_texture(4, 64)

while logic.running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            logic.running = False
        if event.type == pg.VIDEORESIZE:
            print("HEY")
    
    canvas.clear()
    canvas.draw_text(str(int(logic.clock.get_fps()*10)/10), 0, 0, "red", "black")
    canvas.draw_map()

    pg.display.flip()
    logic.clock.tick(10)
pg.quit()