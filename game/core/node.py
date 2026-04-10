# game/core/canvas.py
import pygame as pg

class Node:
    def __init__(self, surface, position, parent):
        self.parent = parent
        self.children = []
        self.surface = surface
        self.rect = self.surface.get_rect()
        self.position = position
        self.reset_layout()
        self.parent.children.append(self)
        self.styleOnHover = 0

    def reset_layout(self) -> None:
        self.rect.topleft = (self.parent.rect.left+self.position[0], self.parent.rect.top+self.position[1])
        return self.children

    def draw(self, cxt:pg.Surface) -> None:
        cxt.blit(self.surface, self.rect)
        return self.children

    def run(self, cxt:dict) -> list['Node']:
        return self.children
    
    def contains(self, point:tuple) -> bool:
        return self.rect.collidepoint(point)
    
    def on_mouse_down(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''template method for a node to handle "on_mouse_down". returns None'''
        return None
    def on_mouse_up(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''template method for a node to handle "on_mouse_up". returns None'''
        return None
    def on_drag_start(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''template method for a node to handle "on_drag_start". returns None'''
        return None
    def on_dragging(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''template method for a node to handle "on_dragging". returns None'''
        return None
    def on_drag_end(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''template method for a node to handle "on_drag_end". returns None'''
        return None
