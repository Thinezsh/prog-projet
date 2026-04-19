from __future__ import annotations
from ..core.node import Node
import pygame as pg
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Scene

class TextNode(Node):
    '''Represents basic text. #TODO: change font'''
    consoleFont = None
    def __init__(self, text:str, mainColor:pg.Color, bgColor:pg.Color, position:tuple, parent:Scene|Node, context:dict):
        if TextNode.consoleFont == None:
            TextNode.consoleFont = pg.font.SysFont('Arial', 20)
        
        super().__init__(TextNode.consoleFont.render(text, False, mainColor, bgColor), position, parent, context)
        
        self.mainColor = mainColor
        self.bgColor = bgColor
        self.text = text
