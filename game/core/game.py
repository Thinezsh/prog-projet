from __future__ import annotations
import pygame as pg
from .screen import Screen
from .board import Board
from .logic import Logic
from ..scenes.gameplay import GameScene
from .user_events import UserEvents
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .scene import Scene

class Game:
    """
    Keeps track of the screen, the logic(mouse, keyboard), and the current scene
    """
    FPS_TARGET = 30
    def __init__(self):
        print('Starting...')    #TODO: Make this more interesting

        pg.init()
        
        self.clock = pg.time.Clock()
        self.tick = 0
        self.dt = 1.0
        
        self.sizeGrid = (8, 8)
        self.sizeImg = (512, 512)

        self.screen = Screen(self)
        self.logic = Logic(self)
        self.board = Board(self, self.sizeGrid, self.sizeImg)
        self.scene = GameScene(self, self.screen, self.board)

        #self.scene.boardAvatar.baseSurface = self.board.generate_world()
        #self.scene.boardAvatar.update_map(self.board.surface)


    def run(self) -> None:
        "Runs the current scene which can switch, or return None to quit"
        
        while True:
            instructions = self.logic.poll()
            self.handle(instructions)
            
            if self.scene.typeNext == self.scene.TYPES['QUIT']:
                break
            if self.scene.typeNext != self.scene.type:
                self.handle_scene_transition()
            
            self.scene.run(self.dt)

            self.scene.draw()
            pg.display.flip()

            self.dt = self.clock.tick(Game.FPS_TARGET)
            self.tick += 1

        pg.quit()
    
    def handle(self, instructions:list[pg.event.Event]) -> None:
        '''reroutes instructions and handles answers'''
        for instruction in instructions:
            answer:None|pg.event.Event = None

            match instruction.type:
                case pg.QUIT:
                    answer = self.scene.handle(instruction)
                case UserEvents.DRAG_START | UserEvents.DRAGGING | UserEvents.DRAG_END:
                    answer = self.scene.handle(instruction)
                case pg.MOUSEBUTTONDOWN | pg.MOUSEBUTTONUP | pg.MOUSEMOTION:
                    answer = self.scene.handle(instruction)
                case UserEvents.TOGGLE_FULLSCREEN | pg.WINDOWRESIZED | pg.WINDOWMOVED:
                    self.screen.handle(instruction)
                    self.scene.reset_layout(self.screen)
                case _:
                    pass
            if answer:
                print("ANSWER",answer)

    def handle_scene_transition(self) -> None:
        raise NotImplementedError('Get to it for the param')