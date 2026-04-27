from __future__ import annotations
from collections.abc import Callable
import pygame as pg

from ..core.node import Node
from .UI import UINode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Scene

class ButtonNode(UINode):
    '''represents a button to click'''
    def __init__(self, index:int, position:tuple, positionMode:str, parent:Scene|Node, context:dict):
        super().__init__(index, position, positionMode, parent, context)
        
        self.mouseUpFunc: Callable[[pg.event.Event, dict], None|pg.event.Event] = ButtonNode.undefined_click_function

        self.styleOnHover = 1   #makes pointer hover over the element
    
    def undefined_click_function(action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''This method is called by buttons with undefined behavior on click.'''
        raise LookupError('This button has not been given a function on click')
    
    def null_click_function(action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''This method is called by buttons with explicitly no behavior on click. returns None'''
        return None
    
    def on_mouse_down(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''buttons change appearance by incrementing atlas index'''
        self.set_atlas_img(self.index+1)
        return None
    
    def on_mouse_up(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''buttons only activate on mouse up'''
        self.set_atlas_img(self.index)
        return self.mouseUpFunc(action, context)
    
    def on_drag_end(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''buttons need to handle drag end or mouse up because mouse down will lead to either one based on the user's actions'''
        self.set_atlas_img(self.index)
        return None
