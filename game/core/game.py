from __future__ import annotations
import pygame as pg
import pygame.freetype
from .screen import Screen
from .board import Board
from .logic import Logic
from .scene import Scene
from ..scenes.gameplay import GameScene
from ..scenes.settings import SettingsScene
from ..scenes.lobby import LobbyScene
from ..scenes.title import TitleScene
from .user_events import UserEvents
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .scene import Scene

class Game:
    """
    Keeps track of the screen, the logic(mouse, keyboard), and the current scene
    """
    FPS_TARGET = 60
    def __init__(self):
        print('Starting...')    #TODO: Make this more interesting

        pg.init()
        
        self.clock = pg.time.Clock()
        self.tick = 0
        self.dt = 1.0
        
        self.sizeGrid = (8, 8)
        self.sizeImg = (512, 512)               #template sizes to modify when in lobby

        self.screen = Screen(self)
        self.logic = Logic(self)
        self.board = Board(self, self.sizeGrid, self.sizeImg)

        self.sceneList:dict[int, Scene] = {     #create and store every relevant scene to keep around and take whenever necessary
            Scene.TITLE: TitleScene(self, self.screen),
            Scene.GAMEPLAY: GameScene(self, self.screen, self.board),
            Scene.SETTINGS: SettingsScene(self, self.screen),
            Scene.LOBBY: LobbyScene(self, self.screen)
        }

        self.scene = self.sceneList[Scene.TITLE]    #Start off on the title screen

        #self.board.generate_world()
        #self.scene.boardAvatar.update_map(self.board.surface)


    def run(self) -> None:
        "Runs the current scene which can switch, or return None to quit"
        
        while True:
            actions = self.logic.poll()
            self.handle_all(actions)
            
            if self.scene.typeNext == Scene.QUIT:
                break
            if self.scene.typeNext != self.scene.type:
                self.handle_scene_transition()
            
            self.scene.run(self.dt)

            self.scene.draw()
            pg.display.flip()

            self.dt = self.clock.tick(Game.FPS_TARGET)
            self.tick += 1

        pg.quit()
    
    def handle_all(self, actions:list[pg.event.Event]) -> None:
        '''iterates over all actions'''
        for action in actions:
            self.handle(action)
        
        return None
    
    def handle(self, action:pg.event.Event) -> None:
        '''handles actions recursively'''
        answer:None|pg.event.Event = None

        match action.type:
            case pg.QUIT:
                answer = self.scene.handle(action)
            
            case UserEvents.DRAG_START | UserEvents.DRAGGING | UserEvents.DRAG_END:
                answer = self.scene.handle(action)
            
            case pg.MOUSEBUTTONDOWN | pg.MOUSEBUTTONUP | pg.MOUSEMOTION:
                answer = self.scene.handle(action)
            
            case UserEvents.TOGGLE_FULLSCREEN | pg.WINDOWRESIZED | pg.WINDOWMOVED:
                self.screen.handle(action)
                self.scene.reset_layout(self.screen)
            
            case UserEvents.TOGGLE_ASPECT_RATIO | UserEvents.TOGGLE_FULLSCREEN:
                self.screen.handle(action)
                self.scene.reset_layout(self.screen)
            
            case UserEvents.OPEN_SETTINGS:
                self.scene.handle(action)
            
            case _:
                pass
            
        if answer:                  #Instructions can have answers for us to recursively handle until None is returned
            self.handle(answer)

    def handle_scene_transition(self) -> None:
        '''transitions from one scene to another'''

        match self.scene.typeNext:
            case Scene.SETTINGS:
                sceneTypePrev = self.scene.type
                self.scene = self.sceneList[self.scene.typeNext]
                self.scene.callbackScene = sceneTypePrev
            
            case Scene.GAMEPLAY:
                self.scene = self.sceneList[self.scene.typeNext]
            
            case Scene.LOBBY:
                self.scene = self.sceneList[self.scene.typeNext]
            
            case Scene.TITLE:
                self.scene = self.sceneList[self.scene.typeNext]
            
            case _:
                raise NotImplementedError('Get to it for the param')
        
        self.scene.restart_scene(self.screen)
