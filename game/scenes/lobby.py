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

        self.startButton = TextButtonNode('READY', 'title', 50, 'red', 'black', (50, 60), 'RELATIVE_CENTERED', self, self.context)
        self.startButton.mouseUpFunc = self.be_ready
        #basic button to start up a game

    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions and gives back an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case pg.QUIT:
                self.typeNext = Scene.QUIT
            case UserEvents.SCENE_OPEN_SETTINGS:
                self.typeNext = Scene.SETTINGS
            case UserEvents.DRAG_START | UserEvents.DRAGGING | UserEvents.DRAG_END:
                answer = self.handle_drag(action)
            case pg.MOUSEBUTTONDOWN | pg.MOUSEBUTTONUP | pg.MOUSEMOTION:
                answer = self.handle_mouse(action)
            case _:
                pass
        self.pointer.handle(action, self.context)
        return answer

    def be_ready(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''start the game'''
        
        return pg.event.Event(UserEvents.PLAYER_READY_LOCAL)
