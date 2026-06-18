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

    BOARD_CLICK_LOCAL = pg.USEREVENT + 10       #BoardNode -> Game -> Board (position:tuple, targetId:int)
    BOARD_CLICK_RESPONSE = pg.USEREVENT + 11    #Board -> Game -> BoardNode (targetId:None|int, status:str[none, select, move, unselect])
    BOARD_MOVE = pg.USEREVENT + 12              #Board -> Game -> Logic(web) (player:int, targetId:None|int, status:str[none, select, move, unselect])
    BOARD_MOVE_GET = pg.USEREVENT + 13          #Logic(web) -> Game -> Board (player:int, eventType:int, targetId:None|int, status:str[none, select, move, unselect], [position:tuple])

    #custom card events
    CARD_PHASE_END_LOCAL = pg.USEREVENT + 14    #Button -> Dealer
    CARD_PHASE_END_RESPONSE = pg.USEREVENT + 15 #Dealer -> Scene, Dealer (player:int, status:bool)
    CARD_PHASE_END = pg.USEREVENT + 16          #Game -> WEB (player:int)
    CARD_PHASE_END_GET = pg.USEREVENT + 17      #WEB -> Game (player:int, eventType:int)

    CARD_MOVE_LOCAL = pg.USEREVENT + 18         #CardNode -> Game -> Dealer (card:int, offset:int)
    CARD_MOVE_RESPONSE = pg.USEREVENT + 19      #Dealer -> HandNode, Dealer (status:bool, card:int, offset:int)
    CARD_MOVE = pg.USEREVENT + 20               #Dealer -> Logic(web) (status, player:int, card:int, offset:int)
    CARD_MOVE_GET = pg.USEREVENT + 21           #Logic(web) -> (status, player:int, card:int, offset:int)

    CARD_DRAW_LOCAL = pg.USEREVENT + 22         #CardNode -> Game -> Dealer ()
    CARD_DRAW_RESPONSE = pg.USEREVENT + 23      #Dealer -> Game -> HandNode, Dealer (status:bool)
    CARD_DRAW = pg.USEREVENT + 24               #TODO : Dealer -> Logic(web) (player:int)
    CARD_DRAW_GET = pg.USEREVENT + 25           #TODO : Logic(web) -> (player:int, eventType:int)

    CARD_DISCARD_REQUEST = pg.USEREVENT + 26    #ButtonNode -> Game -> HandNode
    CARD_DISCARD_LOCAL = pg.USEREVENT + 27      #HandNode -> Game -> Dealer (cards:list[int])
    CARD_DISCARD_RESPONSE = pg.USEREVENT + 28   #Dealer -> Game -> Dealer, HandNode (status:bool, cards:list[int])
    CARD_DISCARD = pg.USEREVENT + 29            #TODO : Dealer -> Logic(web) (player:int, cards:list[int])
    CARD_DISCARD_GET = pg.USEREVENT + 30        #TODO : Logic(web) -> (player:int, eventType:int)

    PLAYER_ADDED = pg.USEREVENT + 31            #Logic(web) -> Game (player, eventType)
    MAP_INFO = pg.USEREVENT + 32                #Logic(web) -> Game (eventType:int, playerNum, host, seed, sizeGrid)
    START_GAME = pg.USEREVENT + 33              #Logic(web) -> Game (eventType:int, player:int)

    PING = pg.USEREVENT + 34                    #WEB (player)
    PONG = pg.USEREVENT + 35                    #WEB (player)

    NETWORK_ERROR = pg.USEREVENT + 36           #WEB -> Game
    PLAYER_READY_LOCAL = pg.USEREVENT + 37      #Scene -> Game
    PLAYER_READY = pg.USEREVENT + 38            #Game -> WEB

    CARD_CONSUME_REQUEST = pg.USEREVENT + 41    #TODO : Scene -> Hand
    CARD_CONSUME_LOCAL = pg.USEREVENT + 42      #TODO : Hand -> Dealer
    CARD_CONSUME_RESPONSE = pg.USEREVENT + 43   #TODO : Dealer -> Scene, Dealer
    CARD_CONSUME = pg.USEREVENT + 44            #TODO : Game -> WEB

    BOARD_SUMMON_REQUEST = pg.USEREVENT + 45    #TODO : Scene -> Hand
    BOARD_SUMMON_LOCAL = pg.USEREVENT + 46      #TODO : Hand -> Board
    BOARD_SUMMON_RESPONSE = pg.USEREVENT + 47   #TODO : Board -> Scene, Board
    BOARD_SUMMON = pg.USEREVENT + 53            #TODO : Game -> WEB
    BOARD_SUMMON_GET = pg.USEREVENT + 48        #TODO : Logic(web) -> Board

    BOARD_PHASE_END_LOCAL = pg.USEREVENT + 49   #TODO : Scene -> Board
    BOARD_PHASE_END_RESPONSE = pg.USEREVENT + 50#TODO : Board -> Scene, Board
    BOARD_PHASE_END = pg.USEREVENT + 51         #TODO : Game -> WEB
    BOARD_PHASE_END_GET = pg.USEREVENT + 52      #TODO : Logic(web) -> Game