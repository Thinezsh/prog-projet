from __future__ import annotations
import pygame as pg

from ..core.board import Board
from ..core.user_events import UserEvents
from ..core.scene import Scene

#from game.nodes.card import CardNode
#from game.nodes.soldier_card import SoldierCard
#from game.gamedata.soldier_data import SoldierData

from ..nodes.button import ButtonNode
from ..nodes.pointer import PointerNode
from ..nodes.group import GroupNode
from ..nodes.box import BoxNode
from ..nodes.fps import FPSNode
from ..nodes.border import BorderNode
from ..nodes.board import BoardNode
from ..nodes.text import TextNode
from ..nodes.hand import HandNode
from ..nodes.deck import DeckNode
#from ..nodes.card_interface import PlayerCardInterface
#from game.nodes.group_manager import CardGroupManager

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Game
    from ..core.screen import Screen
    from ..core.node import Node

class GameScene(Scene):
    '''scene used for gameplay'''
    def __init__(self, game:Game, screen:Screen):
        super().__init__(game, screen)
        self.type = Scene.GAMEPLAY
        self.typeNext = Scene.GAMEPLAY

        self.context['sizeGrid'] = (1, 1)
        self.context['sizeImg'] = (16, 16)

        self.pointer = PointerNode(self, self.context)
        #create a pointer for the user
        
        sideBar = GroupNode((8, 8), 'ABSOLUTE_TOP_RIGHT', (32, 158), 'ABSOLUTE', self, self.context)
        
        parameters = ButtonNode(16, (0, 0), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        parameters.mouseUpFunc = self.SCENE_OPEN_SETTINGS
        
        self.mapZoomIn = ButtonNode(8, (0, 42), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        self.mapZoomOut = ButtonNode(10, (0, 84), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        self.mapReset = ButtonNode(18, (0, 126), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        #create a sidebar which contains navigation buttons
        #functions tied later due to ordering

        fpscounter = FPSNode('title', 40, 'red', 'black', (0, 0), 'ABSOLUTE_TOP_LEFT', self, self.context)
        #basic fps counter
        
        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        #borders of the screen

        self.boardAvatar:BoardNode = BoardNode((1, 1), (16, 16), self, self.context)
        #represents the map

        turnCounter = TextNode('YOUR TURN!', 'main', 30, 'red', 'black', (50,5), 'RELATIVE_CENTERED', self.boardAvatar, self.context)

        self.playerLocalHandZone = BoxNode('black', 'red', (0, 0), 'ABSOLUTE_BOTTOM_CENTER', (100, 33), 'RELATIVE', self, self.context)

        self.playerLocalHand = HandNode((10, 0), 'ABSOLUTE_BOTTOM_LEFT', (75, 90), 'RELATIVE', self.playerLocalHandZone, self.context)

        self.deck = DeckNode((3, 10), 'RELATIVE_TOP_RIGHT', self.playerLocalHandZone, self.context)

        '''self.player1CardHandGroup = GroupNode((0, 50), 'ABSOLUTE_BOTTOM_CENTER', (100, 25), 'RELATIVE', self, self.context)
        
        self.player_1_interface = PlayerCardInterface(
            (0,0), self.plyr1group, self.context, self.rand
        )
        self.player_2_interface = PlayerCardInterface(
            (0,-64), self, self.context, self.rand, False
        )
        self.group_manager = CardGroupManager(
            (0, 200), self, self.context, self.rand
        )
        self.player_1_interface.card_area.on_reordered.append(self.group_manager.update_bonus_from_area)'''
    
    def refresh(self, screen:Screen) -> None:
        '''update mouse position, start up board and dealer properly, now that we have values'''
        super().refresh(screen)
        self.context['mousePos'] = pg.mouse.get_pos()
        self.pointer.position = self.context['mousePos']

        self.children.remove(self.boardAvatar)
        self.boardAvatar = BoardNode(self.context['sizeGrid'], self.context['sizeImg'], self, self.context)
        self.boardAvatar.set_map(self.context['dataImg'], self.context)
        #Every time we open this scene, we might be starting a new game with a new board.
        #We need to remove the old board and replace it

        self.playerLocalHand.set_hand(self.context['playerLocalHand'], self.context)
        #Every time we open a new game, we will have a new hand to create and use

        self.mapZoomIn.mouseUpFunc = self.boardAvatar.zoom_in
        self.mapZoomOut.mouseUpFunc = self.boardAvatar.zoom_out
        self.mapReset.mouseUpFunc = self.boardAvatar.reset_zoom

    def SCENE_OPEN_SETTINGS(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to open the settings screen'''
        self.typeNext = Scene.SETTINGS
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
