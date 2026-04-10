#game/core/user_events.py

import pygame as pg

class UserEvents:
    TOGGLE_FULLSCREEN = pg.USEREVENT + 1
    DRAG_START = pg.USEREVENT + 2
    DRAGGING = pg.USEREVENT + 3
    DRAG_END = pg.USEREVENT + 4
    #ACTIVE = pg.USEREVENT + 5
    #INACTIVE = pg.USEREVENT + 6
    #MOVE = pg.USEREVENT + 7