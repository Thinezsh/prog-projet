import pygame as pg

from game.core.node import Node

from game.nodes.card import CardNode
from game.nodes.soldier_card import SoldierCard

from game.gamedata.soldier_data import StatBuff

class ModifierCard(CardNode):
    stat_buff:StatBuff

    def __init__(self, position:tuple, parent:Node, context:dict, buff:StatBuff) -> None:
        self.stat_buff = buff
        super().__init__(position, parent, context)

    def apply_modifier(self, card:SoldierCard):
        card.soldier.apply_buff(self.stat_buff)

    def draw(self, display: pg.Surface, context:dict):
        super().draw(display, context)
        if self.selected:
            pg.draw.rect(display, (255,0,0), pg.Rect(
                self.rect.x+30,
                self.rect.y+self.height - 64,
                self.width-60,
                64
            ))
        return self.children

    def on_mouse_down(self, action: pg.event.Event, context: dict) -> None | pg.event.Event:
        rect = pg.Rect(self.rect.x+30, self.rect.y+self.rect.height - 64, self.rect.width-60, 64)
        if self.selected and self.is_pos_in_rect(context.get("mousePos"), rect):
            for card in self.card_list:
                if card.selected and card != self and issubclass(card.__class__, SoldierCard):
                    self.apply_modifier(card)
                    self.remove()
            return None
        return super().on_mouse_down(action, context)
