from __future__ import annotations
import pygame as pg
from .text import TextNode
from ..core.node import Node
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Scene

class FPSNode(TextNode):
    '''represents fps'''
    def __init__(self, font:str, size:int, mainColor:pg.Color, bgColor:pg.Color, position:tuple, positionMode:str, parent:Scene|Node, context:dict):
        text = "00.0"
        super().__init__(text, font, size, mainColor, bgColor, position, positionMode, parent, context)
        
        self.mainColor = mainColor
        self.bgColor = bgColor
        self.text = text

    def run(self, context:dict) -> list[Node]:
        '''the fps counter gets delta and updates its counter every half of framerate time'''
        if (context.get('tick') % context.get('fpsTarget')) != (context.get('fpsTarget')//2):
            return self.children
        
        fps = 1000 / context.get("dt")
        self.text = "{:02d}.{}".format(int(fps), int(fps*10)%10)
        
        TextNode.fonts[self.font].render_to(self.surface, (0,0), self.text, self.mainColor, self.bgColor, pg.freetype.STYLE_DEFAULT, 0, self.size)
        return self.children
