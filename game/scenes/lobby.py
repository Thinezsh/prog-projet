from __future__ import annotations
import pygame as pg

from ..core.user_events import UserEvents
from ..core.scene import Scene

from ..nodes.border import BorderNode
from ..nodes.pointer import PointerNode
from ..nodes.text import TextNode
from ..nodes.textbutton import TextButtonNode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Game
    from ..core.screen import Screen

class LobbyScene(Scene):
    '''scene used for the title screen'''

    def __init__(self, game:Game, screen:Screen):
        super().__init__(game, screen)

        self.type = Scene.LOBBY
        self.typeNext = Scene.LOBBY

        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        #borders of the screen
        
        self.titleCaption = TextNode('LOBBY', 'title', 100, 'red', 'black', (50, 25), 'RELATIVE_CENTERED', self, self.context)
        #title

        startButton = TextButtonNode('START', 'title', 50, 'red', 'black', (50, 60), 'RELATIVE_CENTERED', self, self.context)
        startButton.mouseUpFunc = self.start_game
        #basic button to start up a game

    def start_game(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''start the game'''
        self.typeNext = Scene.GAMEPLAY
        return None
