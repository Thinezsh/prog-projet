from __future__ import annotations
import pygame as pg
from .node import Node
from .user_events import UserEvents
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .game import Game
    from .screen import Screen

class Scene():
    """
    A template for scenes, with collections of nodes to position, find and draw
    """
    def __init__(self, game:Game, screen:Screen):
        self.cxt = screen.get_display()
        self.rect = screen.get_rect()
        self.isWiderThanTall = screen.isWiderThanTall
        
        self.children:list[Node] = []

        self.context = {
            'tick':0,
            'dt':0,
            'fpsTarget':game.FPS_TARGET
        }
        
        self.game = game
        self.nextScene:None|'Scene' = self

        self.activeElement:Node|None = None
        self.styleOnHover:int = 0
    
    def handle(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''Handles instructions and gives back an answer'''
        match instruction.type:
            case pg.QUIT:
                self.nextScene = None
            case _:
                pass
        return None

    def run(self, dt:float) -> None:
        '''template method for scene to run every frame'''
        self.context['dt'] = dt

        stack = self.children[:]
        while len(stack):
            node = stack.pop()
            stack += node.run(self.context)
        
        self.context['tick'] += 1

    def draw(self) -> None:
        '''template method for drawing the scene and nodes'''
        self.cxt.fill("#252525")
        stack = self.children[:]
        while len(stack):
            node = stack.pop()
            stack += node.draw(self.cxt)

    def reset_layout(self, screen:Screen) -> None:
        '''template method to reset the layout of the scene and all node objects'''
        self.cxt = screen.get_display()
        self.rect = screen.get_rect()
        self.isWiderThanTall = screen.isWiderThanTall

        stack = self.children[:]
        while len(stack):
            node = stack.pop()
            stack += node.reset_layout()

    def get_element(self, point:tuple) -> Node:
        '''template method to find the potential node at the point. otherwise returns self'''
        stack = self.children[1:] + [None]
        i = 0
        while len(stack)-1:
            node = stack.pop(0)
            if node.contains(point):
                stack = node.children + [node]
            i += 1
        return stack[0] if stack[0] != None else self
    
    def on_mouse_down(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
    def on_mouse_up(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
    def on_drag_start(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
    def on_dragging(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
    def on_drag_end(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
