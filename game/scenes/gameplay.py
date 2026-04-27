from __future__ import annotations
import pygame as pg

from ..core.board import Board
from ..core.user_events import UserEvents
from ..core.scene import Scene

from ..nodes.button import ButtonNode 
from ..nodes.pointer import PointerNode 
from ..nodes.group import GroupNode 
from ..nodes.fps import FPSNode
from ..nodes.border import BorderNode
from ..nodes.board import BoardNode
from ..nodes.text import TextNode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Game
    from ..core.screen import Screen

class GameScene(Scene):
    '''scene used for gameplay'''
    def __init__(self, game:Game, screen:Screen, board:Board):
        super().__init__(game, screen)

        self.type = Scene.GAMEPLAY
        self.typeNext = Scene.GAMEPLAY

        self.pointer = PointerNode(self, self.context)
        #create a pointer for the user
        
        sideBar = GroupNode((8, 8), 'ABSOLUTE_TOP_RIGHT', (32, 158), 'ABSOLUTE', self, self.context)
        
        parameters = ButtonNode(16, (0, 0), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        parameters.mouseUpFunc = self.open_settings
        
        mapZoomIn = ButtonNode(8, (0, 42), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        mapZoomOut = ButtonNode(10, (0, 84), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        mapReset = ButtonNode(18, (0, 126), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        #create a sidebar which contains navigation buttons
        #functions tied later due to ordering

        fpscounter = FPSNode('title', 40, 'red', 'black', (0, 0), 'ABSOLUTE_TOP_LEFT', self, self.context)
        #basic fps counter
        
        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        #borders of the screen
        
        self.boardAvatar = BoardNode(board.gridSize, board.imgSize, self, self.context)
        #represents the map

        mapZoomIn.mouseUpFunc = self.boardAvatar.zoom_in
        mapZoomOut.mouseUpFunc = self.boardAvatar.zoom_out
        mapReset.mouseUpFunc = self.boardAvatar.reset_zoom

        #debugText = TextNode('TEST2', 'main', 30, 'red', 'black', (0,0), 'ABSOLUTE_TOP_LEFT', self.boardAvatar, self.context)
    
    def restart_scene(self, screen:Screen) -> None:
        '''update mouse position'''
        self.context['mousePos'] = pg.mouse.get_pos()
        self.pointer.position = self.context['mousePos']
        super().restart_scene(screen)

    def open_settings(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to open the settings screen'''
        self.typeNext = Scene.SETTINGS
        return None
    
    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions and gives back an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case pg.QUIT:
                self.typeNext = Scene.QUIT
            case UserEvents.OPEN_SETTINGS:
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
