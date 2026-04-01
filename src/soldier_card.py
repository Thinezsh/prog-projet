
import pygame
from src.card import Card
from src.soldier_data import SoldierData, suit_color


class SoldierCard(Card):
    soldier:SoldierData
    texture_base:pygame.Surface
    value_pos = (12 ,6)
    stats_pos = (12 ,150)

    def __init__(self, data:SoldierData) -> None:
        self.small_font = pygame.font.Font(None, 32)
        self.soldier = data
        if not self.flipped:
            self.texture_base = pygame.image.load('assets/carte_base.png').convert_alpha()
            self.texture_base.fill(pygame.Color(suit_color[self.soldier.suit]), None, pygame.BLEND_RGBA_MULT)

        super().__init__()

    def draw(self, screen:pygame.Surface):
        offset = -5
        if self.hovered:
            offset = -10
        if self.selected:
            offset = -20
        if self.flipped:
            screen.blit(self.back_texture, (self.x,self.y+offset))
        else:
            screen.blit(self.shadow, (self.x, self.y))
            screen.blit(self.texture_base, (self.x,self.y+offset))
            text = self.font.render(str(self.soldier.weapon_type), True, (0,0,0))
            screen.blit(text, (self.x+self.value_pos[0],self.y+offset+self.value_pos[1]))
            if self.border:
                screen.blit(self.border, (self.x,self.y+offset))
            stats = self.small_font.render(f"ATK{self.soldier.get_attack()} DEF{self.soldier.get_defense()}", True, (0,0,0))
            screen.blit(stats, (self.x + self.stats_pos[0], self.y+offset+self.stats_pos[1]))
            stats = self.small_font.render(f"RAN{self.soldier.get_range()} SPD{self.soldier.get_speed()}", True, (0,0,0))
            screen.blit(stats, (self.x + self.stats_pos[0], self.y+offset+self.stats_pos[1]+32))
