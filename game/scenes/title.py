from __future__ import annotations
import pygame as pg

from ..core.user_events import UserEvents
from ..core.scene import Scene

from ..nodes.pointer import PointerNode
from ..nodes.border import BorderNode
from ..nodes.text import TextNode
from ..nodes.textbutton import TextButtonNode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Game
    from ..core.screen import Screen

class TitleScene(Scene):
    '''scene used for the title screen'''

    def __init__(self, game:Game, screen:Screen):
        super().__init__(game, screen)

        self.type = Scene.TITLE
        self.typeNext = Scene.TITLE

        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        #borders of the screen
        
        self.titleCaption = TextNode('SLIDESWIPE', 'title', 100, 'red', 'black', (50, 25), 'RELATIVE_CENTERED', self, self.context)

        startButton = TextButtonNode('JOUER', 'title', 50, 'red', 'black', (50, 50), 'RELATIVE_CENTERED', self, self.context)
        startButton.mouseUpFunc = self.start_lobby
        
        settingsButton = TextButtonNode('PARAMETRES', 'title', 50, 'red', 'black', (50, 65), 'RELATIVE_CENTERED', self, self.context)
        settingsButton.mouseUpFunc = self.open_settings

        quitButton = TextButtonNode('QUITTER', 'title', 50, 'red', 'black', (50, 80), 'RELATIVE_CENTERED', self, self.context)
        quitButton.mouseUpFunc = self.close_game
        #main buttons
    
    def start_lobby(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to go to the lobby'''
        self.typeNext = Scene.LOBBY
        return None
    
    def open_settings(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to open settings'''
        self.typeNext = Scene.SETTINGS
        return None
    
    def close_game(self, action:pg.event.Event, context:dict) -> None:
        '''button function to quit the game'''
        self.typeNext = Scene.QUIT
        return None
