

from pygame.font import Font
from src.card import Card
from src.card_area import CardArea
from random import Random
import pygame

from src.modifier_card import ModifierCard
from src.soldier_card import SoldierCard
from src.soldier_data import SoldierData, modifier_buffs


class Deck(CardArea):
    player_hand:CardArea
    font:Font

    def __init__(self, font) -> None:
        super().__init__((Card.width, Card.height))
        self.font = font
        for i in range(10):
            new_card = ModifierCard(modifier_buffs[i//2])
            new_card.font = font
            self.add_card(new_card)
        for i in range(40):
            stats = SoldierData(i%10, i//10)
            new_card = SoldierCard(stats)
            new_card.font = font
            self.add_card(new_card)
        self.back_texture = pygame.image.load('assets/carte_back.png').convert_alpha()


    def draw(self, screen: pygame.Surface):
        top_card_offset = min(len(self.children), 32)
        if len(self.children) > 0:
            pygame.draw.rect(screen, (188, 188, 188),
                pygame.Rect(self.x, self.y+Card.height - top_card_offset-6, Card.width, top_card_offset + 6)
            )
            # pygame.draw.rect(screen, (0, 255, 8*16+8),
            #     pygame.Rect(self.x, self.y - top_card_offset, Card.width, Card.height)
            # )
            screen.blit(self.back_texture, (self.x,self.y-top_card_offset))

    def shuffle(self, random: Random):
        random.shuffle(self.children)

    def add_card(self, card: Card) -> bool:
        self.children.append(card)
        return True

    def transfer_top_card_to_area(self, area):
        card = self.pop_card()
        if not area.add_card(card):
            self.add_card(card)


    def process_event(self, event) -> bool | None:
        if len(self.children) == 0 or not self.can_be_interacted_with:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and self.is_pos_in_rect(event.pos, pygame.Rect(
            self.x, self.y, Card.width, Card.height
        )):
            self.transfer_top_card_to_area(self.player_hand)
