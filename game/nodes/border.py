from __future__ import annotations
from ..core.node import Node
import pygame as pg
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Scene

class BorderNode(Node):
    '''represents the borders of the parent based on rect. always needs borderSize and isWiderThanTall from parent'''
    def __init__(self, isLeftBorder:bool, parent:Scene|Node, context:dict):
        self.isLeftBorder = isLeftBorder
        super().__init__(pg.Surface((10,10)), (0, 0), 'UNUSED', parent, context)
    
    def reset_layout(self, context:dict) -> list[Node]:
        '''the borders will always stick to the sides of the screen. uses bordersize and isWiderThanTall'''
        if self.parent.isWiderThanTall:
            self.rect.size = (self.parent.borderSize, self.parent.rect.height)
            #the borders take on the sides of the screen
            if self.isLeftBorder:
                self.rect.topright = (self.parent.rect.left, self.parent.rect.top)
            else:
                self.rect.topleft = (self.parent.rect.right, self.parent.rect.top)
        else:
            self.rect.size = (self.parent.rect.width, self.parent.borderSize)
            #the borders take on the top and bottom of the screen
            if self.isLeftBorder:
                self.rect.bottomleft = (self.parent.rect.left, self.parent.rect.top)
            else:
                self.rect.topleft = (self.parent.rect.left, self.parent.rect.bottom)
        return self.children
    
    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''the borders don't use the surface, they draw black rectangles for now'''
        pg.draw.rect(display, "black", self.rect)
        return self.children
