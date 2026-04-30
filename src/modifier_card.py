

import pygame
from src.card import Card
from src.soldier_card import SoldierCard
from src.soldier_data import SoldierData, StatBuff


class ModifierCard(Card):
    stat_buff:StatBuff

    def __init__(self, buff:StatBuff) -> None:
        self.stat_buff = buff
        super().__init__()

    def apply_modifier(self, card:SoldierCard):
        card.soldier.apply_buff(self.stat_buff)

    def draw(self, screen: pygame.Surface):
        super().draw(screen)
        if self.selected:
            pygame.draw.rect(screen, (255,0,0), pygame.Rect(self.x+30, self.y+self.height - 64, self.width-60, 64))

    def process_event(self, event):
        rect = pygame.Rect(self.x+30, self.y+self.height - 64, self.width-60, 64)
        if event.type == pygame.MOUSEBUTTONDOWN and self.selected and self.is_pos_in_rect(event.pos, rect):
            for card in self.card_list:
                if card.selected and card != self and issubclass(card.__class__, SoldierCard):
                    self.apply_modifier(card)
                    self.remove()
            return True
        return super().process_event(event)
