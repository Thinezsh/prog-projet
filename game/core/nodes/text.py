from ..node import Node
import pygame as pg

class TextNode(Node):
    consoleFont = None
    def __init__(self, text, mainColor, bgColor, position, parent):
        if TextNode.consoleFont == None:
            TextNode.consoleFont = pg.font.SysFont('Arial', 20)
        
        super().__init__(TextNode.consoleFont.render(text, False, mainColor, bgColor), position, parent)
        
        self.mainColor = mainColor
        self.bgColor = bgColor
        self.text = text
