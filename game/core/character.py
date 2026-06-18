from __future__ import annotations
import pygame as pg

from .cards import SoldierCard

class Character():
    '''represents an entity on the board'''

    def __init__(self, position:tuple, id:int):
        self.position = position
        self.id = id
        self.actionnable = True

class SoldierCharacter(Character):
    '''represents a soldier on the board'''

    def __init__(self, position:tuple, card:SoldierCard):
        self.card = card
        self.data = card.data
        super().__init__(position, card.id)

class PlayerCharacter(Character):
    '''represents a player on the board'''

    def __init__(self, position:tuple, index:int, team_id:int):
        super().__init__(position, -team_id)
        self.card = SoldierCard(-team_id-1, SoldierCard.WEAPON_MAIN, index, team_id)
        self.data = self.card.data
