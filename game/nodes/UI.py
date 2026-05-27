from __future__ import annotations
import pygame as pg

from ..core import resources

from ..core.node import Node

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Scene

class UINode(Node):
    '''template class for UI elements'''
    icons:pg.Surface = None
    intialised = None
    def __init__(self, index:int, position:tuple, positionMode:str, parent:Scene|Node, context:dict):
        if not UINode.intialised:
            UINode.icons = pg.image.load(resources.image('atlasUI.png')).convert()

            UINode.intialised = True
        
        super().__init__(pg.Surface((32, 32)), position, positionMode, parent, context)
        
        self.set_atlas_img(index)
        self.index = index

    def set_atlas_img(self, index:int) -> None:
        '''the index will get a corresponding image out of the atlas'''
        x, y = (index%8)*32, (index//8)*32
        pg.Surface.blit(self.surface, UINode.icons, (-x, -y, 32, 32), None, )
        self.surface.set_colorkey("#FF00FF")
