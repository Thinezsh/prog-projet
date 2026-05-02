import pygame as pg

class UserEvents:
    '''full of static attributes representing custom event types'''
    #custom mouse events
    DRAG_START = pg.USEREVENT + 1
    DRAGGING = pg.USEREVENT + 2
    DRAG_END = pg.USEREVENT + 3

    #custom screen events
    TOGGLE_FULLSCREEN = pg.USEREVENT + 4
    TOGGLE_ASPECT_RATIO = pg.USEREVENT + 5
    
    #custom scene events
    SCENE_OPEN_SETTINGS = pg.USEREVENT + 6
    
    #custom map events
    MAP_CLICK = pg.USEREVENT + 7
    MAP_MOVE = pg.USEREVENT + 8
    MAP_FINISH = pg.USEREVENT + 9
    MAP_ATTACK = pg.USEREVENT + 10
    MAP_SUMMON = pg.USEREVENT + 11

    #custom card events
    CARD_SWITCH = pg.USEREVENT + 12
    CARD_DISCARD = pg.USEREVENT + 13
    CARD_FINISH = pg.USEREVENT + 14
    CARD_DESTROY = pg.USEREVENT + 15

