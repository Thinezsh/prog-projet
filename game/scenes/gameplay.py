from __future__ import annotations
import pygame as pg
from ..core.scene import Scene
from ..core.nodes.button import ButtonNode 
from ..core.nodes.pointer import PointerNode 
from ..core.nodes.group import GroupNode 
from ..core.nodes.fps import FPSNode
from ..core.nodes.border import BorderNode 
from ..core.board import Board
from ..core.nodes.board import BoardNode
from ..core.user_events import UserEvents
from ..core.nodes.text import TextNode
from ..core.node import Node
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Game
    from ..core.screen import Screen

class GameScene(Scene):
    def __init__(self, game:Game, screen:Screen, board:Board):
        super().__init__(game, screen)

        self.pointer = PointerNode(0, (0,0), self)
        sideBar = GroupNode(1, (40,8), (32, 158), self)
        parameters = ButtonNode(16, (0, 0), sideBar)
        mapZoomIn = ButtonNode(8, (0, 42), sideBar)
        mapZoomOut = ButtonNode(10, (0, 84), sideBar)
        mapReset = ButtonNode(18, (0, 126), sideBar)
        fpscounter = FPSNode("red", "black", (0,0), self)
        leftBorder = BorderNode(1, self)
        rightBorder = BorderNode(0, self)
        self.boardAvatar = BoardNode(((self.rect.size[0]-board.imgSize[0])>>1, (self.rect.size[1]-board.imgSize[1])>>1), board.gridSize, board.imgSize, self)

        parameters.mouseDownFunc = lambda instruction : print('SETTINGS!')
        mapZoomIn.mouseDownFunc = self.boardAvatar.zoom_in
        mapZoomOut.mouseDownFunc = self.boardAvatar.zoom_out
        mapReset.mouseDownFunc = self.boardAvatar.reset_zoom

        debugText = TextNode("TEST2", "red", "black", (0,0), self.boardAvatar)
    
    def handle(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''Handles instructions and gives back an answer'''
        answer:None|pg.event.Event = None
        match instruction.type:
            case pg.QUIT:
                self.nextScene = None
            case UserEvents.DRAG_START | UserEvents.DRAGGING | UserEvents.DRAG_END:
                answer = self.handle_drag(instruction)
            case pg.MOUSEBUTTONDOWN | pg.MOUSEBUTTONUP | pg.MOUSEMOTION:
                answer = self.handle_mouse(instruction)
            case _:
                pass
        self.pointer.handle(instruction, self.activeElement)
        return answer
    
    def handle_drag(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''Handles instructions related to dragging the mouse and returns an answer'''
        answer:None|pg.event.Event = None
        match instruction.type:
            case UserEvents.DRAG_START:
                answer = self.activeElement.on_drag_start(instruction)
            case UserEvents.DRAGGING:
                answer = self.activeElement.on_dragging(instruction)
            case UserEvents.DRAG_END:
                answer = self.activeElement.on_drag_end(instruction)
            case _:
                pass
        return answer
    
    def handle_mouse(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''Handles instructions related to moving the mouse and returns an answer'''
        answer:None|pg.event.Event = None
        match instruction.type:
            case pg.MOUSEBUTTONDOWN:
                self.activeElement = self.get_element(instruction.pos)
                answer = self.activeElement.on_mouse_down(instruction)
            case pg.MOUSEBUTTONUP:
                answer = self.activeElement.on_mouse_up(instruction)
                self.activeElement = self.get_element(instruction.pos)
            case pg.MOUSEMOTION:
                self.activeElement = self.get_element(instruction.pos)
            case _:
                pass
        return answer
