
from colorsys import hsv_to_rgb
from typing import Callable
import pygame as pg
from pygame import Color, Surface
from game.core.node import Node
from game.nodes.card import CardNode
from game.nodes.soldier_card import SoldierCard
from game.gamedata.soldier_data import SoldierData


class CardAreaNode(Node):
    card_limit:int = 10
    on_reordered:list[Callable[ [list[list[CardNode]]], None ]] = []
    can_be_interacted_with:bool = True
    # true_width:int

    # Number of cards to reach the whole width.
    def __init__(self, position:tuple, size:tuple[int, int], parent:Node, context:dict) -> None:
        self.surface = Surface(size)
        self.surface.set_alpha(100)
        super().__init__(self.surface, position, parent, context)
        self.children_selectable = True
        # self.true_width = self.rect.width
        # self.rect.width += int(CardNode.width) # Lil offset just to avoid hitbox issues at the edge
        self.on_reordered.append(self.color_cards_based_on_group)

    def run(self, context:dict):
        i = 0
        card_count = len(self.children)
        effective_width = min(self.rect.width, CardNode.width*0.8*(card_count+1))
        offset = (self.rect.width - effective_width)/2.0
        self.children.reverse()
        for card in self.children: # Held detection
            if issubclass(card.__class__, CardNode) and card.held:
                # we found the held card
                # get its position among the stack, and if different from i, just move it
                pos_in_hand = ((card.rect.x - (self.rect.x+offset))/effective_width) * card_count
                rounded_pos:int = round(pos_in_hand)
                if rounded_pos != i and rounded_pos >= 0 and rounded_pos < card_count and abs(pos_in_hand-i) > 1.0:
                    self.children.remove(card)
                    self.children.insert(rounded_pos, card)
                break # no need for the rest of the loop lmao
            i += 1

        i = 0 # reusing variables in the big 26 :skull:

        for card in self.children:
            if issubclass(card.__class__, CardNode) and not card.held:
                card.rect.x = int(pg.math.lerp(
                    float(card.rect.x),
                    i/card_count * effective_width - card.width*0.1 + float(self.rect.x) + offset,
                    0.3
                ))
                card.rect.y = self.rect.y
            i += 1

        self.children.reverse()

        return self.children

    def draw(self, display:Surface, context:dict):
        pg.draw.rect(display, (0,0,0,50), self.rect)
        output = self.children[:]
        if len(self.children) > 0:
            for card in self.children:
                if card.held:
                    output.remove(card)
                    output.insert(0, card)
                    break
        return output


    def add_card(self, card:CardNode) -> bool:
        if len(self.children) >= self.card_limit:
            return False
        card.card_list = self.children
        card.parent.children.remove(card)
        card.parent = self
        self.children.append(card)
        card.on_finished_moving.append(self.card_finished_moving)
        card.on_remove = [self._on_remove]
        return True


    def pop_card(self) -> CardNode:
        popped = self.children.pop()
        if self.card_finished_moving in popped.on_finished_moving:
            popped.on_finished_moving.remove(self.card_finished_moving)
        return popped

    def card_finished_moving(self) -> None:
        combos = self.check_combinations()
        for func in self.on_reordered:
            func(combos)
    #     return None

    def color_cards_based_on_group(self, combos):
        combonum = 0
        for card in self.children:
            card.background_color = CardNode.background_color
        for combo in combos:
            col = hsv_to_rgb(combonum/7.0, 1, 1)
            for card in combo:
                card.set_border(Color(
                    round(col[0]*255),
                    round(col[1]*255),
                    round(col[2]*255)
                ))
            combonum += 1

    def check_combinations(self) -> list[list[CardNode]]:
        output:list[list[CardNode]] = []

        current_combo:list[CardNode] = []

        # HACK: That's *still* a really ugly way to define a card that's not compatible with any other cards.
        prev_card:SoldierCard = SoldierCard(
            (0,0), None, {}, SoldierData(-1,-1)
        )

        # check suits
        for card in self.children:
            if issubclass(card.__class__, SoldierCard):
                if card.soldier.suit == prev_card.soldier.suit:
                    if len(current_combo) == 0:
                        current_combo.append(prev_card)
                    current_combo.append(card)
                else:
                    if len(current_combo) > 0:
                        output.append(current_combo)
                    current_combo = []
                prev_card = card
        if len(current_combo) > 0:
            output.append(current_combo)


        return output


    def flip_area(self):
        for card in self.children:
            card.flipped = not card.flipped

    def _on_remove(self, card):
        if card in self.children:
            self.children.remove(card)
        del card

    def on_mouse_down(self, action: pg.event.Event, context: dict) -> None | pg.event.Event:
        # print("click!")
        return action
