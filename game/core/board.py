from __future__ import annotations
import pygame as pg
import numpy as np
from .noise import Noise
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .game import Game

class Board():
    "Consists of a grid and an image to display"
    def __init__(self, gameObject:Game, gridSize:tuple, imgSize:tuple):
        self.gridSize = np.array(gridSize)
        self.gridData = np.zeros(self.gridSize, np.uint8)
        self.noiseMaps = []

        self.surface = pg.Surface(imgSize, 0, 24).convert()
        self.imgSize = imgSize
        self.tileWidth = np.array((self.imgSize[0]//self.gridSize[0], self.imgSize[1]//self.gridSize[1]))
        
        self.gameObject = gameObject
    
    def generate_world(self) -> pg.Surface:
        self.noiseMaps.append(Noise( self.imgSize, (self.gridSize//4).tolist(), (4, 4) ))
        self.noiseMaps.append(Noise( self.imgSize, (self.gridSize//2).tolist(), (2, 2) ))
        self.noiseMaps.append(Noise( self.imgSize, (self.gridSize).tolist(), (1, 1) ))

        dataArrayNoise1 = pg.surfarray.pixels2d(self.noiseMaps[0].data)
        dataArrayNoise2 = pg.surfarray.pixels2d(self.noiseMaps[1].data)
        dataArrayNoise3 = pg.surfarray.pixels2d(self.noiseMaps[2].data)
        dataArrayFinal  = pg.surfarray.pixels3d(self.surface)
        for y in range(self.imgSize[1]):
            for x in range(self.imgSize[0]):
                finalValue = int(dataArrayNoise1[x, y]*0.7 + dataArrayNoise2[x, y]*0.2 + dataArrayNoise3[x, y]*0.1)
                if finalValue < 90:
                    dataArrayFinal[x, y] = (int(20-(1/(finalValue-90))*135),int(20-(1/(finalValue-90))*149),120-finalValue)
                elif finalValue > 150:
                    dataArrayFinal[x, y] = (finalValue-130)*2
                else:
                    dataArrayFinal[x, y] = (40,finalValue,40)