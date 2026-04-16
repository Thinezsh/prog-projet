from __future__ import annotations
import pygame as pg
from .controls.mouse import Mouse
from .controls.keyboard import Keyboard
from .user_events import UserEvents
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .game import Game

class Logic():
    """
    Handles the events
    """

    def __init__(self, game:Game):
        #pg.key.set_repeat(250, 100)
            #When we use this, slow operations, like making the game fullscreen, will make key events continue firing
            #Set a key to fullscreen, and we go in an unbreakable loop
        
        self.mouse = Mouse()
        self.keyboard = Keyboard()

        self.game = game

    def poll(self) -> list[pg.event.Event]:
        '''Polls for events and returns a list of instructions'''
        instructions:list[pg.event.Event] = []
        
        for event in pg.event.get():
            instruction:None|pg.event.Event = None
            
            match event.type:
                case pg.QUIT:
                    instruction = event
                case pg.KEYDOWN | pg.KEYUP:
                    instruction = self.keyboard.handle(event)
                case pg.MOUSEMOTION | pg.MOUSEBUTTONUP | pg.MOUSEBUTTONDOWN:
                    instruction = self.mouse.handle(event)
                case pg.WINDOWRESIZED | pg.WINDOWMOVED:# | pg.WINDOWFOCUSGAINED | pg.WINDOWFOCUSLOST:
                    instruction = event
                #case pg.USEREVENT:
                #    pass
                case _:
                    pass
            
            if instruction:
                instructions.append(instruction)

        return instructions
    
    """def dispatch(self, event:pg.event) -> pg.event.Event:
        '''Takes an event and returns an instruction'''
        instruction:pg.event.Event = pg.event.Event(pg.NOEVENT)
        match event.type:
            case pg.QUIT:
                instruction = event
            case pg.KEYDOWN | pg.KEYUP:
                instruction = self.keyboard.handle(event)
            case pg.MOUSEMOTION | pg.MOUSEBUTTONUP | pg.MOUSEBUTTONDOWN:
                instruction = self.mouse.handle(event)
            case pg.WINDOWRESIZED | pg.WINDOWMOVED:# | pg.WINDOWFOCUSGAINED | pg.WINDOWFOCUSLOST:
                instruction = event
            case pg.USEREVENT:
                pass
            case _:
                pass
        return instruction"""
