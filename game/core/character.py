from __future__ import annotations
import pygame as pg

from .cards import SoldierCard

class Character():
    '''represents an entity on the board'''

    def __init__(self, position:tuple):
        self.position = position

class SoldierCharacter(Character):
    '''represents a soldier on the board'''

    def __init__(self, position:tuple, card:SoldierCard):
        super().__init__(position)
        self.card = card
        self.data = card.data
        self.id = card.id

class PlayerCharacter(Character):
    '''represents a player on the board'''

    def __init__(self, position:tuple, index:int, team_id:int):
        super().__init__(position)
        self.card = SoldierCard(-1, SoldierCard.WEAPON_MAIN, index, team_id)
        self.data = self.card.data
        self.id = -1
