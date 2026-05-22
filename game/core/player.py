from __future__ import annotations
import pygame as pg

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .dealer import Hand
    from .character import Character

class Player():
    '''contains a hand and a character'''

    team_id = -1
    numPlayersCreated = 0

    def __init__(self):
        self.hand:Hand = None
        self.character:Character = None
        self.team_id = Player.numPlayersCreated
        Player.numPlayersCreated += 1
