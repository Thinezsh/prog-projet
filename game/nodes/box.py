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
    
    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''draws a box to display'''
        pg.draw.rect(display, self.mainColor, self.rect)
        #main box
        
        pg.draw.line(display, self.sideColor, self.rect.topleft, self.rect.topright, 5)
        pg.draw.line(display, self.sideColor, self.rect.topright, self.rect.bottomright, 5)
        pg.draw.line(display, self.sideColor, self.rect.bottomright, self.rect.bottomleft, 5)
        pg.draw.line(display, self.sideColor, self.rect.bottomleft, self.rect.topleft, 5)
        #outline

        return self.children