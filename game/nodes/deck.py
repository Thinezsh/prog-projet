from __future__ import annotations
import pygame as pg

from ..core.node import Node
from ..core.user_events import UserEvents

from .card import CardNode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene

class DeckNode(Node):
    '''represents the deck'''

    def __init__(self, position:tuple, positionMode:int, parent:Scene|Node, context:dict):
        CardNode.load_faces()

        height = 24
        interval = 4

        self.rect = CardNode.carte_back.get_rect()
        self.rect.size = (self.rect.width, self.rect.height + height)
        #dimensions of deck
        
        self.surface = pg.Surface(self.rect.size, pg.SRCALPHA)
        #card with dead space at the bottom

        cropRect = pg.Rect(0, 0, self.rect.width, height)
        cropRect.bottom = self.rect.bottom
        #cropRect is a small zone at the bottom of the deck
        areaRect = cropRect.copy()
        areaRect.bottom = self.rect.bottom - height
        #areaRect is a small zone at the bottom of a card

        cardCrop = pg.Surface(areaRect.size, pg.SRCALPHA)
        cardCrop.blit(CardNode.carte_back, (0, 0), areaRect)
        cardCrop.fill('#202020', None, pg.BLEND_RGBA_MULT)
        #we create a dark crop of the bottom of the card

        for i in range(height // interval):
            self.surface.blit(cardCrop, cropRect)
            cropRect.bottom -= interval
            cardCrop.fill('#101010', None, pg.BLEND_RGBA_ADD)
        #a small zone of the card gets copied at the bottom of the deck
        #it is offset upwards and lightened

        self.surface.blit(CardNode.carte_back, (0, 0))
        #draw the card over everything at the end
        
        #self.surface = CardNode.carte_back
        super().__init__(self.surface, position, positionMode, parent, context)
    
    def reset_layout(self, context):
        result = super().reset_layout(context)

        context['deckPosition'] = self.rect.topleft
        
        return result

    def on_mouse_up(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        return pg.event.Event(UserEvents.CARD_DRAW_LOCAL)
