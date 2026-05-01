import pygame as pg

from ..core.user_events import UserEvents

class Keyboard:
    '''Handles pressing keys'''
    
    def handle(self, event:pg.event.Event) -> None|pg.event.Event:
        '''handles all keyboard events and returns clearer instructions'''
        match event.type:
            case pg.KEYDOWN:
                return self.handle_down(event)
            case pg.KEYUP:
                return self.handle_up(event)
            case _:
                return None
    
    def handle_down(self, event:pg.event.Event) -> None|pg.event.Event:
        '''Match a key press to an instruction (A = jump, X = sprint)'''
        match event.key:
            case pg.K_F11:
                return pg.event.Event(UserEvents.TOGGLE_FULLSCREEN)
            case pg.K_ESCAPE:
                return pg.event.Event(UserEvents.SCENE_OPEN_SETTINGS)
            case _:
                return None

    def handle_up(self, event:pg.event.Event) -> None|pg.event.Event:
        '''Match a key release to an instruction '''
        return None

