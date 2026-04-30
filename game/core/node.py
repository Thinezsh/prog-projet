from __future__ import annotations
import pygame as pg
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .game import Game


class Node:
    '''template class for nodes, elements positionned, drawn and interacting by the scene'''
    def __init__(self, surface:pg.Surface, position:tuple, parent:Node, context:dict):
        self.parent = parent
        self.children:list[Node] = []
        self.surface = surface
        self.rect = self.surface.get_rect()
        self.position = position
        if self.parent:
            self.reset_layout(context)
            self.parent.children.append(self)
        self.styleOnHover = 0
        self.children_selectable = False

    def reset_layout(self, context:dict) -> list[Node]:
        '''template method to reposition the element on the screen'''
        self.rect.topleft = (self.parent.rect.left+self.position[0], self.parent.rect.top+self.position[1])
        return self.children

    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''template method to draw the element on the screen'''
        display.blit(self.surface, self.rect)
        return self.children

    def run(self, context:dict) -> list[Node]:
        '''template method to update an element'''
        return self.children

    def contains(self, point:tuple) -> bool:
        '''template method to check if an element contains a point'''
        return self.rect.collidepoint(point)

    def on_mouse_down(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_mouse_down". returns None'''
        return None
    def on_mouse_up(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_mouse_up". returns None'''
        return None
    def on_mouse_move(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_mouse_move". returns None'''
        return None
    def on_mouse_enter(self, context:dict):
        '''Called when the mouse first hovers a node'''
        return None
    def on_mouse_exit(self, context:dict):
        '''Called when the mouse no longer hovers a node'''
        return None
    def on_drag_start(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_drag_start". returns None'''
        return None
    def on_dragging(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_dragging". returns None'''
        return None
    def on_drag_end(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_drag_end". returns None'''
        return None
