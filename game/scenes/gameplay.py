from __future__ import annotations
from random import Random
from time import time
import pygame as pg

from game.nodes.bot import BotNode
from game.nodes.card import CardNode
from game.nodes.card_interface import PlayerCardInterface
from game.nodes.group_manager import CardGroupManager
from game.nodes.soldier_card import SoldierCard
from game.gamedata.soldier_data import SoldierData
from ..core.scene import Scene
from ..nodes.button import ButtonNode
from ..nodes.pointer import PointerNode
from ..nodes.group import Alignments, GroupNode
from ..nodes.fps import FPSNode
from ..nodes.border import BorderNode
from ..core.board import Board
from ..nodes.board import BoardNode
from ..core.user_events import UserEvents
from ..nodes.text import TextNode
from ..core.node import Node
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Game
    from ..core.screen import Screen

class GameScene(Scene):
    '''scene used for gameplay'''
    def __init__(self, game:Game, screen:Screen, board:Board):
        super().__init__(game, screen)

        self.type = Scene.TYPES['GAMEPLAY']
        self.typeNext = Scene.TYPES['GAMEPLAY']

        self.pointer = PointerNode(0, (0,0), self, self.context)
        sideBar = GroupNode(1, (40,8), (32, 158), self, self.context)
        parameters = ButtonNode(16, (0, 0), sideBar, self.context)
        mapZoomIn = ButtonNode(8, (0, 42), sideBar, self.context)
        mapZoomOut = ButtonNode(10, (0, 84), sideBar, self.context)
        mapReset = ButtonNode(18, (0, 126), sideBar, self.context)
        fpscounter = FPSNode("red", "black", (0,0), self, self.context)
        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        center = ((self.rect.size[0]-board.imgSize[0])>>1, (self.rect.size[1]-board.imgSize[1])>>1)

        self.rand = Random()
        self.rand.seed(int(time()*100))

        self.plyr1group = GroupNode(Alignments.BOTTOM_CENTER, (0, -64), (screen.get_rect().w, int(64*3.5)), self, self.context)
        self.plyr2group = GroupNode(Alignments.TOP_CENTER, (0,0), (screen.get_rect().w, int(64*3.5)), self, self.context)

        self.player_1_interface = PlayerCardInterface(
            (0,0), self.plyr1group, self.context, self.rand
        )
        self.player_2_interface = PlayerCardInterface(
            (0,-64), self.plyr2group, self.context, self.rand, False
        )
        self.bot = BotNode(self, self.context, self.player_2_interface)
        self.group_manager = CardGroupManager(
            (0, 200), self, self.context, self.rand
        )
        self.bot.group_manager = self.group_manager
        self.player_1_interface.card_area.on_reordered.append(self.group_manager.update_bonus_from_area)
        self.player_1_interface.ready.append(self.sortstate_player_ready)


        self.boardAvatar = BoardNode(center, board.gridSize, board.imgSize, self, self.context)

        #parameters.mouseDownFunc = ...
        mapZoomIn.mouseDownFunc = self.boardAvatar.zoom_in
        mapZoomOut.mouseDownFunc = self.boardAvatar.zoom_out
        mapReset.mouseDownFunc = self.boardAvatar.reset_zoom

        debugText = TextNode("TEST2", "red", "black", (0,0), self.boardAvatar, self.context)


    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions and gives back an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case pg.QUIT:
                self.typeNext = Scene.TYPES['QUIT']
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
                previously_hovered:Node|Scene = self.context.get('activeElement')
                newly_hovered:Node|Scene = self.get_element(action.pos)
                self.context['mousePos'] = action.pos
                if newly_hovered != previously_hovered:
                    self.context['activeElement'] = newly_hovered
                    previously_hovered.on_mouse_exit(self.context)
                    newly_hovered.on_mouse_enter(self.context)
                answer = previously_hovered.on_mouse_move(action, self.context)
            case _:
                pass
        return answer


    def sortstate_player_ready(self, player:PlayerCardInterface):
        print("Received ready!")
        if player == self.player_1_interface and hasattr(self, "bot"):
            self.bot.reorder_cards()
            self.player_2_interface.card_area.flip_area()
            self.group_manager.update_bonus_from_area(self.player_2_interface.card_area.check_combinations())
        else:
            print("not right...")
