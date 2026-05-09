from __future__ import annotations
import pygame as pg

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .scene import Scene

class Node:
    '''template class for nodes, elements positionned, drawn and interacting by the scene'''

    positionModes = {
        'ABSOLUTE_TOP_LEFT':0,
        'ABSOLUTE_TOP_RIGHT':1,
        'ABSOLUTE_BOTTOM_RIGHT':2,
        'ABSOLUTE_BOTTOM_LEFT':3,
        'RELATIVE':4,
        'RELATIVE_CENTERED':5,
        'UNUSED':6,
        'ABSOLUTE_CENTERED':7,
        'ABSOLUTE_BOTTOM_CENTER':8,
        'RELATIVE_TOP_RIGHT':9
    }

    def __init__(self, surface:pg.Surface, position:tuple, positionMode:str, parent:Scene|Node, context:dict):
        self.parent = parent
        self.children:list[Node] = []
        self.surface = surface
        self.rect = self.surface.get_rect()
        
        self.position = position
        self.positionMode = positionMode
        self.reset_layout(context)
        #position and positionMode influence the rect representing the surface's final position

        self.parent.children.append(self)
        #this is mainly for convenience, despite the consequences

        self.styleOnHover = 0
        #more attributes can be added to Scenes and Nodes for style and interactivity

    def reset_layout(self, context:dict) -> list[Node]:
        '''template method to reposition the element on the screen'''

        match self.positionMode:
            case 'ABSOLUTE_TOP_LEFT':
                self.rect.topleft = (self.parent.rect.left+self.position[0], self.parent.rect.top+self.position[1])
            case 'ABSOLUTE_TOP_RIGHT':
                self.rect.topright = (self.parent.rect.right-self.position[0], self.parent.rect.top+self.position[1])
            case 'ABSOLUTE_BOTTOM_RIGHT':
                self.rect.bottomright = (self.parent.rect.right-self.position[0], self.parent.rect.bottom-self.position[1])
            case 'ABSOLUTE_BOTTOM_LEFT':
                self.rect.bottomleft = (self.parent.rect.left+self.position[0], self.parent.rect.bottom-self.position[1])
            case 'ABSOLUTE_CENTERED':
                self.rect.center = (self.parent.rect.left+self.position[0], self.parent.rect.top+self.position[1])
            case 'ABSOLUTE_BOTTOM_CENTER':
                self.rect.centerx = self.parent.rect.centerx + self.position[0]
                self.rect.bottom = self.parent.rect.bottom - self.position[1]
            #absolute positionning methods only work with pixels
        
            case 'RELATIVE':
                self.rect.topleft = (self.parent.rect.left + int((self.position[0]/100) * self.parent.rect.width), self.parent.rect.top + int((self.position[1]/100) * self.parent.rect.height))
            case 'RELATIVE_CENTERED':
                self.rect.center = (self.parent.rect.left + int((self.position[0]/100) * self.parent.rect.width), self.parent.rect.top + int((self.position[1]/100) * self.parent.rect.height))
            case 'RELATIVE_TOP_RIGHT':
                self.rect.topright = (self.parent.rect.right - int((self.position[0]/100) * self.parent.rect.width), self.parent.rect.top + int((self.position[1]/100) * self.parent.rect.height))
            
            #relative positionning methods can work with a percentage of the parent's dimensions and their position
        
        return self.children
    
    def reset_layout_local(self, context:dict) -> None:
        '''template method to reposition elements local to the node, below them'''
        stack = self.children[:]
        while len(stack):
            node = stack.pop()
            stack += node.reset_layout(context)
        
        return

    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''template method to draw the element on the screen'''
        display.blit(self.surface, self.rect)
        #pg.draw.rect(display, "#00FF88", self.rect, width=2)
        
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
    #more methods can be added to Scenes and Nodes for style and interactivity
