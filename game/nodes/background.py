from __future__ import annotations
import pygame as pg
import numpy as np
from ..core.node import Node
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Scene

class BackgroundBlurNode(Node):
    '''represents a blurry, centered square background'''

    def __init__(self, backgroundImg:pg.Surface, parent:Scene|Node, context:dict):
        
        self.baseSurface = pg.Surface((32, 32))
        self.surface = pg.Surface((10, 10))
        self.set_background(parent.rect, backgroundImg)

        self.isWiderThanTall = False
        self.borderSize = 0

        super().__init__(self.baseSurface, (0,0), 'UNUSED', parent, context)
    
    def set_background(self, backgroundRect:pg.Rect, backgroundImg:pg.Surface) -> None:
        smallerSide = min(backgroundRect.size)
        croppedRect = pg.Rect((0, 0), (smallerSide, smallerSide))
        croppedRect.center = backgroundRect.center

        croppedImg = pg.Surface(croppedRect.size)
        croppedImg.blit(backgroundImg, (0,0), croppedRect)

        pg.transform.smoothscale(croppedImg, (32, 32), self.baseSurface)
        return

    def reset_layout(self, context:dict) -> list[Node]:
        smallerSide = min(self.parent.rect.size)
        self.surface = pg.Surface((smallerSide, smallerSide))
        pg.transform.scale(self.baseSurface, (smallerSide, smallerSide), self.surface)

        self.rect.size = (smallerSide, smallerSide)
        self.rect.center = self.parent.rect.center

        self.borderSize = (max(self.parent.rect.size) - smallerSide) // 2
        self.isWiderThanTall = True

        return self.children
