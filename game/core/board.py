from __future__ import annotations
import pygame as pg
import numpy as np
from random import Random

from .noise import Noise

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game

class Board():
    '''Consists of a grid and an image to display'''

    #types of tiles in the world
    GRASS = 0
    MOUNTAIN = 1
    WATER = 2

    def __init__(self, gameObject:Game, gridSize:tuple, sizeImg:tuple):
        self.gridSize = np.array(gridSize)
        self.gridData = np.zeros(self.gridSize, np.uint8)
        #the board's tile data
        
        self.noiseMaps:list[Noise] = []
        #noise maps that could be generated and used for terrain, clouds, and more

        self.surface = pg.Surface(sizeImg, 0, 24).convert()
        self.sizeImg = sizeImg
        #the board's image data, to generate the world

        self.tileWidth = np.array((self.sizeImg[0]//self.gridSize[0], self.sizeImg[1]//self.gridSize[1]))
        #the width of a tile in the grid
        
        self.gameObject = gameObject

    def handle(self, action:pg.event.Event) -> pg.event.Event|None:
        raise NotImplementedError('GET TO IT')
    
    def generate_world(self, random:Random) -> None:
        '''generates a world using octaves of noise and the height resulting from them'''

        self.noiseMaps.append(Noise( self.sizeImg, (self.gridSize//4).tolist(), (4, 4), random.getrandbits(32) ))
        self.noiseMaps.append(Noise( self.sizeImg, (self.gridSize//2).tolist(), (2, 2), random.getrandbits(32) ))
        self.noiseMaps.append(Noise( self.sizeImg, (self.gridSize   ).tolist(), (1, 1), random.getrandbits(32) ))
        #create three noise maps of different scales in tile rows and samples

        dataArrayNoise1 = pg.surfarray.pixels2d(self.noiseMaps[0].data)
        dataArrayNoise2 = pg.surfarray.pixels2d(self.noiseMaps[1].data)
        dataArrayNoise3 = pg.surfarray.pixels2d(self.noiseMaps[2].data)
        #get three 2D arrays to obtain the heights of all noise maps
        
        dataArrayFinal  = pg.surfarray.pixels3d(self.surface)
        #array representing the final img
        
        for y in range(self.sizeImg[1]):
            for x in range(self.sizeImg[0]):
                height = int(dataArrayNoise1[y, x]*0.7 + dataArrayNoise2[y, x]*0.2 + dataArrayNoise3[y, x]*0.1)
                #a height value obtained from weighted noise maps
                
                if height < 90:     #This is now water
                    dataArrayFinal[y, x] = (int(20-(1/(height-90))*135),int(20-(1/(height-90))*149),120-height)
                    self.gridData[y//self.tileWidth[1], x//self.tileWidth[0]] = Board.WATER
                
                elif height > 150:  #This is now part of a mountaineous region
                    dataArrayFinal[y, x] = (height-130)*2
                    self.gridData[y//self.tileWidth[1], x//self.tileWidth[0]] = Board.MOUNTAIN
                
                else:               #These are plains
                    dataArrayFinal[y, x] = (40,height,40)
                    self.gridData[y//self.tileWidth[1], x//self.tileWidth[0]] = Board.GRASS
        return None