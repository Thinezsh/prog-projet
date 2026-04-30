
import pygame
from game.core.node import Node
from game.nodes.card import CardNode
from game.gamedata.soldier_data import SoldierData, suit_color


class SoldierCard(CardNode):
    soldier:SoldierData
    texture_base:pygame.Surface
    value_pos = (12 ,6)
    stats_pos = (12 ,150)

    def __init__(self, position:tuple, parent:Node, context:dict, data:SoldierData) -> None:
        self.font = pygame.font.Font(None, 64)
        self.small_font = pygame.font.Font(None, 32)
        self.soldier = data
        if not self.flipped:
            self.texture_base = pygame.image.load('assets/carte_base.png').convert_alpha()
            #self.texture_base = pg.image.load(resources.image('carte_base.png')).convert_alpha()
            self.texture_base.fill(pygame.Color(suit_color[self.soldier.suit]), None, pygame.BLEND_RGBA_MULT)

        super().__init__(position, parent, context)

    def draw(self, display:pygame.Surface, context:dict) -> list[Node]:
        offset = -5
        if self.hovered:
            offset = -10
        if self.selected:
            offset = -20
        if self.flipped:
            display.blit(self.back_texture, (self.rect.x,self.rect.y+offset))
        else:
            display.blit(self.shadow, (self.rect.x, self.rect.y))
            display.blit(self.texture_base, (self.rect.x,self.rect.y+offset))
            text = self.font.render(str(self.soldier.weapon_type), True, (0,0,0))
            display.blit(text, (self.rect.x+self.value_pos[0],self.rect.y+offset+self.value_pos[1]))
            if self.border:
                display.blit(self.border, (self.rect.x,self.rect.y+offset))
            stats = self.small_font.render(f"ATK{self.soldier.get_attack()} DEF{self.soldier.get_defense()}", True, (0,0,0))
            display.blit(stats, (self.rect.x + self.stats_pos[0], self.rect.y+offset+self.stats_pos[1]))
            stats = self.small_font.render(f"RAN{self.soldier.get_range()} SPD{self.soldier.get_speed()}", True, (0,0,0))
            display.blit(stats, (self.rect.x + self.stats_pos[0], self.rect.y+offset+self.stats_pos[1]+32))
        return []
