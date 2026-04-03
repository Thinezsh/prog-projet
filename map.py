import pygame as pg
import numpy as np
import os
pg.display.init()
pg.font.init()
pg.base.init()
main_dir = main_dir = os.path.split(os.path.abspath(__file__))[0]
img_dir = os.path.join(main_dir, "img")
icon = pg.image.load(os.path.join(img_dir, "icon.png"))
UIicons = pg.image.load(os.path.join(img_dir, "atlasUI.png"))
###############################################################################
class Screen():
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
        Screen.sizeWindowed = potential[0]
        Screen.sizeFullscreen = best
        Screen.size = Screen.sizeWindowed
        Screen.mode = Screen.WINDOWED
    
    def handle_resize(event:pg.event) -> None:
        Screen.size = event.x, event.y
        if Screen.mode == Screen.WINDOWED:
            Screen.sizeWindowed = Screen.size
        Canvas.setup()
        Canvas.layout()
    
    def toggle_fullscreen():
        Screen.mode = not Screen.mode
        if(Screen.mode == Screen.FULLSCREEN):
            Screen.flags = pg.NOFRAME | pg.FULLSCREEN
            Screen.size = Screen.sizeFullscreen
        else:
            Screen.flags = pg.RESIZABLE
            Screen.size = Screen.sizeWindowed
        Canvas.setup()
        Canvas.layout()

class Mouse():
    IDLE = 0
    ACTIVE = 1
    DRAGGING = 2
    HOVER = 3
    #DRAGGINGMAP = 4
    position = (0,0)
    positionPrev = (0,0)
    movement = (0, 0)
    state = 0
    stateDecorative = 0
    activeElement = None
    activePosition = (0,0)
    DRAGGING_THRESHOLD = 10
    def isToHoverOver(element):
        return isinstance(element, ButtonNode)
    def set_decorative():
        Mouse.stateDecorative = 0
        if Mouse.state == Mouse.DRAGGING:
            if isinstance(Mouse.activeElement, WorldNode):
                Mouse.stateDecorative = 1
            else:
                Mouse.stateDecorative = 2

class Logic():
    clock = pg.time.Clock()
    tick = 0
    running = True
    FPS = 30
    #CUSTOM_EVENT = pygame.event.custom_type()
    events = [
        pg.QUIT, pg.KEYDOWN, pg.KEYUP, pg.MOUSEMOTION, pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP, pg.USEREVENT,
        pg.WINDOWRESIZED, pg.WINDOWENTER, pg.WINDOWLEAVE, pg.WINDOWFOCUSGAINED, pg.WINDOWFOCUSLOST
    ]
    #np.random.seed(1973)

    def setup():
        #pg.key.set_repeat(250, 100)
        pg.event.set_allowed(Logic.events)

    def handle_events():
        for event in pg.event.get(None, True):
            if   event.type == pg.QUIT:               Logic.running = False
            elif event.type == pg.KEYDOWN:            Logic.handle_keydown(event)
            elif event.type == pg.KEYUP:              Logic.handle_keyup(event)
            elif event.type == pg.MOUSEMOTION:        Logic.handle_mousemotion(event)
            elif event.type == pg.MOUSEBUTTONDOWN:    Logic.handle_mousedown(event)
            elif event.type == pg.MOUSEBUTTONUP:      Logic.handle_mouseup(event)
            #elif event.type == pg.USEREVENT:          Logic.handle_userevent(event)
            elif event.type == pg.WINDOWRESIZED:      Logic.handle_windowresize(event)
            elif event.type == pg.WINDOWENTER:        Logic.handle_windowenter(event)
            elif event.type == pg.WINDOWLEAVE:        Logic.handle_windowleave(event)
            elif event.type == pg.WINDOWFOCUSGAINED:  Logic.handle_windowfocusgain(event)
            elif event.type == pg.WINDOWFOCUSLOST:    Logic.handle_windowfocuslose(event)
            #else:                                     raise AssertionError("Unkown new event type ${0}".format(event))

    def handle_keydown(event):
        if event.key == pg.K_F11:
            Screen.toggle_fullscreen()
        if event.key == pg.K_ESCAPE:
            Logic.running = False
    
    def handle_keyup(event): return
    
    def handle_mousemotion(event):
        if Mouse.state == Mouse.ACTIVE:
            draggedX = Mouse.position[0] - Mouse.activePosition[0]
            draggedY = Mouse.position[1] - Mouse.activePosition[1]
            if abs(draggedX) > Mouse.DRAGGING_THRESHOLD or abs(draggedY) > Mouse.DRAGGING_THRESHOLD:
                Mouse.state = Mouse.DRAGGING
                Mouse.set_decorative()
        elif Mouse.state == Mouse.DRAGGING:
            Mouse.activeElement.ondrag()
        else:
            Mouse.activeElement = Canvas.get_element(Mouse.position)
            Mouse.state = Mouse.HOVER if Mouse.isToHoverOver(Mouse.activeElement) else Mouse.IDLE
            Mouse.set_decorative()

        Mouse.positionPrev = Mouse.position
        Mouse.position = event.pos
        Mouse.movement = (Mouse.position[0] - Mouse.positionPrev[0], Mouse.position[1] - Mouse.positionPrev[1])

    def handle_mousedown(event):
        Mouse.state = Mouse.ACTIVE
        Mouse.set_decorative()
        Mouse.activePosition = Mouse.position
        Mouse.activeElement.onmousedown()
    
    def handle_mouseup(event):
        if Mouse.state == Mouse.DRAGGING:
            Mouse.activeElement.ondrop()
        else:
            Mouse.activeElement.onmouseup()
        
        Mouse.activeElement = Canvas.get_element(Mouse.position)
        Mouse.state = Mouse.HOVER if Mouse.isToHoverOver(Mouse.activeElement) else Mouse.IDLE
        Mouse.set_decorative()

    def handle_userevent(event): return
    
    def handle_windowresize(event): 
        Screen.handle_resize(event)
    
    def handle_windowenter(event): return
    def handle_windowleave(event): return
    def handle_windowfocusgain(event): return
    def handle_windowfocuslose(event): return

class Canvas():
    consoleFont = pg.font.SysFont('Arial', 20)
    cxt = None
    rect = None
    children = []
    borderSize = 0
    crossAxisSize = 0

    def setup():
        Canvas.cxt = pg.display.set_mode(Screen.size, Screen.flags)
        Canvas.rect = Canvas.cxt.get_rect()
        Canvas.fit_screen()

    def fit_screen() -> None:
        aspectRatioRaw = Canvas.rect.width/Canvas.rect.height
        if Screen.aspectRatioValues[Screen.aspectRatio] < aspectRatioRaw:   # 16/9 > 15/9 more wide than tall
            Screen.isWiderThanTall = True
            widthRaw = Canvas.rect.width
            widthTarget = int(Canvas.rect.height*(Screen.aspectRatioValues[Screen.aspectRatio]))
            Canvas.borderSize = int((widthRaw - widthTarget)/2)
            Canvas.crossAxisSize = widthRaw
            Canvas.rect.left = Canvas.borderSize
            Canvas.rect.width = widthTarget
        else:                                                               # 4/3 > 16/9 more tall than wide
            Screen.isWiderThanTall = False
            heightRaw = Canvas.rect.height
            heightTarget = int(Canvas.rect.width/(Screen.aspectRatioValues[Screen.aspectRatio]))
            Canvas.borderSize = int((heightRaw - heightTarget)/2)
            Canvas.crossAxisSize = heightRaw
            Canvas.rect.top = Canvas.borderSize
            Canvas.rect.height = heightTarget

    def draw():
        Canvas.cxt.fill("grey")
        stack = Canvas.children[:]
        while len(stack):
            node = stack.pop()
            node.update()
            stack += node.draw()
        pg.display.flip()
        
    def layout():
        stack = Canvas.children[:]
        while len(stack):
            node = stack.pop()
            stack += node.layout()
    
    def get_element(point:tuple):
        stack = Canvas.children[1:] + [None]
        i = 0
        while len(stack)-1 and i < 100:
            node = stack.pop(0)
            if node.contains(point):
                stack = node.children + [node]
            i += 1
        if i == 100:
            print("get_element is stalling")
        return stack[0] if stack[0] != None else Canvas

    def onmousedown(): return
    def onmouseup(): return
    def ondrag(): return
    def ondrop(): return

class DrawNode:
    def __init__(self, surface, position, parent):
        self.parent = parent
        self.children = []
        self.surface = surface
        self.rect = self.surface.get_rect()
        self.position = position
        self.layout()
        self.parent.children.append(self)

    def layout(self) -> None:
        self.rect.topleft = (self.parent.rect.left+self.position[0], self.parent.rect.top+self.position[1])
        return self.children

    def draw(self) -> None:
        Canvas.cxt.blit(self.surface, self.rect)
        return self.children

    def update(self) -> None:
        return
    
    def contains(self, point:tuple) -> bool:
        return self.rect.collidepoint(point)
    
    def onmousedown(self): return
    def onmouseup(self): return
    def ondrag(self): return
    def ondrop(self): return

class World():
    class Grid():
        size = np.array((16, 16))
        data = []
    
    class Image():
        noiseMaps = []
        def __init__(self, sizeImg:tuple=(512,512)):
            self.data = pg.Surface(sizeImg, 0, 24).convert()
            self.tileWidth = np.array((sizeImg[0]//World.Grid.size[0], sizeImg[1]//World.Grid.size[1]))
            
            self.data.fill("purple")
            #'''
            dataArrayFinal  = pg.surfarray.pixels3d(self.data)
            for y in range(0, sizeImg[1], 8):
                for x in range(0, sizeImg[0], 8):
                    dataArrayFinal[x:x+8,y:y+8,0]= int((x/1024 + y/1024)*255)
            '''
            World.Image.noiseMaps.append(World.noise((512, 512), World.Grid.size//4, 4))
            World.Image.noiseMaps.append(World.noise((512, 512), World.Grid.size//2, 2))
            World.Image.noiseMaps.append(World.noise((512, 512), World.Grid.size, 1))

            dataArrayNoise1 = pg.surfarray.pixels2d(World.Image.noiseMaps[0].data)
            dataArrayNoise2 = pg.surfarray.pixels2d(World.Image.noiseMaps[1].data)
            dataArrayNoise3 = pg.surfarray.pixels2d(World.Image.noiseMaps[2].data)
            dataArrayFinal  = pg.surfarray.pixels3d(self.data)
            for y in range(sizeImg[1]):
                for x in range(sizeImg[0]):
                    finalValue = int(dataArrayNoise1[x, y]*0.7 + dataArrayNoise2[x, y]*0.2 + dataArrayNoise3[x, y]*0.1)
                    if finalValue < 90:
                        dataArrayFinal[x, y] = (int(20-(1/(finalValue-90))*135),int(20-(1/(finalValue-90))*149),120-finalValue)
                    elif finalValue > 150:
                        dataArrayFinal[x, y] = (finalValue-130)*2
                    else:
                        dataArrayFinal[x, y] = (40,finalValue,40)
            '''
            
    
    class noise():
        def __init__(self, size, tilesPerSide, samplesPerRow):
            def cubic(w) -> float: return (3 - 2*w ) * w * w
            def cubicD(w) -> float: return 6*w*(1-w)
            def derivModifier(w) -> float: return 1/(1+8*w)
            
            self.size = size
            self.data = pg.Surface(size)
            self.gradientVectors = np.random.uniform(0.0, np.pi*2,(tilesPerSide[1]+1,tilesPerSide[0]+1))
            self.data.fill('pink')
            dataArray = pg.surfarray.pixels2d(self.data)
            self.samplesPerRow = samplesPerRow
            
            self.tileWidth = self.size[0] // tilesPerSide[0]
            self.sampleWidth = self.tileWidth // samplesPerRow
            
            productMax = self.tileWidth/(2**0.5)
            derivMax = 2.1213*self.tileWidth
            for y in range(tilesPerSide[1]):
                for x in range(tilesPerSide[0]):
                    corner1Angle = self.gradientVectors[y, x]
                    corner2Angle = self.gradientVectors[y, x+1]
                    corner3Angle = self.gradientVectors[y+1, x+1]
                    corner4Angle = self.gradientVectors[y+1, x]
                    corner1Angle = pg.Vector2(np.cos(corner1Angle), np.sin(corner1Angle))
                    corner2Angle = pg.Vector2(np.cos(corner2Angle), np.sin(corner2Angle))
                    corner3Angle = pg.Vector2(np.cos(corner3Angle), np.sin(corner3Angle))
                    corner4Angle = pg.Vector2(np.cos(corner4Angle), np.sin(corner4Angle))

                    corner1Position = pg.Vector2((x*self.tileWidth, y*self.tileWidth))
                    corner2Position = pg.Vector2(((x+1)*self.tileWidth, y*self.tileWidth))
                    corner3Position = pg.Vector2(((x+1)*self.tileWidth, (y+1)*self.tileWidth))
                    corner4Position = pg.Vector2((x*self.tileWidth, (y+1)*self.tileWidth))
                    
                    for s in range(samplesPerRow**2):
                        point = corner1Position + pg.Vector2(self.sampleWidth>>1, self.sampleWidth>>1) + pg.Vector2((s%samplesPerRow, int(s/samplesPerRow)))*self.sampleWidth

                        corner1Product = corner1Angle.dot(-(point - corner1Position))
                        corner2Product = corner2Angle.dot(-(point - corner2Position))
                        corner3Product = corner3Angle.dot(-(point - corner3Position))
                        corner4Product = corner4Angle.dot(-(point - corner4Position))
                        
                        u = max(0.0, min(1.0, ((point - corner1Position) / self.tileWidth).x))
                        v = max(0.0, min(1.0, ((point - corner1Position) / self.tileWidth).y))
                        
                        #du = ((corner1Product-corner2Product+corner3Product-corner4Product)*(cubic(v)) + (corner2Product-corner1Product))*cubicD(u)
                        #dv = ((corner1Product-corner2Product+corner3Product-corner4Product)*(cubic(u)) + (corner4Product-corner1Product))*cubicD(v)
                        
                        u, v = cubic(u), cubic(v)
                        
                        finalValue = pg.math.lerp(pg.math.lerp(corner1Product, corner2Product, u), pg.math.lerp(corner4Product, corner3Product, u), v)
                        finalValueDeriv = 1#derivModifier((pg.Vector2(du, dv) / derivMax).length())
                        finalValue = int(((finalValue + productMax)/(productMax*2))*finalValueDeriv*255)
                        finalValue = max(0, min(255, finalValue))
                        
                        half = self.sampleWidth>>1
                        x0 = int(point.x) - half
                        x1 = int(point.x) + half
                        y0 = int(point.y) - half
                        y1 = int(point.y) + half
                        dataArray[x0:x1, y0:y1] = finalValue

class UINode(DrawNode):
    def __init__(self, index, position, parent):
        super().__init__(pg.Surface((32, 32)), position, parent)
        self.set_atlas_img(index)
        self.index = index
        self.state = 0
    def set_atlas_img(self, index:int) -> None:
        x, y = (index%8)*32, (index//8)*32
        pg.Surface.blit(self.surface, UIicons, (-x, -y, 32, 32), None, )
        self.surface.set_colorkey("#FF00FF")

class PointerNode(UINode):
    INDEX_ATLAS = {
        Mouse.IDLE: 0,
        Mouse.ACTIVE:4,
        Mouse.DRAGGING:5,
        Mouse.HOVER:0
    }
    def __init__(self, index, position, parent):
        super().__init__(index, position, parent)
    def update(self):
        self.rect.topleft = Mouse.position
        if Mouse.state == Mouse.HOVER:
            self.set_atlas_img(PointerNode.INDEX_ATLAS[Mouse.state]+((Logic.tick%Logic.FPS)>>4)*2)
            #self.set_atlas_img(PointerNode.INDEX_ATLAS[Mouse.state]+((Logic.tick%Logic.FPS)>>3))
        else: 
            self.set_atlas_img(PointerNode.INDEX_ATLAS[Mouse.state]+(Mouse.stateDecorative<<3))

class GroupNode(DrawNode):
    NULL_SURFACE = pg.Surface((10,10))
    def __init__(self, alignment, position, size, parent):
        self.alignment = alignment
        super().__init__(GroupNode.NULL_SURFACE, position, parent)
        self.rect.size = size
    def layout(self):
        if self.alignment == 1:
            self.rect.topleft = (self.parent.rect.right - self.position[0], self.parent.rect.top + self.position[1])   
        return self.children
    def draw(self):
        return self.children

class ButtonNode(UINode):
    def __init__(self, index, position, parent):
        super().__init__(index, position, parent)
        self.mouseDownFunc = lambda x : x
    def onmousedown(self):
        self.set_atlas_img(self.index+1)
        self.mouseDownFunc()
    def onmouseup(self):
        self.set_atlas_img(self.index)
    def ondrop(self):
        self.set_atlas_img(self.index)

class TextNode(DrawNode):
    def __init__(self, text, mainColor, bgColor, position, parent):
        super().__init__(Canvas.consoleFont.render(text, False, mainColor, bgColor), position, parent)
        self.mainColor = mainColor
        self.bgColor = bgColor
        self.text = text
    def update(self) -> None:
        self.text = str(int(Logic.clock.get_fps()*10)/10)
        self.surface = Canvas.consoleFont.render(self.text, False, self.mainColor, self.bgColor)

class BorderNode(DrawNode):
    def __init__(self, isLeftBorder, parent):
        self.isLeftBorder = isLeftBorder
        super().__init__(pg.Surface((10,10)), (0, 0), parent)
    def layout(self):
        self.rect.topleft = (0,0)
        if Screen.isWiderThanTall:
            self.rect.width = Canvas.borderSize+1
            self.rect.height = Canvas.rect.height
            if self.isLeftBorder:
                self.rect.topleft = (Canvas.crossAxisSize-Canvas.borderSize,0)
        else:
            self.rect.width = Canvas.rect.width
            self.rect.height = Canvas.borderSize+1
            if self.isLeftBorder:
                self.rect.topleft = (0, Canvas.crossAxisSize-Canvas.borderSize)
        return self.children
    def draw(self):
        pg.draw.rect(Canvas.cxt, "black", self.rect)
        return self.children

class WorldNode(DrawNode):
    def __init__(self, board, position, size, parent):
        super().__init__(pg.Surface(size), position, parent)
        self.scale = 100
        self.board = board
        self.sizeBase = size
        self.surface.fill("red")
        pg.transform.scale(self.board.data, self.rect.size, self.surface)
    def draw(self):
        Canvas.cxt.blit(self.surface, self.rect)
        return self.children
    def ondrag(self):
        self.position = (self.position[0]+Mouse.movement[0], self.position[1]+Mouse.movement[1])
        self.rect.topleft = (self.parent.rect.left + self.position[0], self.parent.rect.top + self.position[1])
        
        stack = self.children[:]
        while len(stack):
            node = stack.pop()
            stack += node.layout()
    
    def scaleMap(self, change:float, stayCentered:bool=1):
        centerOld = self.rect.center
        self.scale = min(max(self.scale + change, 10), 300)
        self.rect.size = (int(self.sizeBase[0]*(self.scale/100)), int(self.sizeBase[1]*(self.scale/100)))
        self.surface = pg.Surface(self.rect.size)
        if stayCentered:
            self.rect.center = centerOld
            self.position = (self.rect.left - self.parent.rect.left, self.rect.top - self.parent.rect.top)
        else:
            self.rect.center = self.parent.rect.center
            self.position = (self.rect.left - self.parent.rect.left, self.rect.top - self.parent.rect.top)
        
        pg.transform.scale(self.board.data, self.rect.size, self.surface)
        
        stack = self.children[:]
        while len(stack):
            node = stack.pop()
            stack += node.layout()
    
    def layout(self):
        self.rect.center = self.parent.rect.center
        self.position = (self.rect.left - self.parent.rect.left, self.rect.top - self.parent.rect.top)
        return self.children

    def zoomIn(self):
        self.scaleMap(20)
    def zoomOut(self):
        self.scaleMap(-20)
    def reset(self):
        self.scaleMap(-(self.scale-100), 0)

Screen.setup()
icon.set_colorkey("#FF00FF")
Canvas.setup()
UIicons = UIicons.convert()
Logic.setup()

World.Grid.size = np.array((32,32))
World.Grid.data = np.zeros(World.Grid.size)
board = World.Image((512, 512))

pointer = PointerNode(0, (0,0), Canvas)
sideBar = GroupNode(1, (40,8), (32, 158), Canvas)
parameters = ButtonNode(16, (0, 0), sideBar)
mapZoomIn = ButtonNode(8, (0, 42), sideBar)
mapZoomOut = ButtonNode(10, (0, 84), sideBar)
mapReset = ButtonNode(18, (0, 126), sideBar)
fpscounter = TextNode("TEST", "red", "black", (0,0), Canvas)
leftBorder = BorderNode(1, Canvas)
rightBorder = BorderNode(0, Canvas)
world = WorldNode(board, ((Canvas.rect.size[0]-512)>>1, (Canvas.rect.size[1]-512)>>1), (512, 512), Canvas)

parameters.mouseDownFunc = lambda : print('SETTINGS!')
mapZoomIn.mouseDownFunc = world.zoomIn
mapZoomOut.mouseDownFunc = world.zoomOut
mapReset.mouseDownFunc = world.reset

debugText = TextNode("TEST2", "red", "black", (0,0), world)

while Logic.running:
    Logic.handle_events()

    Canvas.draw()

    Logic.clock.tick(Logic.FPS)
    Logic.tick+=1
pg.quit()