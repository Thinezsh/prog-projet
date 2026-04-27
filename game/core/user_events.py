import pygame as pg

class UserEvents:
    '''full of static attributes representing custom event types'''
    #custom mouse events
    DRAG_START = pg.USEREVENT + 2
    DRAGGING = pg.USEREVENT + 3
    DRAG_END = pg.USEREVENT + 4

    #custom screen events
    TOGGLE_FULLSCREEN = pg.USEREVENT + 1
    TOGGLE_ASPECT_RATIO = pg.USEREVENT + 6
    
    #custom scene events
    OPEN_SETTINGS = pg.USEREVENT + 7
    
    #custom node events
    MAP_CLICK = pg.USEREVENT + 5