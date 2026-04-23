from __future__ import annotations
from .group import GroupNode
from ..core.node import Node
import pygame as pg
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Scene

class BoxNode(GroupNode):
    '''represents a node used for grouping nodes, and has a physical form'''

    def __init__(self, position:tuple, positionMode:str, size:tuple, sizeMode:int, parent:Scene|Node, context:dict):
        super().__init__(position, positionMode, size, sizeMode, parent, context)
    
    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''draws a box to display'''
        pg.draw.rect(display, 'black', self.rect)
        
        pg.draw.line(display, 'grey', self.rect.topleft, self.rect.topright, 5)
        pg.draw.line(display, 'grey', self.rect.topright, self.rect.bottomright, 5)
        pg.draw.line(display, 'grey', self.rect.bottomright, self.rect.bottomleft, 5)
        pg.draw.line(display, 'grey', self.rect.bottomleft, self.rect.topleft, 5)

        return self.children