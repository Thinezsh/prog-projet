from __future__ import annotations
import pygame as pg

from ..core.node import Node

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene

class DeckNode(Node):
    '''represents a card of the hand'''

    def __init__(self, position:tuple, positionMode:int, parent:Scene|Node, context:dict):
        super().__init__(pg.Surface((160, 224)), position, positionMode, parent, context)
        
        self.surface.fill('#FF00FF')
