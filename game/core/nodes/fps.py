import pygame as pg
from .text import TextNode
from ..node import Node

class FPSNode(TextNode):
    def __init__(self, mainColor, bgColor, position, parent):
        text = "--.-"
        super().__init__(text, mainColor, bgColor, position, parent)
        
        self.mainColor = mainColor
        self.bgColor = bgColor
        self.text = text
        self.fps = 0.0

    def run(self, cxt:dict) -> list[Node]:
        if (cxt.get('tick') % 30) != 15:
            return self.children
        
        self.fps = 1000 / cxt.get("dt")
        self.text = "{:02d}.{}".format(int(self.fps), int(self.fps*10)%10)
        
        self.surface = TextNode.consoleFont.render(self.text, False, self.mainColor, self.bgColor)
        return self.children
