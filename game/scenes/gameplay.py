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
        self.context['sizeImg'] = (16, 16)  #updated through self.refresh()
        self.context['cardSpacing'] = 10    #updated through hand.reset_layout()
        self.context['deckPosition'] = (0, 0)
        self.context['tileWidth'] = 10
        self.context['boardRenderSurface'] = None

        sideBar = GroupNode((8, 8), 'ABSOLUTE_TOP_RIGHT', (32, 190), 'ABSOLUTE', self, self.context)

        parameters = ButtonNode(16, (0, 0), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        parameters.mouseUpFunc = self.open_settings

        self.mapZoomIn = ButtonNode(8, (0, 42), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        self.mapZoomOut = ButtonNode(10, (0, 84), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        self.mapReset = ButtonNode(18, (0, 126), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        #create a sidebar which contains navigation buttons
        #functions tied later due to ordering

        self.endBoardPhase = ButtonNode(26, (0, 158), 'ABSOLUTE_TOP_LEFT', sideBar, self.context)
        self.endBoardPhase.mouseUpFunc = self.ready_phase_board

        fpscounter = FPSNode('title', 40, 'red', 'black', (0, 0), 'ABSOLUTE_TOP_LEFT', self, self.context)
        #basic fps counter

        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        #borders of the screen

        self.boardAvatar = BoardNode((1, 1), (16, 16), self, self.context)
        #represents the map

        self.status = TextNode('YOUR TURN!', 'main', 30, 'red', 'black', (50,5), 'RELATIVE_CENTERED', self.boardAvatar, self.context)

        self.playerLocalHandZone = BoxNode('black', 'red', (0, 0), 'ABSOLUTE_BOTTOM_CENTER', (100, 33), 'RELATIVE', self, self.context)

        self.cardButtonsZone = GroupNode((77, 10), 'RELATIVE', (32, 128), 'ABSOLUTE', self.playerLocalHandZone, self.context)
        
        self.discardButton = ButtonNode(24, (0, 0), 'ABSOLUTE_TOP_LEFT', self.cardButtonsZone, self.context)
        self.discardButton.mouseUpFunc = self.discard_cards
        
        self.endCardPhaseButton = ButtonNode(26, (0, 32), 'ABSOLUTE_TOP_LEFT', self.cardButtonsZone, self.context)
        self.endCardPhaseButton.mouseUpFunc = self.ready_phase_card

        self.consumeButton = ButtonNode(28, (0, 64), 'ABSOLUTE_TOP_LEFT', self.cardButtonsZone, self.context)
        self.consumeButton.mouseUpFunc = self.consume

        self.summonButton = ButtonNode(30, (0, 96), 'ABSOLUTE_TOP_LEFT', self.cardButtonsZone, self.context)
        self.summonButton.mouseUpFunc = self.summon

        self.playerLocalHand = HandNode((15, 15), 'ABSOLUTE_BOTTOM_LEFT', (75, 90), 'RELATIVE', self.playerLocalHandZone, self.context)

        self.deck = DeckNode((3, 3), 'RELATIVE_TOP_RIGHT', self.playerLocalHandZone, self.context)

    def refresh(self, screen:Screen) -> None:
        '''update mouse position, start up board and dealer properly, now that we have values'''
        super().refresh(screen)

        self.children.remove(self.boardAvatar)
        self.boardAvatar = BoardNode(self.context['sizeGrid'], self.context['sizeImg'], self, self.context)
        self.boardAvatar.set_map(self.context['playerBoard'], self.context)
        #Every time we open this scene, we might be starting a new game with a new board.
        #We need to remove the old board and replace it

        self.playerLocalHand.set_hand(self.context['playerLocalHand'], self.context)
        #Every time we open a new game, we will have a new hand to create and use

        self.mapZoomIn.mouseUpFunc = self.boardAvatar.zoom_in
        self.mapZoomOut.mouseUpFunc = self.boardAvatar.zoom_out
        self.mapReset.mouseUpFunc = self.boardAvatar.reset_zoom
        #tie all buttons to the new board object

        return None

    def open_settings(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to open the settings screen'''
        self.typeNext = Scene.SETTINGS
        return None

    def discard_cards(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button event to start discarding cards'''
        return pg.event.Event(UserEvents.CARD_DISCARD_REQUEST)

    def ready_phase_card(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button event to end card phase'''
        return pg.event.Event(UserEvents.CARD_PHASE_END_LOCAL)
    
    def ready_phase_board(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button event to end board phase'''
        return pg.event.Event(UserEvents.BOARD_PHASE_END_LOCAL)

    def consume(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''callback function fired from button'''
        return pg.event.Event(UserEvents.CARD_CONSUME_REQUEST)

    def summon(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''callback function fired from button'''
        return pg.event.Event(UserEvents.BOARD_SUMMON_REQUEST)

    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions and gives back an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case pg.QUIT:
                self.typeNext = Scene.QUIT
            case UserEvents.SCENE_OPEN_SETTINGS:
                self.typeNext = Scene.SETTINGS
            case UserEvents.SCENE_CARD_MOVE | UserEvents.CARD_MOVE_RESPONSE | UserEvents.CARD_DRAW_RESPONSE | UserEvents.CARD_DISCARD_REQUEST | UserEvents.CARD_DISCARD_RESPONSE | UserEvents.CARD_CONSUME_REQUEST | UserEvents.CARD_CONSUME_RESPONSE | UserEvents.BOARD_SUMMON_REQUEST:
                answer = self.playerLocalHand.handle(action, self.context)
            case UserEvents.BOARD_CLICK_RESPONSE | UserEvents.BOARD_MOVE_GET | UserEvents.BOARD_SUMMON_RESPONSE | UserEvents.BOARD_SUMMON_GET_FETCH:
                answer = self.boardAvatar.handle(action, self.context)
            case UserEvents.BOARD_PHASE_END_RESPONSE | UserEvents.BOARD_PHASE_END_GET_RESPONSE:
                self.boardAvatar.handle(action, self.context)
                self.playerLocalHand.handle(action, self.context)
            case UserEvents.DRAG_START | UserEvents.DRAGGING | UserEvents.DRAG_END:
                answer = self.handle_drag(action)
            case pg.MOUSEBUTTONDOWN | pg.MOUSEBUTTONUP | pg.MOUSEMOTION:
                answer = self.handle_mouse(action)
            case _:
                pass
        self.pointer.handle(action, self.context)
        return answer
