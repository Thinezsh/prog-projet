from __future__ import annotations
import pygame as pg
from collections.abc import Callable

from ..core.node import Node
from .text import TextNode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Scene

class TextButtonNode(TextNode):
    '''represents a button that can be clicked'''

    def __init__(self, text:str, font:str, size:int, mainColor:pg.Color, bgColor:pg.Color, position:tuple, positionMode:str, parent: Scene|Node, context:dict):
        super().__init__(text, font, size, mainColor, bgColor, position, positionMode, parent, context)

        self.mouseUpFunc: Callable[[pg.event.Event, dict], None|pg.event.Event] = TextButtonNode.undefined_click_function
        self.styleOnHover = 1
    
    def undefined_click_function(action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''This method is called by clickable text elements with no callback function'''
        raise LookupError('This text area has not been given a callback function')
        return None
    
    def null_click_function(action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''This method does explicitly nothing as a callback function when this element is clicked'''
        return None
    
    def on_mouse_down(self, action:pg.event.Event, context:dict) -> pg.event.Event|None:
        TextNode.fonts[self.font].render_to(self.surface, (0,0), self.text, 'white', self.bgColor, pg.freetype.STYLE_DEFAULT, 0, self.size)
        return None

    def on_mouse_up(self, action:pg.event.Event, context:dict) -> pg.event.Event|None:
        TextNode.fonts[self.font].render_to(self.surface, (0,0), self.text, self.mainColor, self.bgColor, pg.freetype.STYLE_DEFAULT, 0, self.size)
        return self.mouseUpFunc(action, context)

    def on_drag_end(self, action:pg.event.Event, context:dict) -> pg.event.Event|None:
        TextNode.fonts[self.font].render_to(self.surface, (0,0), self.text, self.mainColor, self.bgColor, pg.freetype.STYLE_DEFAULT, 0, self.size)
        return None