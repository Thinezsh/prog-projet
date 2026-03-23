

import pygame
from src.card import Card


class ModifierCard(Card):
    def __init__(self) -> None:
        super().__init__()

    def apply_modifier(self, card:Card):
        pass

    def draw(self, screen: pygame.Surface):
        super().draw(screen)
        if self.selected:
            pygame.draw.rect(screen, (255,0,0), pygame.Rect(self.x+30, self.y+self.height - 64, self.width-60, 64))
