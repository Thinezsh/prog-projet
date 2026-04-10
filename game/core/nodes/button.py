from .UI import UINode
import pygame as pg
from collections.abc import Callable

class ButtonNode(UINode):
    def __init__(self, index, position, parent):
        super().__init__(index, position, parent)
        self.mouseDownFunc: Callable[[pg.event.Event], None|pg.event.Event] = ButtonNode.undefined_click_function
        self.styleOnHover = 1
    
    def undefined_click_function() -> None|pg.event.Event:
        '''This method is called by buttons with undefined behavior on click. returns None'''
        print('Button with no attached method to call on click. Pls fix')
        return None
    
    def null_click_function() -> None|pg.event.Event:
        '''This method is called by buttons with explicitly no behavior on click. returns None'''
        return None
    
    def on_mouse_down(self, instruction:pg.event.Event) -> None|pg.event.Event:
        self.set_atlas_img(self.index+1)
        return self.mouseDownFunc(instruction)
    
    def on_mouse_up(self, instruction:pg.event.Event) -> None|pg.event.Event:
        self.set_atlas_img(self.index)
        return None
    
    def on_drag_end(self, instruction) -> None|pg.event.Event:
        self.set_atlas_img(self.index)
        return None
