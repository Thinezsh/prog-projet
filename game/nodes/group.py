from __future__ import annotations
from ..core.node import Node
import pygame as pg
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Scene

class GroupNode(Node):
    '''represents a node used for grouping nodes together and aligning them locally'''
    NULL_SURFACE = None
    def __init__(self, alignment:int, position:tuple, size:tuple, parent:Scene|Node, context:dict):
        if GroupNode.NULL_SURFACE == None:
            GroupNode.NULL_SURFACE = pg.Surface((10,10))
        self.alignment = alignment
        super().__init__(GroupNode.NULL_SURFACE, position, parent, context)
        self.rect.size = size

    def reset_layout(self, context:dict) -> list[Node]:
        '''this is open for aligning in any direction'''
        if self.alignment == 1:
            self.rect.topleft = (self.parent.rect.right - self.position[0], self.parent.rect.top + self.position[1])   
        return self.children

    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''draws nothing'''
        return self.children
