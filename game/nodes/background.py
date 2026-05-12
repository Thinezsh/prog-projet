from __future__ import annotations
import pygame as pg
import numpy as np

from ..core.node import Node

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene
    from ..core.node import Node

class BackgroundBlurNode(Node):
    '''represents a blurry, centered square background'''

    def __init__(self, backgroundImg:pg.Surface, parent:Scene|Node, context:dict):
        
        self.baseSurface = pg.Surface((32, 32))
        #contains the blurry background
        self.surface = pg.Surface((10, 10))
        #baseSurface scaled to fit the size of the element

        self.set_background(parent.rect, backgroundImg)

        super().__init__(self.baseSurface, (0,0), 'UNUSED', parent, context)
    
    def set_background(self, backgroundRect:pg.Rect, backgroundImg:pg.Surface) -> None:
        '''sets self.surface as a blurry square out of the target image'''
        smallerSide = min(backgroundRect.size)
        croppedRect = pg.Rect((0, 0), (smallerSide, smallerSide))
        croppedRect.center = backgroundRect.center
        #Make a square out of the background image dimensions

        croppedImg = pg.Surface(croppedRect.size)
        croppedImg.blit(backgroundImg, (0,0), croppedRect)
        #take an image out of that square of the background

        pg.transform.smoothscale(croppedImg, (32, 32), self.baseSurface)
        #set baseSurface to a 32x32 blurry image out of the crop
        return

    def reset_layout(self, context:dict) -> list[Node]:
        '''always contains the whole of parent'''
        biggerSide = max(self.parent.rect.size)
        self.surface = pg.Surface((biggerSide, biggerSide))
        #a square with the size of the broader side of a rectangle will never be inside the rectangle
        #it will always contain the rectangle

        pg.transform.scale(self.baseSurface, (biggerSide, biggerSide), self.surface)
        #project the blurry background onto the surface

        self.rect.size = (biggerSide, biggerSide)
        self.rect.center = self.parent.rect.center
        #set Node dimensions

        return self.children
