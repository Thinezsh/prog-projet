from __future__ import annotations
from ..core.node import Node
import pygame as pg
from ..core.resources import image
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Scene

class UINode(Node):
    '''template class for UI elements'''
    icons = None
    def __init__(self, index:int, position:tuple, parent:Scene|Node, context:dict):
        if UINode.icons == None:
            UINode.icons = pg.image.load(image('atlasUI.png')).convert()
        
        super().__init__(pg.Surface((32, 32)), position, parent, context)
        
        self.set_atlas_img(index)
        self.index = index

    def set_atlas_img(self, index:int) -> None:
        '''the index will get a corresponding image out of the atlas'''
        x, y = (index%8)*32, (index//8)*32
        pg.Surface.blit(self.surface, UINode.icons, (-x, -y, 32, 32), None, )
        self.surface.set_colorkey("#FF00FF")

