from __future__ import annotations
import pygame as pg

from ..core.node import Node
from .group import GroupNode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Scene

class BoxNode(GroupNode):
    '''represents a node used for grouping nodes, and has a physical form'''

    def __init__(self, mainColor:pg.Color, sideColor:pg.Color, position:tuple, positionMode:str, size:tuple, sizeMode:int, parent:Scene|Node, context:dict):
        super().__init__(position, positionMode, size, sizeMode, parent, context)
        self.mainColor = mainColor
        self.sideColor = sideColor
        self.strokeWidth = 5
    
    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''draws a box to display'''
        pg.draw.rect(display, self.mainColor, self.rect)
        #main box
        
        pg.draw.line(display, self.sideColor, self.rect.topleft, self.rect.topright, self.strokeWidth)
        pg.draw.line(display, self.sideColor, self.rect.topright, self.rect.bottomright, self.strokeWidth)
        pg.draw.line(display, self.sideColor, self.rect.bottomright, self.rect.bottomleft, self.strokeWidth)
        pg.draw.line(display, self.sideColor, self.rect.bottomleft, self.rect.topleft, self.strokeWidth)
        #outline

        return self.children