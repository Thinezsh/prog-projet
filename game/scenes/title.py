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

        self.pointer = PointerNode(self, self.context)

        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        #borders of the screen
        
        self.titleCaption = TextNode('SLIDESWIPE', 'title', 100, 'red', 'black', (50, 25), 'RELATIVE_CENTERED', self, self.context)

        startButton = TextButtonNode('JOUER', 'title', 50, 'red', 'black', (50, 50), 'RELATIVE_CENTERED', self, self.context)
        startButton.mouseUpFunc = self.start_lobby
        
        settingsButton = TextButtonNode('PARAMETRES', 'title', 50, 'red', 'black', (50, 65), 'RELATIVE_CENTERED', self, self.context)
        settingsButton.mouseUpFunc = self.SCENE_OPEN_SETTINGS

        quitButton = TextButtonNode('QUITTER', 'title', 50, 'red', 'black', (50, 80), 'RELATIVE_CENTERED', self, self.context)
        quitButton.mouseUpFunc = self.close_game
        #main buttons

    def refresh(self, screen) -> None:
        '''update mouse position'''
        super().refresh(screen)
        self.context['mousePos'] = pg.mouse.get_pos()
        self.pointer.position = self.context['mousePos']
        return None
    
    def start_lobby(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to go to the lobby'''
        self.typeNext = Scene.LOBBY
        return None
    
    def SCENE_OPEN_SETTINGS(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to open settings'''
        self.typeNext = Scene.SETTINGS
        return None
    
    def close_game(self, action:pg.event.Event, context:dict) -> None:
        '''button function to quit the game'''
        self.typeNext = Scene.QUIT
        return None
    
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
    
    def handle_drag(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions related to dragging the mouse and returns an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case UserEvents.DRAG_START:
                answer = self.context.get('activeElement').on_drag_start(action, self.context)
                self.context['mouseState'] = 'DRAG'
            case UserEvents.DRAGGING:
                answer = self.context.get('activeElement').on_dragging(action, self.context)
                self.context['mousePos'] = action.pos
            case UserEvents.DRAG_END:
                answer = self.context.get('activeElement').on_drag_end(action, self.context)
                self.context['mouseState'] = 'IDLE'
            case _:
                pass
        return answer
    
    def handle_mouse(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions related to moving the mouse and returns an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case pg.MOUSEBUTTONDOWN:
                self.context['activeElement'] = self.get_element(action.pos)
                answer = self.context.get('activeElement').on_mouse_down(action, self.context)
                self.context['mouseState'] = 'ACTIVE'
            case pg.MOUSEBUTTONUP:
                answer = self.context.get('activeElement').on_mouse_up(action, self.context)
                self.context['activeElement'] = self.get_element(action.pos)
                self.context['mouseState'] = 'IDLE'
            case pg.MOUSEMOTION:
                self.context['activeElement'] = self.get_element(action.pos)
                self.context['mousePos'] = action.pos
            case _:
                pass
        return answer