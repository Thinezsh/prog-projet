from __future__ import annotations
from ..core.node import Node
import pygame as pg
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Scene

class BorderNode(Node):
    '''represents the borders of the parent based on rect'''
    def __init__(self, isLeftBorder:bool, parent:Scene|Node, context:dict):
        self.isLeftBorder = isLeftBorder
        super().__init__(pg.Surface((10,10)), (0, 0), parent, context)
    
    def reset_layout(self, context:dict={}) -> list[Node]:
        '''the borders will always stick to the sides of the screen'''
        self.rect.topleft = (0,0)
        if self.parent.rect.left != 0:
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
    
    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''the borders don't use the surface, they draw black for now'''
        pg.draw.rect(display, "black", self.rect)
        return self.children
