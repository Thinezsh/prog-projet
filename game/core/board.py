from __future__ import annotations
import pygame as pg
import numpy as np
from random import Random

from .noise import Noise
from .player import Player
from .character import PlayerCharacter, Character
from .user_events import UserEvents

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game

class Board():
    '''Consists of a grid and an image to display'''

    #types of tiles in the world
    GRASS = 0
    MOUNTAIN = 1
    WATER = 2

    def __init__(self, gameObject:Game, sizeGrid:tuple, sizeImg:tuple):
        self.sizeGrid = np.array(sizeGrid)
        self.gridData = np.zeros(self.sizeGrid, np.uint8)
        self.fireData = np.zeros(self.sizeGrid, np.bool)
        self.pathData = np.zeros(self.sizeGrid, np.bool)
        #the board's tile data
        
        self.noiseMaps:list[Noise] = []
        #noise maps that could be generated and used for terrain, clouds, and more

        self.surface = pg.Surface(sizeImg, 0, 24).convert()
        self.sizeImg = sizeImg
        #the board's image data, to generate the world

        self.tileWidth = np.array((self.sizeImg[0]//self.sizeGrid[0], self.sizeImg[1]//self.sizeGrid[1]))
        #the width of a tile in the grid
        
        self.entities:list[Character] = []

        self.playerLocalIndex = 0
        self.gameObject = gameObject

    def handle(self, action:pg.event.Event) -> pg.event.Event|None:
        '''needs to handle map clicks and such'''
        answer:pg.event.Event|None = None
        match action.type:
            case UserEvents.BOARD_CLICK_LOCAL:
                answer = self.handle_click(action)
            case _:
                pass
        return answer
    
    def handle_click(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handles a click from the user'''
        print(action.dict['position'])
        
        is_at_position = lambda entity : entity.position[0] == action.dict['position'][0] and entity.position[1] == action.dict['position'][1]
        target_entity:None|Character = next((entity.id for entity in self.entities if is_at_position(entity)), None)
        print(target_entity)

        #print([(entity.id, entity.card.id) for entity in self.entities if (entity.position[0] == action.dict['position'][0] and entity.position[1] == action.dict['position'][1])])
        
        return None

    def generate_world(self, random:Random) -> None:
        '''generates a world using octaves of noise and the height resulting from them'''
        def height_to_grass_RGB(height:int) -> tuple:
            return (40,height,40)
        #convert a height value to an RGB value matching a grass tile

        def height_to_sea_RGB(height:int) -> tuple:
            return (int(20-(1/(height-90))*135), int(20-(1/(height-90))*149), 120-height)
        #convert a height value to an RGB value matching a sea tile

        def height_to_mountain_RGB(height:int) -> tuple:
            return ((height-130)*2, (height-130)*2, (height-130)*2)
        #convert a height value to an RGB value matching a mountain tile

        self.noiseMaps.append(Noise( self.sizeImg, (self.sizeGrid//4).tolist(), (4, 4), random.getrandbits(32) ))
        self.noiseMaps.append(Noise( self.sizeImg, (self.sizeGrid//2).tolist(), (2, 2), random.getrandbits(32) ))
        self.noiseMaps.append(Noise( self.sizeImg, (self.sizeGrid   ).tolist(), (1, 1), random.getrandbits(32) ))
        #create three noise maps of different scales in tile rows and samples

        dataArrayNoise1 = pg.surfarray.pixels2d(self.noiseMaps[0].data)
        dataArrayNoise2 = pg.surfarray.pixels2d(self.noiseMaps[1].data)
        dataArrayNoise3 = pg.surfarray.pixels2d(self.noiseMaps[2].data)
        #get three 2D arrays to obtain the heights of all noise maps
        
        dataArrayFinal  = pg.surfarray.pixels3d(self.surface)
        #array representing the final img
        
        #[j, i] is for grid, [y, x] is for image
        for j in range(self.sizeGrid[1]):
            y = j * self.tileWidth[1]
            y_end = y + self.tileWidth[1]
            for i in range(self.sizeGrid[0]):
                x = i * self.tileWidth[0]
                x_end = x + self.tileWidth[0]
                height = int(dataArrayNoise1[y, x]*0.7 + dataArrayNoise2[y, x]*0.2 + dataArrayNoise3[y, x]*0.1)
                #a height value obtained from weighted noise maps
                
                if height < 90:     #this is now water
                    dataArrayFinal[y: y_end, x: x_end] = height_to_sea_RGB(height)
                    self.gridData[j, i] = Board.WATER
                
                elif height < 150:  #these are now plains
                    dataArrayFinal[y: y_end, x: x_end] = height_to_grass_RGB(height)
                    self.gridData[j, i] = Board.GRASS
                
                else:
                    dataArrayFinal[y: y_end, x: x_end] = height_to_mountain_RGB(height)
                    self.gridData[j, i] = Board.MOUNTAIN
        
        return None

    def start(self, players:list[Player], playerLocalIndex:int) -> None:
        '''postions players on board'''
        def position_iterator(n:int):
            '''generator that positions all the players'''
            match n:
                case 1:
                    yield (0, 0)
                case 2:
                    corner = ( int(self.sizeGrid[0] - 1), int(self.sizeGrid[1] - 1) )
                    yield (0, 0)
                    yield corner
                case 3:
                    corner = ( int(self.sizeGrid[0] - 1), int(self.sizeGrid[1] - 1) )   # 1    #
                    cornerPeak = (int(((3**0.5)/2)*corner[0]), corner[1]//2)            #    3 #
                                                                                        # 2    #
                    offset = (cornerPeak[0] + (corner[0])) // 2
                    #cornerPeak = (cornerPeak[0] + offset, cornerPeak[1])

                    yield (0, 0)
                    yield (0, corner[1])
                    yield cornerPeak        #equilateral triangle
                case 4:
                    corner = ( int(self.sizeGrid[0] - 1), int(self.sizeGrid[1] - 1) )
                    yield (0, 0)
                    yield corner
                    yield (corner[0], 0)
                    yield (0, corner[1])
        #positions players sequentially based on the number of players

        positionner = iter(position_iterator(len(players)))
        for i, player in enumerate(players):
            character = PlayerCharacter(next(positionner), i % 4)
            self.entities.append(character)
            player.character = character
            #we create a character for each player and tie them to that character
        self.playerLocalIndex = playerLocalIndex
        return
