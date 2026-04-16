from __future__ import annotations
from .UI import UINode
import pygame as pg
from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..game import Game

class ButtonNode(UINode):
    '''represents a button to click'''
    def __init__(self, index:int, position:tuple, parent:Game, context:dict):
        super().__init__(index, position, parent, context)
        self.mouseDownFunc: Callable[[pg.event.Event], None|pg.event.Event] = ButtonNode.undefined_click_function
        self.styleOnHover = 1
    
    def undefined_click_function(instruction:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''This method is called by buttons with undefined behavior on click. returns None'''
        print('Button with no attached method to call on click. Pls fix')
        return None
    
    def null_click_function(instruction:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''This method is called by buttons with explicitly no behavior on click. returns None'''
        return None
    
    def on_mouse_down(self, instruction:pg.event.Event, context:dict) -> None|pg.event.Event:
        self.set_atlas_img(self.index+1)
        return self.mouseDownFunc(instruction, context)
    
    def on_mouse_up(self, instruction:pg.event.Event, context:dict) -> None|pg.event.Event:
        self.set_atlas_img(self.index)
        return None
    
    def on_drag_end(self, instruction:pg.event.Event, context:dict) -> None|pg.event.Event:
        self.set_atlas_img(self.index)
        return None
