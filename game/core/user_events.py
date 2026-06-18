import pygame as pg

class UserEvents:
    '''full of static attributes representing custom event types'''
    #custom mouse events
    DRAG_START = pg.USEREVENT + 1               #Mouse -> Logic -> Game -> Scene (pos, buttons, touch)
    DRAGGING = pg.USEREVENT + 2                 #Mouse -> Logic -> Game -> Scene (pos, rel, buttons, touch)
    DRAG_END = pg.USEREVENT + 3                 #Mouse -> Logic -> Game -> Scene (pos, buttons, touch)

    #custom screen events
    TOGGLE_FULLSCREEN = pg.USEREVENT + 4        #Any -> Screen ()
    TOGGLE_ASPECT_RATIO = pg.USEREVENT + 5      #Any -> Screen ()

    #custom scene events
    SCENE_OPEN_SETTINGS = pg.USEREVENT + 6      #Any -> Scene ()

    SCENE_CARD_MOVE = pg.USEREVENT + 7          #CardNode -> Game -> HandNode (card:int, towards:str)
    #this action is called whenever the local player drags a card onto another card's slot. superficial

    #custom map events
    BOARD_PHASE_END = pg.USEREVENT + 20         #UNFINISHED

    BOARD_CLICK_LOCAL = pg.USEREVENT + 8        #BoardNode -> Game -> Board (position:tuple, targetId:int)
    BOARD_CLICK_RESPONSE = pg.USEREVENT + 9     #Board -> Game -> BoardNode (targetId:None|int, status:str[none, select, move, unselect])
    BOARD_MOVE = pg.USEREVENT + 10              #Board -> Game -> WEB

    #MAP_MOVE = pg.USEREVENT + 9                #TODO : UNFINISHED
    #MAP_FINISH = pg.USEREVENT + 10             #TODO : UNFINISHED
    MAP_ATTACK = pg.USEREVENT + 11              #TODO : UNFINISHED
    MAP_SUMMON = pg.USEREVENT + 12              #TODO : UNFINISHED

    #custom card events
    CARD_PHASE_END = pg.USEREVENT + 13          #UNFINISHED

    CARD_MOVE_LOCAL = pg.USEREVENT + 14         #CardNode -> Game -> Dealer (card:int, offset:int)
    CARD_MOVE_RESPONSE = pg.USEREVENT + 15      #TODO : Dealer -> HandNode, Dealer (status:bool, offset:int)
    CARD_MOVE = pg.USEREVENT + 17               #TODO : Dealer -> WEB (player:int, offset:int)

    CARD_DRAW_LOCAL = pg.USEREVENT + 18         #CardNode -> Game -> Dealer ()
    CARD_DRAW_RESPONSE = pg.USEREVENT + 19      #Dealer -> Game -> HandNode, Dealer (status:bool)
    CARD_DRAW = pg.USEREVENT + 21               #TODO : Dealer -> WEB (player:int)

    CARD_DISCARD_REQUEST = pg.USEREVENT + 22    #ButtonNode -> Game -> HandNode
    CARD_DISCARD_LOCAL = pg.USEREVENT + 23      #HandNode -> Game -> Dealer (cards:list[int])
    CARD_DISCARD_RESPONSE = pg.USEREVENT + 24   #Dealer -> Game -> Dealer, HandNode (status:bool, cards:list[int])
    CARD_DISCARD = pg.USEREVENT + 13            #TODO : Dealer -> WEB (player:int, cards:list[int])

    CARD_DESTROY_LOCAL = pg.USEREVENT + 37      #TODO : HandNode -> Game -> Dealer (cards:list[int])
    CARD_DESTROY_RESPONSE = pg.USEREVENT + 38   #Dealer -> Game -> Dealer, HandNode (status:bool, cards:list[int])
