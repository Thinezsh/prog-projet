from __future__ import annotations
import pygame as pg

from ..controls.mouse import Mouse
from ..controls.keyboard import Keyboard
from .user_events import UserEvents
from .client import Client

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game

class Logic():
    '''Handles the events'''

    def __init__(self, game:Game):
        #pg.key.set_repeat(250, 100)
        #When we use this, slow operations make key events continue firing

        self.mouse = Mouse()
        self.keyboard = Keyboard()
        self.client:Client|None = None
        self.isClientActive = False
        self.isClientReady = False  #used for making client run every other frame
        self.isClientConnected = False
        self.hasClientReadied = False

        self.game = game

    def start_client(self) -> None:
        '''start the client logic'''
        self.client = Client(False)
        self.client.state = Client.STATE_SEARCHING
        self.isClientActive = True
        self.isClientConnected = False
        self.hasClientReadied = False
        return
    
    def stop_client(self) -> None:
        '''stop the client instance'''
        if self.client != None:
            self.client.close_network()
        self.client = None
        self.isClientActive = False
        self.hasClientReadied = False
        return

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
                case pg.WINDOWRESIZED | pg.WINDOWMOVED | pg.VIDEORESIZE:
                    action = event
                case _:
                    pass
            
            #if an event is of importance, we store it in the list and return it for game to handle them
            if action:
                actions.append(action)

        if self.isClientActive == True and self.client != None:
            
            if self.isClientReady == True:
                try:
                    self.client.run()
                    actions += self.client.inbox.copy()
                    self.client.inbox.clear()

                except (KeyboardInterrupt, RuntimeError):
                    print("Exiting...")
                    self.stop_client()
                    actions.append(pg.event.Event(UserEvents.NETWORK_ERROR))
            #Make the internet run half as often as the game
            
            self.isClientReady = not self.isClientReady

        return actions
