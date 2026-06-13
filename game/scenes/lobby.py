from __future__ import annotations
import pygame as pg

from game.network.client_connection import ClientConnection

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

        self.player_count = 1

        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        #borders of the screen

        self.titleCaption = TextNode('LOBBY', 'title', 100, 'red', 'black', (50, 25), 'RELATIVE_CENTERED', self, self.context)
        #title

        self.game.connection = ClientConnection()

        self.players_text = TextNode("Are we even connected?", 'title', 10, "white", "black", (50,80),'RELATIVE_CENTERED', self, self.context)

        self.ready_button = TextButtonNode('READY', 'title', 50, 'red', 'black', (50, 60), 'RELATIVE_CENTERED', self, self.context)
        self.ready_button.mouseUpFunc = self.send_ready_signal
        # self.start_button = TextButtonNode('START', 'title', 50, 'red', 'black', (50, 60), 'RELATIVE_CENTERED', self, self.context)
        # self.start_button.mouseUpFunc = self.start_game
        #basic button to start up a game

    def handle(self, action: pg.event.Event) -> None | pg.event.Event:
        if action.type == UserEvents.SERVER_MESSAGE:
            self.handle_server_message(action.dict)
        else:
            return super().handle(action)

    def handle_server_message(self, packet:dict):
        match packet["command"]:
            case "game_ready":
                self.start_game(None, {})
            case "player_joined":
                self.player_count += 1
            case "player_left":
                self.player_count -= 1
                self.players_text.text = f"{self.player_count} player(s) connected"
        self.players_text.text = f"{self.player_count} player(s) connected"
        self.players_text.refresh_text()

    def send_ready_signal(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        self.game.connection.sendMsg({"command":"start_ready"})
        self.ready_button.mainColor = pg.Color("green")
        self.ready_button.refresh_text()

    def start_game(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''start the game'''
        self.typeNext = Scene.GAMEPLAY
        return None
