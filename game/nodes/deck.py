import pygame as pg
from pygame.font import Font
from random import Random

from game.core.node import Node
from ..core import resources

from game.nodes.card import CardNode
from game.nodes.cardarea import CardAreaNode

from game.nodes.modifier_card import ModifierCard
from game.nodes.soldier_card import SoldierCard
from game.gamedata.soldier_data import SoldierData, modifier_buffs


class Deck(CardAreaNode):
    player_hand:CardAreaNode

    def __init__(self, position:tuple, parent:Node, context:dict) -> None:
        super().__init__(position, (CardNode.width, CardNode.height), parent, context)
        for i in range(10):
            new_card = ModifierCard(position, self, context, modifier_buffs[i//2])
            self.add_card(new_card)
        for i in range(40):
            stats = SoldierData(i%10, i//10)
            new_card = SoldierCard(position, self, context, stats)
            self.add_card(new_card)
        self.back_texture = pg.image.load('assets/carte_back.png').convert_alpha()
        #self.back_texture = pg.image.load(resources.image('carte_back.png')).convert_alpha()

    def draw(self, display: pg.Surface, context:dict):
        top_card_offset = min(len(self.children), 32)
        if len(self.children) > 0:
            # The white part below the card
            pg.draw.rect(display, (188, 188, 188),
                pg.Rect(
                    self.rect.x,
                    self.rect.y+CardNode.height - top_card_offset-6,
                    CardNode.width, top_card_offset + 6)
            )
            # pygame.draw.rect(screen, (0, 255, 8*16+8),
            #     pygame.Rect(self.x, self.y - top_card_offset, Card.width, Card.height)
            # )

            # The actual texture
            display.blit(self.back_texture, (self.rect.x,self.rect.y-top_card_offset))
        return []

    def shuffle(self, random: Random):
        random.shuffle(self.children)

    def add_card(self, card: CardNode) -> bool:
        self.children.append(card)
        return True

    def transfer_top_card_to_area(self, area):
        card = self.pop_card()
        if not area.add_card(card):
            self.add_card(card)

    def on_mouse_down(self, action: pg.event.Event, context: dict) -> None | pg.event.Event:
        if len(self.children) == 0 or not self.can_be_interacted_with:
            return None
        self.transfer_top_card_to_area(self.player_hand)
        return super().on_mouse_down(action, context)
