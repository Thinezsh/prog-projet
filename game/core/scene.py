from __future__ import annotations
import pygame as pg
from .user_events import UserEvents
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .game import Game
    from .screen import Screen
    from .node import Node

class Scene():
    """
    A template for scenes, with collections of nodes to position, find and draw
    """
    TYPES = {
        'QUIT':0,
        'MAINMENU':1,
        'SETTINGS':2,
        'WORLDCREATION':3,
        'WORLDLOADING':4,
        'GAMEPLAY':5,
        'RESULTS':6,
        'OTHER':7
    }

    def __init__(self, game:Game, screen:Screen):
        self.display = screen.get_display()
        self.rect = screen.get_rect()

        self.children:list[Node] = []
        #The children are drawn last to first, and searched first to last on click

        self.context = {
            'tick':0,
            'dt':0,
            'fpsTarget':game.FPS_TARGET,
            'activeElement':self,
            'mousePos':(0,0),
            'mouseState':'IDLE'
        }

        self.game = game

        self.type = Scene.TYPES['OTHER']
        self.typeNext:int = Scene.TYPES['OTHER']

        self.styleOnHover:int = 0
        self.children_selectable = True

    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions and gives back an answer'''
        match action.type:
            case pg.QUIT:
                self.typeNext = Scene.TYPES['QUIT']
            case _:
                pass
        return None

    def run(self, dt:float) -> None:
        '''template method for scene to run every frame'''
        self.context['dt'] = dt

        stack = self.children[:]
        #Take all children
        while len(stack):                       #While elements to run remain
            node = stack.pop()                  #Take the last one, further back on the screen
            stack += node.run(self.context)     #run it and get its children nodes

        self.context['tick'] += 1

    def draw(self) -> None:
        '''template method for drawing the scene and nodes. Painter's algorithm'''
        self.display.fill("#252525")
        stack = self.children[:]
        #Take all children
        while len(stack):                                   #While elements to run remain
            node = stack.pop()                              #Take the last one, further back on the screen
            stack += node.draw(self.display, self.context)  #run it and get its children nodes

            # debugging statement to check node hitboxes
            # pg.draw.rect(self.display, "#00FF88" if self.context.get("activeElement") == node else "#FF00FF", node.rect, width=2)

    def reset_layout(self, screen:Screen) -> None:
        '''template method to reset the layout of the scene and all node objects. Painter's algorithm'''
        self.display = screen.get_display()
        self.rect = screen.get_rect()

        stack = self.children[:]
        #Take all children
        while len(stack):                               #While elements to run remain
            node = stack.pop()                          #Take the last one, further back on the screen
            stack += node.reset_layout(self.context)    #run it and get its children nodes

    def get_element(self, point:tuple) -> Node|Scene:
        '''template method to find the potential node at the point. Otherwise returns self'''
        stack = self.children[1:] + [self]
        #Add all children of the scene except the mouse and add self
        while len(stack)-1:
            #While the stack doesn't have one element remaining
            node = stack.pop(0)
            #Take the first element, the 'closest' element on the screen
            if node.contains(point):
                #If the point is inside, reset the stack to only contain its children and it
                stack = node.children + [node]
            # Possible way to allow children nodes to be clicked if they're not contained within the parent?
            # Seems more inconsistent. To be studied
            elif node.children_selectable:
                stack = node.children + stack
        return stack[0]

    def on_mouse_down(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
    def on_mouse_up(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
    def on_mouse_move(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
    def on_mouse_enter(self, context:dict):
        '''Called when the mouse first hovers a node'''
        return None
    def on_mouse_exit(self, context:dict):
        '''Called when the mouse no longer hovers a node'''
        return None
    def on_drag_start(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
    def on_dragging(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
    def on_drag_end(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''method to replace to handle the event. returns None'''
        return None
