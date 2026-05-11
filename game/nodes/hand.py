from __future__ import annotations
import pygame as pg

from ..core.dealer import Hand
from ..core.cards import SoldierCard, ModifierCard
from ..core.user_events import UserEvents

from ..nodes.box import BoxNode
from ..nodes.card import SoldierCardNode, ModifierCardNode, CardNode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene
    from ..core.node import Node
    from ..core.cards import Card

class HandNode(BoxNode):
    '''represents the hand of a player'''

    def __init__(self, position:tuple, positionMode:int, size:tuple, sizeMode:int, parent:Scene|Node, context:dict):
        super().__init__('black', 'blue', position, positionMode, size, sizeMode, parent, context)
        self.hand:Hand = None
        self.cardSpacing = 0
    
    def set_hand(self, hand:Hand, context:dict) -> None:
        '''takes hand and creates cards'''

        self.hand = hand

        self.children = []
        for card in self.hand.cards:
            self.add_node_from_card(card, context)
        
        self.reset_layout(context)
        self.reset_layout_local(context)
        #position the cards after creating them

        return None
    
    def handle(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''peut mettre à jour la position des cartes, etc'''
        answer = None
        match(action.type):
            case UserEvents.SCENE_CARD_MOVE:
                answer = self.move_card(action, context)
            case UserEvents.CARD_MOVE_LOCAL:
                self.reset_layout(context)
            case UserEvents.CARD_DRAW_RESPONSE:
                self.handle_draw_response(action, context)
            case UserEvents.CARD_DISCARD_REQUEST:
                answer = self.handle_discard_request(action, context)
            case UserEvents.CARD_DISCARD_RESPONSE:
                self.handle_discard_response(action, context)
            case _:
                pass
        return answer
    
    def handle_discard_response(self, action:pg.event.Event, context:dict) -> None:
        '''analyses the response to then discard cards or show an error. answer ignored'''
        if action.dict.get('status') == False:
            return None
        
        cardsToDiscard = action.dict.get('cards')

        cardIndex = 0
        while cardIndex < len(self.children):
            cardNode = self.children[cardIndex]
            if cardNode.card.id in cardsToDiscard:
                self.children.pop(cardIndex)
            else:
                cardIndex += 1
        
        self.reset_layout(context)

        return None

    def handle_discard_request(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''get all cards marked as discarded and transmit the data to dealer'''
        discarded_cards:list[int] = [cardNode.card.id for cardNode in self.children if cardNode.state == CardNode.STATE_SELECTED]
        info = {}
        info['cards'] = discarded_cards
        
        return pg.event.Event(UserEvents.CARD_DISCARD_LOCAL, info)

    def add_node_from_card(self, card:Card, context:dict) -> None:
        '''look at the type of card and add the corresponding node'''
        if isinstance(card, SoldierCard):
            SoldierCardNode(card, self, context)
        else:
            ModifierCardNode(card, self, context)
        
        return None
    
    def handle_draw_response(self, action:pg.event.Event, context:dict) -> None:
        '''analyses the response to then add a card or show an error. answer ignored'''
        if action.dict.get('status') == False:
            return None
        
        lastCard = self.hand.cards[-1]
        self.add_node_from_card(lastCard, context)
        
        self.reset_layout(context)

        return None

    def move_card(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''move cards around whenever dragging'''
        def swap(index1:int, index2:int) -> None:
            self.children[index1], self.children[index2] = self.children[index2], self.children[index1]
            return None
        #swap two cards around

        movedCardIndex = 0
        while movedCardIndex < len(self.children):
            
            if self.children[movedCardIndex].card.id == action.dict['card']:
                break

            movedCardIndex += 1
        #find the card corresponding to the action's
        if movedCardIndex == len(self.children):
            return None
        #if we couldn't find it, stop

        if action.dict['towards'] == 'left':
            swap(movedCardIndex, movedCardIndex-1)
        else:
            swap(movedCardIndex, movedCardIndex+1)
        self.reset_layout(context)

        return None
    
    def reset_layout(self, context) -> list[Node]:
        '''repositions the cards'''
        def vertical_arch_offset(i:int, total:int) -> int:
            zeroToOne = (i/(total-1))
            minusOneToOne = (zeroToOne*2)-1
            return 5 + int((minusOneToOne**2)*15)
        #returns a vertical offset for the cards

        result = super().reset_layout(context)
        #after resizing ourselves

        if len(self.children) == 0:
            return result
        #and if we have cards to reposition

        cardPositionSpan = (self.rect.width - 20) - self.children[0].rect.width
        #this is the max x value a card should be in
        
        self.cardSpacing = cardPositionSpan // (len(self.children) - 1)
        context['cardSpacing'] = self.cardSpacing
        #we define the space between cards

        for i, card in enumerate(self.children):
            if card.state == CardNode.STATE_HELD:
                continue
            card.position = (10 + i*self.cardSpacing, vertical_arch_offset(i, len(self.children)-1 ))
        #and spread them out

        return result