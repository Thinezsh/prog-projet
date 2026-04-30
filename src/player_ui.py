

from typing import Callable
import pygame
from src.button import Button
from src.card import Card
from src.card_area import CardArea
from src.deck import Deck
from src.drawable import Drawable


class PlayerUI(Drawable):
    deck:Deck
    card_area:CardArea
    discards:int = 3
    ready:list[Callable] = []

    def __init__(self, is_top_layer:bool, can_be_interacted_with:bool, font, rand, screen) -> None:
        super().__init__()
        self.card_area = CardArea((1000, 64*3.5))
        self.card_area.x = 50
        self.card_area.y = (screen.get_height()-64*3.5) if not is_top_layer else (-32)
        self.children.append(self.card_area)

        self.deck = Deck(font)
        self.deck.player_hand = self.card_area
        self.deck.x = screen.get_width()*0.95 - Card.width
        self.deck.y = screen.get_height()*0.95 - Card.height if not is_top_layer else 0
        self.deck.shuffle(rand)
        self.children.append(self.deck)

        if not can_be_interacted_with:
            for card in self.deck.children:
                card.flipped = True
            self.deck.can_be_interacted_with = False
            self.card_area.can_be_interacted_with = False

        for _ in range(10):
            self.deck.transfer_top_card_to_area(self.card_area)

        if can_be_interacted_with:
            self.discard_button = Button((60,40),(60, (screen.get_height()-300)), pygame.Color(255,0,0), "DISCARD", self.discard_cards)
            self.play_button = Button((60,40),(130, (screen.get_height()-300)), pygame.Color(0,0,255), "PLAY", self.play_cards)
            self.children.append(self.discard_button)
            self.children.append(self.play_button)

    def draw(self, screen: pygame.Surface):
        for child in self.children:
            child.draw(screen)
        return super().draw(screen)

    def process(self):
        for child in self.children:
            child.process()
        return super().process()

    def process_event(self, event) -> bool | None:
        for child in self.children:
            child.process_event(event)
        return super().process_event(event)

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

    def play_cards(self):
        self.card_area.can_be_sorted = False
        for func in self.ready:
            func(self)
