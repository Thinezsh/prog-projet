from __future__ import annotations
import pygame as pg

from .user_events import UserEvents

from ..nodes.pointer import PointerNode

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

        self.pointer = PointerNode(self, self.context)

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

        self.context['mousePos'] = pg.mouse.get_pos()
        self.pointer.position = self.context['mousePos']
        #update the mouse immediately

        self.reset_layout(screen)

        return None

    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions and gives back an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case pg.QUIT:
                self.typeNext = Scene.QUIT
            case UserEvents.SCENE_OPEN_SETTINGS:
                self.typeNext = Scene.SETTINGS
            case UserEvents.DRAG_START | UserEvents.DRAGGING | UserEvents.DRAG_END:
                answer = self.handle_drag(action)
            case pg.MOUSEBUTTONDOWN | pg.MOUSEBUTTONUP | pg.MOUSEMOTION:
                answer = self.handle_mouse(action)
            case _:
                pass
        self.pointer.handle(action, self.context)
        return answer

    def handle_drag(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions related to dragging the mouse and returns an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case UserEvents.DRAG_START:
                answer = self.context.get('activeElement').on_drag_start(action, self.context)
                self.context['mouseState'] = 'DRAG'
            case UserEvents.DRAGGING:
                answer = self.context.get('activeElement').on_dragging(action, self.context)
                self.context['mousePos'] = action.pos
            case UserEvents.DRAG_END:
                answer = self.context.get('activeElement').on_drag_end(action, self.context)
                self.context['mouseState'] = 'IDLE'
            case _:
                pass
        return answer

    def handle_mouse(self, action:pg.event.Event) -> None|pg.event.Event:
        '''Handles actions related to moving the mouse and returns an answer'''
        answer:None|pg.event.Event = None
        match action.type:
            case pg.MOUSEBUTTONDOWN:
                self.context['activeElement'] = self.get_element(action.pos)
                answer = self.context.get('activeElement').on_mouse_down(action, self.context)
                self.context['mouseState'] = 'ACTIVE'
            case pg.MOUSEBUTTONUP:
                answer = self.context.get('activeElement').on_mouse_up(action, self.context)
                self.context['activeElement'] = self.get_element(action.pos)
                self.context['mouseState'] = 'IDLE'
            case pg.MOUSEMOTION:
                previously_hovered:Node|Scene = self.context.get('activeElement')
                newly_hovered:Node|Scene = self.get_element(action.pos)
                self.context['mousePos'] = action.pos
                if newly_hovered != previously_hovered:
                    self.context['activeElement'] = newly_hovered
                    previously_hovered.on_mouse_exit(self.context)
                    newly_hovered.on_mouse_enter(self.context)
                answer = previously_hovered.on_mouse_move(action, self.context)
            case _:
                pass
        return answer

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
                children = node.children.copy()
                if node.invert_children:
                    children.reverse()
                stack = children + [node]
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
