from __future__ import annotations
import pygame as pg

from ..core.dealer import Hand
from ..core.cards import SoldierCard, ModifierCard

from ..nodes.box import BoxNode
from ..nodes.card import SoldierCardNode, ModifierCardNode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene
    from ..core.node import Node

class HandNode(BoxNode):
    '''represents the hand of a player'''

    def __init__(self, position:tuple, positionMode:int, size:tuple, sizeMode:int, parent:Scene|Node, context:dict):
        super().__init__('grey', 'blue', position, positionMode, size, sizeMode, parent, context)
        self.hand:Hand = None
        self.cardSpacing = 0
    
    def set_hand(self, hand:Hand, context:dict) -> None:
        '''takes hand and creates cards'''

        self.hand = hand

        self.children = []
        for card in self.hand.cards:
            if isinstance(card, SoldierCard):
                SoldierCardNode(card, self, context)
            else:
                ModifierCardNode(card, self, context)
        
        self.reset_layout(context)
        self.reset_layout_local(context)
        #position the cards after creating them

        return None
    
    def reset_layout(self, context) -> list[Node]:
        '''repositions the cards'''
        def vertical_arch_offset(i:int, total:int) -> int:
            zeroToOne = (i/total)
            minusOneToOne = (zeroToOne*2)-1
            return 10 + int((minusOneToOne**2)*15)
        #returns a vertical offset for the cards

        result = super().reset_layout(context)
        #after resizing ourselves

        if len(self.children) == 0:
            return result
        #and if we have cards to reposition

        cardPositionSpan = (self.rect.width - 20) - self.children[0].rect.width
        #this is the max x value a card should be in
        
        self.cardSpacing = cardPositionSpan // (len(self.children) - 1)
        #we define the space between cards

        for i in range(len(self.children)):
            self.children[i].position = (10 + i*self.cardSpacing, vertical_arch_offset(i, len(self.children) -1 ))
        #and spread them out

        return result