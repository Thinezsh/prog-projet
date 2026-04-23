import pygame as pg

class UserEvents:
    '''full of static attributes representing custom event types'''
    TOGGLE_FULLSCREEN = pg.USEREVENT + 1
    DRAG_START = pg.USEREVENT + 2
    DRAGGING = pg.USEREVENT + 3
    DRAG_END = pg.USEREVENT + 4
    MAP_CLICK = pg.USEREVENT + 5
    TOGGLE_ASPECT_RATIO = pg.USEREVENT + 6
    OPEN_SETTINGS = pg.USEREVENT + 7