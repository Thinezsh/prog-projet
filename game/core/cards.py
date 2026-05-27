from __future__ import annotations
import pygame as pg

from ..gamedata.soldier_data import StatBuff, SoldierData

from typing import TYPE_CHECKING
#if TYPE_CHECKING:
#    from .scene import Scene

class Card():
    '''template card'''

    def __init__(self, id:int, team_id:int):
        self.id = id
        self.team_id = team_id

class ModifierCard(Card):
    '''cards that can buff soldiers whenever grouped properly'''
    buffs = [
        StatBuff(1, -1, 0, 0),
        StatBuff(1, 0, 0, -1),
        StatBuff(0, 1, -1, 0),
        StatBuff(-1, 0, 1, 0),
        StatBuff(0, 0, -1, 1)
    ]

    def __init__(self, id:int, buff:int, team:int):
        super().__init__(id, team)
        self.stat_buff = ModifierCard.buffs[buff]

    def apply_modifier(self, card:SoldierCard) -> None:
        card.data.apply_buff(self.stat_buff)
        return None


class SoldierCard(Card):
    '''cards that can summon soldiers'''
    WEAPON_KNUCKLE = 0
    WEAPON_CLUB = 1
    WEAPON_DAGGER = 2
    WEAPON_AXE = 3
    WEAPON_LANCE = 4
    WEAPON_CHAINS = 5
    WEAPON_SLINGSHOT = 6
    WEAPON_BOW = 7
    WEAPON_FIRE = 8
    WEAPON_MEDIC = 9
    WEAPON_MAIN = 10

    SUIT_SPADES = 0
    SUIT_HEARTS = 1
    SUIT_CLUBS = 2
    SUIT_DIAMONDS = 3

    def __init__(self, id:int, weapon:int, suit:int, team_id:int):
        super().__init__(id, team_id)
        self.data = SoldierData(weapon)
        self.suit = suit
