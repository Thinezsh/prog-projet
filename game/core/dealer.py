from __future__ import annotations
import pygame as pg

from .cards import Card

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game

class Player():
    '''contains a player's cards, buffs, etc'''
    
    def __init__(self):
        cards:Card = []

class Deck():
    '''is deck'''
    
    cards:Card = []

    def shuffle() -> None:
        raise NotImplementedError('get to shuffling')

class Dealer():
    '''takes care of players' cards'''

    deck = Deck()
    player:list[Player] = []

    def __init__(self, parent:Game):
        self.gameObject = parent

    def handle(action:pg.event.Event) -> None|pg.event.Event:
        raise NotImplementedError('GET TO IT TOO')
