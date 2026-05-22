from __future__ import annotations
import pygame as pg

from .cards import SoldierCard

class Character():
    '''represents an entity on the board'''

    def __init__(self, position:tuple, id:int):
        self.position = position
        self.id = id

class SoldierCharacter(Character):
    '''represents a soldier on the board'''

    def __init__(self, position:tuple, card:SoldierCard):
        self.card = card
        self.data = card.data
        super().__init__(position, card.id)

class PlayerCharacter(Character):
    '''represents a player on the board'''

    def __init__(self, position:tuple, suit:int):
        super().__init__(position, -suit)
        self.card = SoldierCard(-suit, SoldierCard.WEAPON_MAIN, suit)
        self.data = self.card.data