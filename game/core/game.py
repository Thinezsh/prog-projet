from __future__ import annotations
import pygame as pg
import pygame.freetype
from random import Random
from time import time

from .screen import Screen
from .board import Board
from .logic import Logic
from .scene import Scene
from .player import Player
from .dealer import Dealer
from .user_events import UserEvents

from ..scenes.gameplay import GameScene
from ..scenes.settings import SettingsScene
from ..scenes.lobby import LobbyScene
from ..scenes.title import TitleScene

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .scene import Scene

class Game:
    '''Keeps track of the screen, the logic(mouse, keyboard), and the current scene'''

    FPS_TARGET = 60

    def __init__(self):
        print('Starting...')    #TODO: Make this more interesting

        pg.init()

        self.clock = pg.time.Clock()
        self.tick = 0
        self.dt = 1.0                           #global time attributes

        self.players:list[Player] = []
        self.numPlayers = 0
        self.turn = 0
        self.get_turn = lambda : self.turn
        self.playerLocalIndex = 0               #this points to us in the list

        self.random = Random()
        self.seed = 1234
        self.random.seed(self.seed)

        self.sizeGrid = (16, 16)
        self.sizeImg = (512, 512)               #template sizes to modify when starting game

        self.screen = Screen(self)
        self.logic = Logic(self)
        self.board:Board = None
        self.dealer:Dealer = None
        #board and dealer are to be replaced whenever we start a game

        self.sceneList:dict[int, Scene] = {     #create and store every relevant scene to keep around and open whenever necessary
            Scene.TITLE: TitleScene(self, self.screen),
            Scene.GAMEPLAY: GameScene(self, self.screen),
            Scene.SETTINGS: SettingsScene(self, self.screen),
            Scene.LOBBY: LobbyScene(self, self.screen)
        }

        self.scene = self.sceneList[Scene.TITLE]    #Start off on the title screen
        self.scene.refresh(self.screen)

    def run(self) -> None:
        "updates and draws game in an unending loop"

        while True:
            actions = self.logic.poll()
            self.handle_all(actions)
            #takes and handle all events

            if self.scene.typeNext == Scene.QUIT:
                break
                #if the user wants to quit the game in one way or another, break the infinite loop
            elif self.scene.typeNext != self.scene.type:
                self.handle_scene_transition()
                #the game switches scenes

            self.scene.run(self.dt)
            #update the scene

            self.scene.draw()
            pg.display.flip()
            #draw the scene

            self.dt = self.clock.tick(Game.FPS_TARGET)
            self.tick += 1
            #wait for next tick

        pg.quit()
        #if loop is broken, stop the program

    def handle_all(self, actions:list[pg.event.Event]) -> None:
        '''iterates over and handles all actions'''
        for action in actions:
            self.handle(action)

        return None

    def handle(self, action:pg.event.Event) -> None:
        '''handles action recursively'''
        answer:None|pg.event.Event = None

        match action.type:
            #events handled by the scene
            case pg.QUIT:
                answer = self.scene.handle(action)
            case UserEvents.DRAG_START | UserEvents.DRAGGING | UserEvents.DRAG_END:
                answer = self.scene.handle(action)
            case pg.MOUSEBUTTONDOWN | pg.MOUSEBUTTONUP | pg.MOUSEMOTION:
                answer = self.scene.handle(action)
            case UserEvents.SCENE_OPEN_SETTINGS:
                answer = self.scene.handle(action)

            #events handled by the screen
            case UserEvents.TOGGLE_FULLSCREEN | pg.WINDOWRESIZED | pg.WINDOWMOVED | pg.VIDEORESIZE:
                answer = self.screen.handle(action)
                self.scene.reset_layout(self.screen)
            case UserEvents.TOGGLE_ASPECT_RATIO | UserEvents.TOGGLE_FULLSCREEN:
                answer = self.screen.handle(action)
                self.scene.reset_layout(self.screen)

            #events handled by the board
            case UserEvents.BOARD_CLICK_LOCAL | UserEvents.BOARD_PHASE_END_LOCAL | UserEvents.BOARD_SUMMON_FETCH:
                answer = self.board.handle(action)

            #events handled by the Dealer
            case UserEvents.CARD_DRAW_LOCAL | UserEvents.CARD_DISCARD_LOCAL | UserEvents.CARD_MOVE_LOCAL | UserEvents.CARD_MOVE_GET | UserEvents.CARD_PHASE_END_LOCAL | UserEvents.CARD_DISCARD_GET | UserEvents.CARD_DRAW_GET | UserEvents.CARD_CONSUME_LOCAL | UserEvents.CARD_CONSUME_GET | UserEvents.BOARD_SUMMON_LOCAL | UserEvents.BOARD_SUMMON_GET:
                answer = self.dealer.handle(action)

            #event that needs to be handled by both dealer and scene
            case UserEvents.CARD_MOVE_RESPONSE | UserEvents.CARD_DRAW_RESPONSE | UserEvents.CARD_DISCARD_RESPONSE | UserEvents.CARD_CONSUME_RESPONSE:
                answer = self.dealer.handle(action)
                self.scene.handle(action)

            case UserEvents.CARD_PHASE_END_RESPONSE:
                if action.dict['status'] == True:
                    self.turn += 1
                answer = self.dealer.handle(action)
                self.scene.handle(action)
            
            case UserEvents.BOARD_PHASE_END_RESPONSE:
                if action.dict['status'] == True:
                    self.turn += 1
                answer = self.board.handle(action)
                self.dealer.handle(action)
                self.scene.handle(action)
            #events that need to be handled by both Game, Dealer/Game, and Scene
            
            case UserEvents.BOARD_PHASE_END_GET:
                answer = self.board.handle(action)
                self.turn += 1
            
            case UserEvents.BOARD_PHASE_END_GET_RESPONSE:
                print('ozienfoezin')
                self.board.handle(action)
                self.dealer.handle(action)
                self.sceneList[Scene.GAMEPLAY].handle(action)
                answer = None

            case UserEvents.CARD_PHASE_END_GET:
                self.turn += 1
                answer = None

            #event that needs to be handled by both board and scene
            case UserEvents.BOARD_CLICK_RESPONSE | UserEvents.BOARD_MOVE_GET | UserEvents.BOARD_SUMMON_GET_FETCH | UserEvents.BOARD_SUMMON_RESPONSE:
                answer = self.board.handle(action)
                self.scene.handle(action)

            case UserEvents.SCENE_CARD_MOVE | UserEvents.CARD_DISCARD_REQUEST | UserEvents.CARD_CONSUME_REQUEST | UserEvents.BOARD_SUMMON_REQUEST:
                answer = self.sceneList[Scene.GAMEPLAY].handle(action)
            #gameplay events. Could have been in scene if the user couldn't open settings during gameplay

            #events to transmit to the other players
            case UserEvents.CARD_MOVE | UserEvents.CARD_DRAW | UserEvents.CARD_DISCARD | UserEvents.BOARD_MOVE | UserEvents.CARD_PHASE_END | UserEvents.BOARD_PHASE_END | UserEvents.CARD_CONSUME | UserEvents.BOARD_SUMMON:
                self.logic.client.outbox.append(action)

            case UserEvents.NETWORK_ERROR:
                print('NETWORK ERROR, STOP EVERYTHING')
                self.scene.typeNext = Scene.TITLE
                #an error from the network makes us go back to the title screen

            case UserEvents.MAP_INFO:
                self.manage_map_info(action.dict)

            case UserEvents.PONG:
                print('pong')
                self.logic.isClientConnected = True

            case UserEvents.START_GAME:
                self.scene.typeNext = Scene.GAMEPLAY

            case UserEvents.PLAYER_ADDED:
                self.players.append(Player())
                self.numPlayers += 1

            case UserEvents.PLAYER_READY_LOCAL:
                
                if self.logic.isClientConnected == True and self.logic.hasClientReadied == False:
                    self.logic.hasClientReadied = True
                    self.logic.client.outbox.append(pg.event.Event(UserEvents.PLAYER_READY, action.dict))

            #Other events, ignored for now
            case _:
                pass

        #Instructions can have answers for us to recursively handle until None is returned
        if answer:
            self.handle(answer)

        return None

    def manage_map_info(self, info:dict) -> None:
        '''analyses the lobby information sent by the server'''
        print('INFORMATION', info)
        #INFORMATION {'eventType': 32898, 'playerNum': 0, 'host': '10.131.227.103', 'seed': 123456789}

        for i in range(info['playerNum']):
            self.players.append(Player())
        self.playerLocalIndex = len(self.players)

        local_player = Player()
        self.players.append(local_player)
        self.numPlayers = len(self.players)

        self.sizeGrid = info['sizeGrid']
        self.sizeImg = (self.sizeGrid[0]*32, self.sizeGrid[1]*32)

        self.seed = info['seed']
        self.random.seed(self.seed)

        return

    def start_game(self) -> None:
        '''code to start up a match'''
        #self.random.seed(self.seed)
        #we should be given a number from host to set the seed
        #so that the next instructions give a matching result to all players

        self.board = Board(self, self.sizeGrid, self.sizeImg)
        self.board.generate_world(self.random)

        self.dealer = Dealer(self)
        self.dealer.generate_cards(self.random)

        self.board.start(self.players, self.playerLocalIndex, self.numPlayers, self.get_turn)
        self.dealer.start(self.players, self.playerLocalIndex, self.numPlayers, self.get_turn, self.random)

        self.scene.context['sizeImg'] = self.sizeImg
        self.scene.context['sizeGrid'] = self.sizeGrid
        #these attributes will be used by gameplay.refresh to recreate a board of the correct size

        self.scene.context['playerLocalHand'] = self.players[self.playerLocalIndex].hand
        self.scene.context['playerBoard'] = self.board
        #this attribute will be needed when creating a new game

    def handle_scene_transition(self) -> None:
        '''transitions from one scene to another'''

        match self.scene.typeNext:
            case Scene.SETTINGS:
                #closing the settings screen should always bring you back to where you were
                sceneTypePrev = self.scene.type
                self.scene = self.sceneList[self.scene.typeNext]
                self.scene.callbackScene = sceneTypePrev

            case Scene.GAMEPLAY:
                if self.scene.type == Scene.LOBBY:
                    #this is needed to avoid restarting the game when returning from the settings screen
                    self.scene = self.sceneList[self.scene.typeNext]
                    self.start_game()

                self.scene = self.sceneList[self.scene.typeNext]

            case Scene.LOBBY:
                if self.scene.type == Scene.TITLE:
                    self.logic.start_client()
                self.scene = self.sceneList[self.scene.typeNext]

            case Scene.TITLE:
                self.scene = self.sceneList[self.scene.typeNext]
                if self.logic.isClientActive == True:
                    self.logic.stop_client()

            case _:
                raise NotImplementedError('Get to it {}'.format(self.scene.typeNext))

        #call the method refreshing the scene and its elements whenever we reopen them
        self.scene.refresh(self.screen)
