from __future__ import annotations
import pygame as pg

from ..core.node import Node

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Scene

class Alignments:
    NONE = 0
    TOP_LEFT = 1
    TOP_CENTER = 2
    TOP_RIGHT = 3
    CENTER_LEFT = 4
    CENTER = 5
    CENTER_RIGHT = 6
    BOTTOM_LEFT = 7
    BOTTOM_CENTER = 8
    BOTTOM_RIGHT = 9


class GroupNode(Node):
    '''represents a node used for grouping nodes together and aligning them locally'''

    NULL_SURFACE = None
    
    sizeModes = {
        'ABSOLUTE':0,
        'RELATIVE':1
    }

    def __init__(self, position:tuple, positionMode:str, size:tuple, sizeMode:tuple, parent:Scene|Node, context:dict):
        if GroupNode.NULL_SURFACE == None:
            GroupNode.NULL_SURFACE = pg.Surface((10,10))
        
        self.size = size
        self.sizeMode = sizeMode

        #self.sizeMode = GroupNode.sizeModes[sizeMode]
        
        super().__init__(GroupNode.NULL_SURFACE, position, positionMode, parent, context)

    def reset_layout(self, context:dict) -> list[Node]:
        '''this is open for aligning in any direction'''
        
        match self.sizeMode:
            case 'ABSOLUTE':
                self.rect.size = self.size
                #size is set to the value
            case 'RELATIVE':
                self.rect.size = (int((self.size[0]/100) * self.parent.rect.width), int((self.size[1]/100) * self.parent.rect.height))
                #size is set relative to the parent
            case _:
                pass

        return super().reset_layout(context)

    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''draws nothing'''
        return self.children
