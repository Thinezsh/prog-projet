from ..node import Node
import pygame as pg

class BorderNode(Node):
    def __init__(self, isLeftBorder, parent):
        self.isLeftBorder = isLeftBorder
        super().__init__(pg.Surface((10,10)), (0, 0), parent)
    
    def reset_layout(self) -> list[Node]:
        self.rect.topleft = (0,0)
        if self.parent.isWiderThanTall:
            self.rect.width = self.parent.rect.left+1
            self.rect.height = self.parent.rect.height
            if not self.isLeftBorder:
                self.rect.left = self.parent.rect.right
        else:
            self.rect.width = self.parent.rect.width
            self.rect.height = self.parent.rect.top
            if not self.isLeftBorder:
                self.rect.top = self.parent.rect.bottom
        return self.children
    
    def draw(self, cxt:pg.Surface) -> list[Node]:
        pg.draw.rect(cxt, "black", self.rect)
        return self.children
