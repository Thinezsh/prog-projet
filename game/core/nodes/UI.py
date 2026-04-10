# game/core/nodes/UI.py
from ..node import Node
import pygame as pg
from ...assets.loader import image

class UINode(Node):
    icons = None
    def __init__(self, index, position, parent):
        if UINode.icons == None:
            UINode.icons = pg.image.load(image('atlasUI.png')).convert()
        
        super().__init__(pg.Surface((32, 32)), position, parent)
        
        self.set_atlas_img(index)
        self.index = index

    def set_atlas_img(self, index:int) -> None:
        x, y = (index%8)*32, (index//8)*32
        pg.Surface.blit(self.surface, UINode.icons, (-x, -y, 32, 32), None, )
        self.surface.set_colorkey("#FF00FF")

