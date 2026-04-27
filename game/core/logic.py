from __future__ import annotations
import pygame as pg

from .controls.mouse import Mouse
from .controls.keyboard import Keyboard
from .user_events import UserEvents

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game

class Logic():
    '''Handles the events'''

    def __init__(self, game:Game):
        #pg.key.set_repeat(250, 100)
        #When we use this, slow operations have make key events continue firing
        
        self.mouse = Mouse()
        self.keyboard = Keyboard()

        self.game = game

    def poll(self) -> list[pg.event.Event]:
        '''Polls for events and returns a list of actions'''
        actions:list[pg.event.Event] = []
        
        for event in pg.event.get():
            action:None|pg.event.Event = None
            
            match event.type:
                case pg.QUIT:
                    action = event
                case pg.KEYDOWN | pg.KEYUP:
                    action = self.keyboard.handle(event)
                case pg.MOUSEMOTION | pg.MOUSEBUTTONUP | pg.MOUSEBUTTONDOWN:
                    action = self.mouse.handle(event)
                case pg.WINDOWRESIZED | pg.WINDOWMOVED:
                    action = event
                case _:
                    pass
            
            #if an event is of importance, we store it in the list and return it for game to handle them
            if action:
                actions.append(action)

        return actions