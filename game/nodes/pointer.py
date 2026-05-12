from __future__ import annotations
import pygame as pg

from ..core.user_events import UserEvents

from ..core.node import Node
from .UI import UINode

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Scene

class PointerNode(UINode):
    '''represents the pointer on the screen'''
    STATES = {
        'IDLE':0,
        'HOVER':0,
        'ACTIVE':4,
        'DRAG_CARD':5,
        'DROP_CARD':6,
        'DRAG_MAP':13,
        'DROP_MAP':0,
        'DRAG_NULL':21,
        'DROP_NULL':0
    }
    def __init__(self, parent:Scene|Node, context:dict):
        self.state = PointerNode.STATES['IDLE']
        super().__init__(self.state, (0, 0), 'ABSOLUTE_TOP_LEFT', parent, context)
    
    def handle(self, action:pg.event.Event, context:dict) -> None:
        '''mouse shows user actions'''
        match action.type:
            case UserEvents.DRAG_START:
                self.set_state('DRAG_CARD')
            
            case UserEvents.DRAGGING:
                self.position = action.pos
            
            case UserEvents.DRAG_END:
                self.set_state('DROP_CARD')
            
            case pg.MOUSEBUTTONDOWN:
                self.set_state('ACTIVE')
            
            case pg.MOUSEBUTTONUP:
                self.set_state('IDLE')
                
                state = 'HOVER' if context.get('activeElement').styleOnHover else 'IDLE'
                self.set_state(state)
            
            case pg.MOUSEMOTION:
                self.position = action.pos
                
                if self.state != 'ACTIVE':
                    state = 'HOVER' if context.get('activeElement').styleOnHover else 'IDLE'
                    self.set_state(state)
            
            case _:
                pass
    
    def run(self, context:dict) -> list[Node]:
        '''the cursor can have animation on some states, implement them here'''
        self.rect.topleft = self.position
        match self.state:
            case 'HOVER':
                self.index = PointerNode.STATES['HOVER']
                self.index += ((context.get('tick')%context.get('fpsTarget'))*2  // context.get('fpsTarget')) * 2
                self.set_atlas_img(self.index)
            
            case _:
                pass
        return self.children

    def set_state(self, state:str) -> None:
        '''set state and corresponding index'''
        self.state = state
        self.index = PointerNode.STATES[state]
        self.set_atlas_img(self.index)
