from __future__ import annotations
from colorsys import hsv_to_rgb
import pygame as pg

from game.nodes.text import TextNode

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
        self.pairstext = TextNode(
            "a\nb\nc\nd\be",
            "main",
            16,
            pg.Color("#FFFFFF"),
            pg.Color("#FF00FF00"),
            (0,-15), 'ABSOLUTE_TOP_LEFT',
            parent,context
        )

    def set_hand(self, hand:Hand, context:dict) -> None:
        '''takes hand and creates cardNodes'''

        self.hand = hand

        self.children = []
        for card in self.hand.cards:
            self.add_node_from_card(card, context)

        self.reset_layout(context)
        self.reset_layout_local(context)
        #position the cards after creating them

        # stringify groups:
        print(self.hand.initial_groups)
        self.pairstext.text = " // ".join([
            f"{i}: {str(self.hand.initial_groups[i])}" for i in self.hand.initial_groups.keys()
        ])
        self.pairstext.refresh_text()

        return None

    def handle(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''peut mettre à jour la position des cartes, etc'''
        answer = None
        match(action.type):
            case UserEvents.SCENE_CARD_MOVE:
                answer = self.move_card(action, context)
            case UserEvents.CARD_MOVE_RESPONSE:
                self.handle_move_response(action, context)
            case UserEvents.CARD_DRAW_RESPONSE:
                self.handle_draw_response(action, context)
            case UserEvents.CARD_DISCARD_REQUEST:
                answer = self.handle_discard_request(action, context)
            case UserEvents.CARD_CONSUME_REQUEST:
                answer = self.handle_consume_request(action, context)
            case UserEvents.CARD_DISCARD_RESPONSE:
                answer = self.handle_discard_response(action, context)
            case UserEvents.CARD_CONSUME_RESPONSE:
                answer = self.handle_consume_response(action, context)
            case UserEvents.BOARD_SUMMON_REQUEST:
                answer = self.handle_summon_request(action, context)
            case UserEvents.BOARD_PHASE_END_RESPONSE:
                answer = self.handle_board_phase_end_response(action, context)
            case UserEvents.BOARD_PHASE_END_GET_RESPONSE:
                answer = self.handle_board_phase_end_response(action, context)
            case _:
                pass
        return answer
    
    def handle_board_phase_end_response(self, action:pg.event.Event, context:dict) -> None:
        if action.dict['status'] == False:
            return
        
        deadUnits = action.dict['dead']
        idsOfHand = [cardNod.card.id for cardNod in self.children]

        for dead in deadUnits:
            if dead in idsOfHand:
                deadIndex = idsOfHand.index(dead)
                idsOfHand.pop(deadIndex)
                self.children.pop(deadIndex)
        
        return
    
    def handle_summon_request(self, action:pg.event.Event, context:dict) -> None:
        '''give all the cards we wish to summon'''
        summoned_cards:list[int] = [cardNode.card.id for cardNode in self.children if cardNode.state == CardNode.STATE_SELECTED]
        info = {}
        info['cards'] = summoned_cards

        return pg.event.Event(UserEvents.BOARD_SUMMON_LOCAL, info)

    def handle_consume_response(self, action:pg.event.Event, context:dict) -> None:
        if action.dict['status'] == False:
            return
        
        idsOfHand = [cNode.card.id for cNode in self.children]
        modCard = idsOfHand.index(action.dict['modCard'])
        solCard = idsOfHand.index(action.dict['solCard'])

        self.children.pop(modCard)

        self.reset_layout(context)

        return

    def handle_consume_request(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''get all cards marked as consumed and transmit the data to dealer'''
        discarded_cards:list[int] = [cardNode.card.id for cardNode in self.children if cardNode.state == CardNode.STATE_SELECTED]
        info = {}
        info['cards'] = discarded_cards

        return pg.event.Event(UserEvents.CARD_CONSUME_LOCAL, info)

    def handle_move_response(self, action:pg.event.Event, context:dict) -> None:
        '''acts whenever the cards in our hand have been moved and released'''

        #if the action wasn't accepted, cancel changes
        if action.dict['status'] == False:
            previouslyMovedCard = self.children[0]
            i = 0
            while i < len(self.children):
                tempCard = self.children[i]
                if tempCard.card.id == action.dict['card']:
                    previouslyMovedCard = tempCard
                    break
                i += 1
            #find the moved card

            if i == len(self.children):
                raise IndexError('the card you just moved cant be found again')

            offset = action.dict.get('offset')

            self.children.insert(i-offset, self.children.pop(i))
            #swap the cards positions back to how they were before we moved them

        #in any case, the cards have already been ordered locally, and what remains is to position them
        self.reset_layout(context)
        return None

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
        '''move cards around whenever dragging past another'''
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

    def color_cards_based_on_group(self, combos):
        """this changes the border color of every node based on their combo group
        (first one gets red, second gets orange, third yellow, and so on around the hue circle)
        """
        combonum = 0
        for card in self.children:
            card.border_color = CardNode.border_color
        for combo in combos:
            col = hsv_to_rgb(combonum/7.0, 1, 1)
            for card in combo:
                card.set_border(pg.Color(
                    round(col[0]*255),
                    round(col[1]*255),
                    round(col[2]*255)
                ))
            combonum += 1

    def check_combinations(self) -> list[list[CardNode]]:
        """
        It takes its card children, and outputs a list of groups of adjacent cards matching suits.
        TODO: does not currently factor in modifier cards. Guigui you need to fix this
        """
        output:list[list[CardNode]] = []

        current_combo:list[CardNode] = []

        # HACK: guess what. it's still ugly!
        prev_card:SoldierCard = SoldierCard(-1,-1,-1,-1)
        prev_card_node:SoldierCardNode

        # check suits
        for card_node in self.children:
            if issubclass(card_node.__class__, SoldierCardNode):
                if card_node.card.suit == prev_card.suit:
                    if len(current_combo) == 0:
                        current_combo.append(prev_card_node)
                    current_combo.append(card_node)
                else:
                    if len(current_combo) > 0:
                        output.append(current_combo)
                    current_combo = []
                prev_card = card_node.card
                prev_card_node = card_node
        if len(current_combo) > 0:
            output.append(current_combo)


        return output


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

        self.color_cards_based_on_group(self.check_combinations())
        #then add outline

        return result

    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        children = super().draw(display,context)
        children_length = len(children)
        for c in range(children_length-1, -1, -1):
            children[c].draw(display, context)
        return []
