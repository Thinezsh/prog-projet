from __future__ import annotations
import pygame as pg

from ..core import resources
if not pg.freetype.get_init():
    import pygame.freetype
    pg.freetype.init()

from ..core.node import Node

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Scene

class TextNode(Node):
    '''Represents basic text.'''
    initialised = False
    fonts:dict[str, pg.freetype.Font] = {
        'main':None,
        'console':None,
        'title':None
    }
    def __init__(self, text:str, font:str, size:int, mainColor:pg.Color, bgColor:pg.Color, position:tuple, positionMode:str, parent:Scene|Node, context:dict):
        if not TextNode.initialised:
            TextNode.fonts['console'] = pg.freetype.SysFont('Arial', 20)
            TextNode.fonts['main'] = pg.freetype.Font(resources.font('main.ttf'), 20)
            TextNode.fonts['title'] = pg.freetype.Font(resources.font('title.ttf'), 20)

            TextNode.initialised = True

        self.size = size
        self.font = font

        self.surface = TextNode.fonts[font].render(text, mainColor, bgColor, pg.freetype.STYLE_DEFAULT, 0, self.size)[0]

        super().__init__(self.surface, position, positionMode, parent, context)

        self.mainColor = mainColor
        self.bgColor = bgColor
        self.text = text

    def refresh_text(self):
        self.surface = TextNode.fonts[self.font].render(self.text, self.mainColor, self.bgColor, pg.freetype.STYLE_DEFAULT, 0, self.size)[0]
