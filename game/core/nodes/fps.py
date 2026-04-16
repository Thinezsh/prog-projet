from __future__ import annotations
import pygame as pg
from .text import TextNode
from ..node import Node
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..game import Game

class FPSNode(TextNode):
    '''represents fps'''
    def __init__(self, mainColor:pg.Color, bgColor:pg.Color, position:tuple, parent:Game, context:dict):
        text = "--.-"
        super().__init__(text, mainColor, bgColor, position, parent, context)
        
        self.mainColor = mainColor
        self.bgColor = bgColor
        self.text = text

    def run(self, context:dict) -> list[Node]:
        if (context.get('tick') % 30) != 15:
            return self.children
        
        fps = 1000 / context.get("dt")
        self.text = "{:02d}.{}".format(int(fps), int(fps*10)%10)
        
        self.surface = TextNode.consoleFont.render(self.text, False, self.mainColor, self.bgColor)
        return self.children
