from __future__ import annotations
import pygame as pg
import numpy as np

from ..core.user_events import UserEvents
from ..core.node import Node
from ..core.board import Board

from ..nodes.character import CharacterNode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Scene

class BoardNode(Node):
    '''node representing the board'''
    def __init__(self, sizeGrid:tuple, sizeImg:tuple, parent:Scene|Node, context:dict):
        super().__init__(pg.Surface(sizeImg, 0, 24).convert(), (0, 0), 'UNUSED', parent, context)
        self.scale = 100
        self.imgSizeBase = sizeImg
        #set the size of the image
        
        self.sizeGrid = sizeGrid
        self.tileWidth = (sizeImg[0]//sizeGrid[0], sizeImg[1]//sizeGrid[1])
        self.tileWidthBase = self.tileWidth
        context['tileWidthBase'] = self.tileWidth
        #set the size of a tile in the image

        self.surface.fill("red")
        #base color
        dataArrayFinal  = pg.surfarray.pixels3d(self.surface)
        for y in range(0, self.rect.height, context['tileWidthBase'][1]):
            for x in range(0, self.rect.width, context['tileWidthBase'][0]):
                dataArrayFinal[x:x+context['tileWidthBase'][0],y:y+context['tileWidthBase'][1],0]= int(((x/self.rect.width + y/self.rect.height))*127)
        #make a basic grid as a placeholder
            
        self.baseSurface = pg.Surface.copy(self.surface)
        self.userSurface = pg.Surface.copy(self.surface)
        self.finalSurface = pg.Surface.copy(self.surface)
        #project finalSurface onto self.surface later on and display

        context['boardRenderSurface'] = self.userSurface

        self.boardLogic:Board = None
        self.targetedCharacter:None|int = None      #id of a character the local player is interacting with

    def set_map(self, boardLogic:Board, context:dict) -> None:
        '''update the node's surface with the parameter'''
        self.boardLogic = boardLogic
        self.baseSurface = boardLogic.surface
        
        for entity in boardLogic.entities:
            CharacterNode(entity, self, context)

        self.update_map_display(context)
        
        return None
    
    def handle(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''handle events that could update the board display'''
        answer:None|pg.event.Event = None
        match action.type:
            case UserEvents.BOARD_CLICK_RESPONSE:
                answer = self.handle_click_response(action, context)
            case UserEvents.BOARD_MOVE_GET:
                answer = self.handle_move_get(action, context)
            case UserEvents.BOARD_SUMMON_RESPONSE:
                answer = self.handle_summon_response(action, context)
            case UserEvents.BOARD_SUMMON_GET_FETCH:
                answer = self.handle_summon_get_fetch(action, context)
            case UserEvents.BOARD_PHASE_END_RESPONSE:
                answer = self.handle_board_phase_end_response(action, context)
            case UserEvents.BOARD_PHASE_END_GET_RESPONSE:
                answer = self.handle_board_phase_end_response(action, context)
            case _:
                pass
        return answer
    
    def handle_board_phase_end_response(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        if action.dict['status'] == False:
            return
        
        deadUnits = action.dict['dead']
        indexUnit = 0
        while indexUnit < len(self.children):
            unit = self.children[indexUnit]
            if unit.card.id in deadUnits:
                self.children.pop(indexUnit)
            else:
                indexUnit += 1

        self.update_map_display(context)
        return

    def handle_summon_get_fetch(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        entity = next((entity for entity in self.boardLogic.entities if entity.id == action.dict['card'].id))
        charaNode = CharacterNode(entity, self, context)

        self.update_map_display(context)
    
    def handle_summon_response(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        entity = next((entity for entity in self.boardLogic.entities if entity.id == action.dict['card']))
        CharacterNode(entity, self, context)

        self.update_map_display(context)
    
    def handle_move_get(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''handle the move action given by another player'''
        
        characterToMove:None|CharacterNode = next((characNode for characNode in self.children if characNode.character.id == action.dict['targetId']), None)

        if characterToMove == None:
            return

        characterToMove.reset_layout(context)
        
        self.update_map_display(context)

        return
    
    def handle_move_response(self, action:pg.event.Event, context:dict) -> None:
        
        entityToMove = next((entity for entity in self.children if entity.card.id == action.dict['targetId']), None)
        entityToMove.reset_layout(context)
        self.targetedCharacter = None
        self.update_map_display(context)
        
        return

    def handle_click_response(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''handle the response given by core.board to update display'''
        
        self.targetedCharacter = action.dict['targetId']
        
        match action.dict['status']:
            case 'none':
                return None
            case 'select' | 'unselect':
                self.update_map_display(context)
                return None
            case 'move':
                self.handle_move_response(action, context)
                return None
            case _:
                return None
    
    def reveal_paths(self) -> None:
        '''uses the pathData array to show the local player where a unit can go'''
        for (y, x), value in np.ndenumerate(self.boardLogic.pathData):
            if value != 0:
                rect = pg.Rect(x * self.tileWidth[0], y * self.tileWidth[1], self.tileWidth[0], self.tileWidth[0])
                color = self.userSurface.get_at(rect.topleft)
                color.g = color.g >> 1
                color.r = (color.r >> 1) + 64
                pg.draw.rect(self.userSurface, color, rect)
        return None

    def update_map_display(self, context:dict) -> None:
        '''draw the board displayed on the screen based on what the player should see'''
        self.userSurface.blit(self.baseSurface, (0,0))
        #use the baseSurface surface, a reference from Board, as a base

        #TODO: FOG, FIRE AND SUCH ON USERSURFACE

        self.reveal_paths()
        #reveal paths of a selected unit

        #run draw locally
        stack = self.children[:]
        #Take all children
        while len(stack):                                   #While elements to run remain
            node = stack.pop()                              #Take the last one, further back on the screen
            stack += node.draw(self.userSurface, context)   #run it and get its children nodes
        
        return None

    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''project surface. return nothing'''

        self.finalSurface = self.userSurface.copy()

        pg.transform.scale(self.finalSurface, self.rect.size, self.surface)
        display.blit(self.surface, self.rect)
        return []

    def on_dragging(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''Dragging the map will move the map along with the cursor'''
        self.position = (self.position[0]+action.rel[0], self.position[1]+action.rel[1])
        
        nextXPos, nextYPos = self.position

        nextXPos = max(nextXPos, -self.rect.width//2)
        nextXPos = min(nextXPos, self.parent.rect.width-self.rect.width//2)
        #clamp the map on the x axis so that half of the map is always visible
        
        nextYPos = max(nextYPos, -self.rect.height//2)
        nextYPos = min(nextYPos, self.parent.rect.height-self.rect.height//2)
        #clamp the map on the y axis as well

        self.position = (nextXPos, nextYPos)

        self.rect.topleft = (self.parent.rect.left + self.position[0], self.parent.rect.top + self.position[1])

        self.reset_layout_local(context)

        return None
    
    def scale_map(self, change:float, stayCentered:bool, context:dict):
        '''change the size of the map'''
        centerOld = self.rect.center
        
        self.scale = min(max(self.scale + change, 10), 300)
        self.rect.size = (int(self.imgSizeBase[0]*(self.scale/100)), int(self.imgSizeBase[1]*(self.scale/100)))
        #find the map's new size
        
        self.surface = pg.Surface(self.rect.size)
        #create a map of the appropriate size

        self.rect.center = centerOld if stayCentered else self.parent.rect.center
        self.position = (self.rect.left - self.parent.rect.left, self.rect.top - self.parent.rect.top)
        #reset the position of the map if necessary, and update local position attribute
        
        self.update_map_display(context)
        #project the baseSurface onto the final surface
        
        self.tileWidth = (int(self.rect.width/self.sizeGrid[0]), int(self.rect.height/self.sizeGrid[1]))
        self.surface = pg.Surface(self.rect.size)
        self.reset_layout_local(context)

        return None
    
    def reset_layout(self, context:dict) -> list[Node]:
        '''the map will always recenter whenever we change the size of the screen'''
        self.rect.center = self.parent.rect.center
        self.position = (self.rect.left - self.parent.rect.left, self.rect.top - self.parent.rect.top)

        return self.children

    def zoom_in(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to change the size of the board'''
        self.scale_map(20, 1, context)
        
        return None

    def zoom_out(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to change the size of the board'''
        self.scale_map(-20, 1, context)
        return None

    def reset_zoom(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function to reset the board's size and position'''
        self.scale_map(-(self.scale-100), 0, context)
        return None
    
    def on_mouse_up(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''custom function to find clicked position and relay it back to game'''
        targetPos = (action.pos[0] - self.rect.left, action.pos[1] - self.rect.top)
        #find position relative to board
        targetPos = (targetPos[0] // self.tileWidth[0], targetPos[1] // self.tileWidth[1])
        #convert from pixel to tile

        info = {}
        info['position'] = targetPos
        info['targetId'] = self.targetedCharacter
        
        return pg.event.Event(UserEvents.BOARD_CLICK_LOCAL, info)

