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
    
    SCENE_CARD_MOVE = pg.USEREVENT + 7
    
    #custom map events
    MAP_CLICK = pg.USEREVENT + 8
    MAP_MOVE = pg.USEREVENT + 9
    MAP_FINISH = pg.USEREVENT + 10
    MAP_ATTACK = pg.USEREVENT + 11
    MAP_SUMMON = pg.USEREVENT + 12

    #custom card events
    CARD_FINISH = pg.USEREVENT + 14
    
    CARD_MOVE_LOCAL = pg.USEREVENT + 16
    CARD_MOVE = pg.USEREVENT + 17
    
    CARD_DRAW_LOCAL = pg.USEREVENT + 18
    CARD_DRAW_RESPONSE = pg.USEREVENT + 19
    CARD_DRAW = pg.USEREVENT + 21

    CARD_DISCARD_REQUEST = pg.USEREVENT + 22
    CARD_DISCARD_LOCAL = pg.USEREVENT + 23
    CARD_DISCARD_RESPONSE = pg.USEREVENT + 24
    CARD_DISCARD = pg.USEREVENT + 13

