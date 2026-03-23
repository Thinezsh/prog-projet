
import pygame
from src.card import Card
from src.soldier_data import SoldierData, suit_color


class SoldierCard(Card):
    # TODO: this will likely be put into a separate type that the soldier object and the soldier card will have in common
    soldier:SoldierData
    texture_base:pygame.Surface
    value_pos = (12 ,6)

    def __init__(self, data:SoldierData) -> None:
        self.soldier = data
        self.texture_base = pygame.image.load('assets/carte_base.png').convert_alpha()
        self.texture_base.fill(pygame.Color(suit_color[self.soldier.suit]), None, pygame.BLEND_RGBA_MULT)

        super().__init__()

    def draw(self, screen:pygame.Surface):
        offset = -5
        if self.hovered:
            offset = -10
        if self.selected:
            offset = -20
        screen.blit(self.shadow, (self.x, self.y))
        screen.blit(self.texture_base, (self.x,self.y+offset))
        text = self.font.render(str(self.soldier.weapon_type), True, (0,0,0))
        screen.blit(text, (self.x+self.value_pos[0],self.y+offset+self.value_pos[1]))
        if self.border:
            screen.blit(self.border, (self.x,self.y+offset))
