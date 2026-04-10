# game/core/nodes/pointer.py
from .UI import UINode
import pygame as pg
from ..user_events import UserEvents
from ..node import Node
from ..scene import Scene

class PointerNode(UINode):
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
    def __init__(self, index, position, parent):
        super().__init__(index, position, parent)
        self.state = 0
    
    def handle(self, action:pg.event.Event, activeElement:None|Node|Scene) -> None:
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
                state = 'HOVER' if activeElement and activeElement.styleOnHover else 'IDLE'
                self.set_state(state)
            case pg.MOUSEMOTION:
                self.position = action.pos
                if self.state != 'ACTIVE':
                    state = 'HOVER' if activeElement and activeElement.styleOnHover else 'IDLE'
                    self.set_state(state)
            case _:
                pass
    
    def run(self, cxt:dict) -> list[Node]:
        self.rect.topleft = self.position
        match self.state:
            case 'HOVER':
                self.index = PointerNode.STATES['HOVER'] + ((cxt.get('tick')%cxt.get('fpsTarget'))*2  // cxt.get('fpsTarget')) * 2
                self.set_atlas_img(self.index)
            case _:
                pass
        return self.children

    def set_state(self, state:str) -> None:
        self.state = state
        self.index = PointerNode.STATES[state]
        self.set_atlas_img(self.index)
