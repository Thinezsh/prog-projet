from __future__ import annotations
import pygame as pg
import random

from ..core.node import Node

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene

class CardNode(Node):
    '''represents a card of the hand'''

    def __init__(self, parent:Scene|Node, context:dict):
        super().__init__(pg.Surface((160, 224)), (0, 0), 'ABSOLUTE_TOP_LEFT', parent, context)
        
        self.surface.fill('#{:02x}0000'.format(random.randint(0, 255)))
    
    def draw(self, display, context) -> list[Node]:
        '''draw the card alongside the shadow and highlight'''
        display.blit(self.surface, self.rect)
        return super().draw(display, context)