import pygame as pg

from ..core.user_events import UserEvents

class Mouse():
    '''Handles position, movement and state of the mouse'''

    #mouse states
    IDLE = 0
    ACTIVE = 1
    INACTIVE = 2
    DRAGGING = 3
    DROP = 4
    
    DRAGGING_THRESHOLD = 10
    
    def __init__(self):
        self.position = (0,0)
        self.state = 0
        self.activePosition = (0,0)
    
    def handle(self, event:pg.event.Event) -> None|pg.event.Event:
        '''handles all mouse events and returns clearer instructions'''
        match event.type:
            case pg.MOUSEMOTION:
                return self.handle_motion(event)
            case pg.MOUSEBUTTONUP:
                return self.handle_up(event)
            case pg.MOUSEBUTTONDOWN:
                return self.handle_down(event)
            case _:
                return None
    
    def handle_motion(self, event:pg.event.Event) -> None|pg.event.Event:
        '''
        when moving the mouse:
            -you drag if you click and move far enough
            -you update your previous position
        '''
        self.position = event.pos
        
        if self.state == Mouse.ACTIVE:
            draggedX = self.position[0] - self.activePosition[0]
            draggedY = self.position[1] - self.activePosition[1]
            #get the distance between the clicked position and current position
            
            if abs(draggedX) > Mouse.DRAGGING_THRESHOLD or abs(draggedY) > Mouse.DRAGGING_THRESHOLD:
                #if you cliked and slid far enough, you are now dragging
                self.state = Mouse.DRAGGING
                return pg.event.Event(UserEvents.DRAG_START, event.__dict__)
    
        elif self.state == Mouse.DRAGGING:
            return pg.event.Event(UserEvents.DRAGGING, event.__dict__)
        
        #The base event mousemotion is returned if none of the above code is valid
        return event

    def handle_up(self, event:pg.event.Event) -> None|pg.event.Event:
        '''
        when releasing the mouse:
            -you drop if you were dragging
            -you release the mouse button if you were clicking
        '''
        if(event.button != 1):
            #If any button other than left click is pressed, ignore
            return None
        
        if self.state == Mouse.DRAGGING:
            self.state = Mouse.IDLE
            return pg.event.Event(UserEvents.DRAG_END, event.__dict__)
        else:
            self.state = Mouse.IDLE
            return event    #the default event is mouseup

    def handle_down(self, event:pg.event.Event) -> None|pg.event.Event:
        '''
        when clicking:
            -you remember the start pos for when you potentially drag or release
        '''
        if(event.button != 1):
            #If any button other than left click is pressed, ignore
            return None
                
        self.state = Mouse.ACTIVE
        self.activePosition = self.position
        return event

