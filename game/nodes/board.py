from __future__ import annotations
from ..core.node import Node
import pygame as pg
import numpy as np
from ..core.user_events import UserEvents
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Scene

class BoardNode(Node):
    '''node representing the board'''
    def __init__(self, position:tuple, sizeGrid:tuple, sizeImg:tuple, parent:Scene|Node, context:dict):
        super().__init__(pg.Surface(sizeImg, 0, 24).convert(), position, parent, context)
        self.scale = 100
        self.imgSizeBase = sizeImg
        
        self.tileWidth = (sizeImg[0]//sizeGrid[0], sizeImg[1]//sizeGrid[1])

        self.surface.fill("red")
        dataArrayFinal  = pg.surfarray.pixels3d(self.surface)
        for y in range(0, self.rect.height, self.tileWidth[1]):
            for x in range(0, self.rect.width, self.tileWidth[0]):
                dataArrayFinal[x:x+self.tileWidth[0],y:y+self.tileWidth[1],0]= int(((x/self.rect.width + y/self.rect.height))*127)
            
        self.baseSurface = pg.Surface.copy(self.surface)

    def update_map(self, baseSurface:pg.Surface) -> None:
        '''update the node's surface with the parameter'''
        self.baseSurface = baseSurface
        pg.transform.scale(self.baseSurface, self.rect.size, self.surface)

    def on_dragging(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''Dragging the map will move the map along with the cursor'''
        self.position = (self.position[0]+action.rel[0], self.position[1]+action.rel[1])
        self.rect.topleft = (self.parent.rect.left + self.position[0], self.parent.rect.top + self.position[1])
        
        stack = self.children[:]
        while len(stack):
            node = stack.pop()
            stack += node.reset_layout(context)

        return None
    
    def scale_map(self, change:float, stayCentered:bool, context:dict):
        '''change the size of the map'''
        centerOld = self.rect.center
        
        self.scale = min(max(self.scale + change, 10), 300)
        self.rect.size = (int(self.imgSizeBase[0]*(self.scale/100)), int(self.imgSizeBase[1]*(self.scale/100)))
        
        self.surface = pg.Surface(self.rect.size)

        self.rect.center = centerOld if stayCentered else self.parent.rect.center
        self.position = (self.rect.left - self.parent.rect.left, self.rect.top - self.parent.rect.top)
        
        pg.transform.scale(self.baseSurface, self.rect.size, self.surface)
        
        stack = self.children[:]
        while len(stack):
            node = stack.pop()
            stack += node.reset_layout(context)
    
    def reset_layout(self, context:dict) -> list[Node]:
        '''the map will always recenter whenever we change the size of the screen'''
        self.rect.center = self.parent.rect.center
        self.position = (self.rect.left - self.parent.rect.left, self.rect.top - self.parent.rect.top)
        return self.children

    def zoom_in(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''link this function with a button to change the size of the board'''
        self.scale_map(20, 1, context)
        return None

    def zoom_out(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''link this function with a button to change the size of the board'''
        self.scale_map(-20, 1, context)
        return None

    def reset_zoom(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''link this function with a button to reset the board's size and position'''
        self.scale_map(-(self.scale-100), 0, context)
        return None
    
    def on_mouse_up(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''custom function to find clicked position and relay it back to game'''
        targetPos = (action.pos[0] - self.rect.left, action.pos[1] - self.rect.top)
        targetPos = (targetPos[0] // self.tileWidth[0], targetPos[1] // self.tileWidth[1])
        return pg.event.Event(UserEvents.MAP_CLICK, {"pos":targetPos})

