
from random import Random
from typing import Callable
import pygame as pg
from game.core.node import Node
from game.nodes.button import ButtonNode
from game.nodes.cardarea import CardAreaNode
from game.nodes.deck import Deck
from game.nodes.group import Alignments, GroupNode


class PlayerCardInterface(Node):
    deck:Deck
    card_area:CardAreaNode
    discards:int = 3
    ready:list[Callable] = []

    def __init__(self, position: tuple, parent: Node, context: dict,
            rand:Random, can_be_interacted_with:bool = True):

        super().__init__(pg.Surface((1,1)), position, parent, context)

        self.card_area = CardAreaNode(
            (0,0),
            (600, int(64*3.5)),
            self,
            context
        )

        self.deck = Deck(
            (1024, 0),
            self, context
        )
        self.deck.player_hand = self.card_area
        self.deck.shuffle(rand)

        if not can_be_interacted_with:
            for card in self.deck.children:
                card.flipped = True
            self.deck.can_be_interacted_with = False
            self.card_area.can_be_interacted_with = False

        for _ in range(10):
            self.deck.transfer_top_card_to_area(self.card_area)

        if can_be_interacted_with:
            self.discard_button = ButtonNode(24, (700, 64), self, context)
            self.discard_button.mouseDownFunc = self.discard_cards
            self.play_button = ButtonNode(24, (740, 64), self, context)
            self.play_button.mouseDownFunc = self.play_cards
        self.rect = pg.Rect(position[0], position[1]-64, 1024, int(64*4.5))

    def discard_cards(self, action:pg.event.Event, context:dict):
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
        if discarded_count > 0:
            self.discards -= 1

    def play_cards(self, action:pg.event.Event, context:dict):
        # self.card_area.can_be_sorted = False
        for func in self.ready:
            func(self)

    def on_mouse_down(self, action: pg.event.Event, context: dict) -> None | pg.event.Event:
        # print("click!")
        return action
