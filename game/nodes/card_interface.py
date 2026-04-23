
from random import Random
import pygame as pg
from game.core.node import Node
from game.nodes.cardarea import CardAreaNode
from game.nodes.deck import Deck


class PlayerCardInterface(Node):
    deck:Deck
    card_area:CardAreaNode
    discards:int = 3

    def __init__(self, position: tuple, parent: Node, context: dict,
            rand:Random, can_be_interacted_with:bool = True):

        super().__init__(pg.Surface((1,1)), position, parent, context)
        self.rect = pg.Rect(position[0], position[1], 1024, 64*3.5)

        self.card_area = CardAreaNode(
            (0,0),
            (500, int(64*3.5)),
            self,
            context
        )

        self.deck = Deck(
            (1024, 0),
            self, context
        )
        self.deck.player_hand = self.card_area
        self.deck.shuffle(rand)
        self.children.append(self.deck)

        if not can_be_interacted_with:
            for card in self.deck.children:
                card.flipped = True
            self.deck.can_be_interacted_with = False
            self.card_area.can_be_interacted_with = False

        for _ in range(10):
            self.deck.transfer_top_card_to_area(self.card_area)

        # if can_be_interacted_with:
            # self.discard_button = Button((60,20),(60, (screen.get_height()-256)), pygame.Color(255,0,0), "DISCARD", self.discard_cards)
            # self.children.append(self.discard_button)

    def discard_cards(self):
        discarded_count = 0
        if self.discards > 0:
            c = 0
            while c < len(self.card_area.children):
                child = self.card_area.children[c]
                if child.selected:
                    discarded_count += 1
                    self.card_area.children.remove(child)
                    self.deck.children.insert(0, child)
                else:
                    c += 1
        for _ in range(discarded_count):
            self.deck.transfer_top_card_to_area(self.card_area)

    def on_mouse_down(self, action: pg.event.Event, context: dict) -> None | pg.event.Event:
        # print("click!")
        return action
