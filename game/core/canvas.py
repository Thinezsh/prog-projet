# game/core/canvas.py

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
