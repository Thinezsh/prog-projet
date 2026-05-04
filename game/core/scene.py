from __future__ import annotations
import pygame as pg

from .user_events import UserEvents

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game
    from .screen import Screen
    from .node import Node

class Scene():
    '''A template for scenes, with collections of nodes to position, find and draw'''
    
    #types of scenes
    QUIT = 0
    TITLE = 1
    SETTINGS = 2
    LOBBY = 3
    WORLDLOADING = 4
    GAMEPLAY = 5
    RESULTS = 6
    OTHER = 7

    def __init__(self, game:Game, screen:Screen):
        self.display = None
        self.rect = None

        self.borderSize = 0
        self.isWiderThanTall = False
        #values used for the borders

        self.children:list[Node] = []
        #The children are drawn last to first, and searched first to last

        self.reset_layout(screen)

        self.context = {
            'tick':0,
            'dt':0,
            'fpsTarget':game.FPS_TARGET,
            'activeElement':self,
            'mousePos':(0,0),
            'mouseState':'IDLE'
        }

        self.game = game

        self.type:int = Scene.OTHER
        self.typeNext:int = Scene.OTHER
        #This lets us change between scenes

        self.styleOnHover:int = 0
        #more attributes can be added to Scenes and Nodes for style and interactivity
    
    def refresh(self, screen:Screen) -> None:
        '''template method to restart a scene when reopening them'''
        self.typeNext = self.type
        #if scene was previously swapped out, this resets the values
        self.reset_layout(screen)
        return
    
    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions and gives back an answer'''
        match action.type:
            case pg.QUIT:
                self.typeNext = Scene.QUIT
            case UserEvents.SCENE_OPEN_SETTINGS:
                self.typeNext = Scene.SETTINGS
            case _:
                pass
        return None

    def run(self, dt:float) -> None:
        '''template method for a scene to run every frame'''
        self.context['dt'] = dt

        stack = self.children[:]
        #Take all children
        while len(stack):                       #While elements to run remain
            node = stack.pop()                  #Take the last one, further back on the screen
            stack += node.run(self.context)     #run it and get its children nodes

        self.context['tick'] += 1
        return None

    def draw(self) -> None:
        '''template method for drawing the scene and nodes. Painter's algorithm'''
        self.display.fill("#252525")
        
        stack = self.children[:]
        #Take all children
        while len(stack):                                   #While elements to run remain
            node = stack.pop()                              #Take the last one, further back on the screen
            stack += node.draw(self.display, self.context)  #run it and get its children nodes
        
        return None

            # debugging statement to check node hitboxes
            # pg.draw.rect(self.display, "#00FF88", node.rect, width=2)

    def reset_layout(self, screen:Screen) -> None:
        '''template method to reset the layout of the scene and all node objects. Painter's algorithm'''
        self.display = screen.get_display()
        self.rect = screen.get_rect()

        #self.aspectRatio = screen.get_aspect_ratio()
        if self.rect.left != 0:
            self.isWiderThanTall = True
            self.borderSize = self.rect.left
        else:
            self.isWiderThanTall = False
            self.borderSize = self.rect.top
        #set size and position of borders

        stack = self.children[:]
        #Take all children
        while len(stack):                               #While elements to run remain
            node = stack.pop()                          #Take the last one, further back on the screen
            stack += node.reset_layout(self.context)    #run it and get its children nodes
        
        return None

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
    #more methods can be added to Scenes and Nodes for style and interactivity