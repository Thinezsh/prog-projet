from __future__ import annotations
import pygame as pg
from ..core.scene import Scene
from ..nodes.pointer import PointerNode
from ..nodes.text import TextNode
from ..nodes.textbutton import TextButtonNode
from ..nodes.box import BoxNode
from ..nodes.background import BackgroundBlurNode
from ..nodes.border import BorderNode
from ..core.user_events import UserEvents
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Game
    from ..core.screen import Screen

class SettingsScene(Scene):
    '''settings screen'''

    def __init__(self, game:Game, screen:Screen):
        super().__init__(game, screen)

        self.type = Scene.TYPES['SETTINGS']
        self.typeNext = Scene.TYPES['SETTINGS']

        self.callbackScene = 'GAMEPLAY'

        self.pointer = PointerNode(self, self.context)

        settingsContainer = BoxNode((50, 50), 'RELATIVE_CENTERED', (330, 400), 'ABSOLUTE', self, self.context)
        
        title = TextNode('PARAMETRES', 'title', 60, 'red', None, (50, 10), 'RELATIVE_CENTERED', settingsContainer, self.context)

        resumeButton = TextButtonNode('RESUMER LA PARTIE', 'title', 40, 'red', 'black', (50, 30), 'RELATIVE_CENTERED', settingsContainer, self.context)
        resumeButton.mouseUpFunc = self.close_settings

        aspectRatioButton = TextButtonNode("FORMAT D'IMAGE", 'title', 40, 'red', 'black', (50, 50), 'RELATIVE_CENTERED', settingsContainer, self.context)
        aspectRatioButton.mouseUpFunc = self.toggle_aspect_ratio
        
        fullscreenButton = TextButtonNode('PLEIN ECRAN', 'title', 40, 'red', 'black', (50, 70), 'RELATIVE_CENTERED', settingsContainer, self.context)
        fullscreenButton.mouseUpFunc = self.toggle_fullscreen

        quitButton = TextButtonNode('QUITTER', 'title', 40, 'red', 'black', (50, 90), 'RELATIVE_CENTERED', settingsContainer, self.context)
        quitButton.mouseUpFunc = self.quit_game

        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        
        self.background = BackgroundBlurNode(self.display, self, self.context)
        #backgroundLeftBorder = BorderNode(1, self.background, self.context)
        #backgroundRightBorder = BorderNode(0, self.background, self.context)
    
    def restart_scene(self, screen:Screen) -> None:
        self.context['mousePos'] = pg.mouse.get_pos()
        self.pointer.position = self.context['mousePos']
        self.background.set_background(self.rect, self.display)
        super().restart_scene(screen)
        return None

    def quit_game(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        if self.callbackScene == self.TYPES['TITLE']:
            self.typeNext = self.TYPES['QUIT']
        else:
            self.typeNext = self.TYPES['TITLE']
        return None
    
    def toggle_aspect_ratio(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        return pg.event.Event(UserEvents.TOGGLE_ASPECT_RATIO)

    def toggle_fullscreen(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        return pg.event.Event(UserEvents.TOGGLE_FULLSCREEN)
    
    def close_settings(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        self.typeNext = self.callbackScene
        return None
    
    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions and gives back an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case pg.QUIT:
                self.typeNext = Scene.TYPES['QUIT']
            case UserEvents.OPEN_SETTINGS:
                self.typeNext = Scene.TYPES['TITLE']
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
