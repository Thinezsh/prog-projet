from __future__ import annotations
import pygame as pg
import random

from ..core.node import Node
from ..core.cards import Card, SoldierCard, ModifierCard

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene

class CardNode(Node):
    '''template card of the hand'''

    def __init__(self, card:Card, parent:Scene|Node, context:dict):
        super().__init__(pg.Surface((160, 224)), (0, 0), 'ABSOLUTE_TOP_LEFT', parent, context)
        
        self.card = card
        #this is the card that cardNode references
    
    def draw(self, display, context) -> list[Node]:
        '''draw the card alongside the shadow and highlight'''
        display.blit(self.surface, self.rect)
        return super().draw(display, context)

class SoldierCardNode(CardNode):
    '''represents a soldier card'''

    def __init__(self, card:Card, parent:Scene|Node, context:dict):
        super().__init__(card, parent, context)

        self.surface.fill('#{:02x}0000'.format(random.randint(0, 255)))
    
class ModifierCardNode(CardNode):
    '''represents a modifier card'''

    def __init__(self, card:Card, parent:Scene|Node, context:dict):
        super().__init__(card, parent, context)

        self.surface.fill('#00{:02x}00'.format(random.randint(0, 255)))
    