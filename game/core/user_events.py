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

    BOARD_CLICK_LOCAL = pg.USEREVENT + 8        #BoardNode -> Game -> Board (position:tuple, targetId:int)
    BOARD_CLICK_RESPONSE = pg.USEREVENT + 9     #Board -> Game -> BoardNode (targetId:None|int, status:str[none, select, move, unselect])
    BOARD_MOVE = pg.USEREVENT + 10              #Board -> Game -> Logic(web) (player:int, targetId:None|int, status:str[none, select, move, unselect])
    BOARD_MOVE_GET = pg.USEREVENT + 11          #Logic(web) -> Game -> Board (player:int, eventType:int, targetId:None|int, status:str[none, select, move, unselect], [position:tuple])

    #custom card events
    CARD_PHASE_END_LOCAL = pg.USEREVENT + 12    #Button -> Dealer
    CARD_PHASE_END_RESPONSE = pg.USEREVENT + 13 #Dealer -> Scene, Dealer (player:int, status:bool)
    CARD_PHASE_END = pg.USEREVENT + 14          #Game -> WEB (player:int)
    CARD_PHASE_END_GET = pg.USEREVENT + 15      #WEB -> Game (player:int, eventType:int)

    CARD_MOVE_LOCAL = pg.USEREVENT + 16         #CardNode -> Game -> Dealer (card:int, offset:int)
    CARD_MOVE_RESPONSE = pg.USEREVENT + 17      #Dealer -> HandNode, Dealer (status:bool, card:int, offset:int)
    CARD_MOVE = pg.USEREVENT + 18               #Dealer -> Logic(web) (status, player:int, card:int, offset:int)
    CARD_MOVE_GET = pg.USEREVENT + 19           #Logic(web) -> (status, player:int, card:int, offset:int)

    CARD_DRAW_LOCAL = pg.USEREVENT + 20         #CardNode -> Game -> Dealer ()
    CARD_DRAW_RESPONSE = pg.USEREVENT + 21      #Dealer -> Game -> HandNode, Dealer (status:bool)
    CARD_DRAW = pg.USEREVENT + 22               #Dealer -> Logic(web) (player:int)
    CARD_DRAW_GET = pg.USEREVENT + 23           #Logic(web) -> (player:int, eventType:int)

    CARD_DISCARD_REQUEST = pg.USEREVENT + 24    #ButtonNode -> Game -> HandNode
    CARD_DISCARD_LOCAL = pg.USEREVENT + 25      #HandNode -> Game -> Dealer (cards:list[int])
    CARD_DISCARD_RESPONSE = pg.USEREVENT + 26   #Dealer -> Game -> Dealer, HandNode (status:bool, cards:list[int])
    CARD_DISCARD = pg.USEREVENT + 27            #Dealer -> Logic(web) (player:int, cards:list[int])
    CARD_DISCARD_GET = pg.USEREVENT + 28        #Logic(web) -> (player:int, eventType:int)

    PLAYER_ADDED = pg.USEREVENT + 29            #Logic(web) -> Game (player, eventType)
    MAP_INFO = pg.USEREVENT + 30                #Logic(web) -> Game (eventType:int, playerNum, host, seed, sizeGrid)
    START_GAME = pg.USEREVENT + 31              #Logic(web) -> Game (eventType:int, player:int)

    PING = pg.USEREVENT + 32                    #WEB (player)
    PONG = pg.USEREVENT + 33                    #WEB (player)

    NETWORK_ERROR = pg.USEREVENT + 34           #WEB -> Game
    PLAYER_READY_LOCAL = pg.USEREVENT + 35      #Scene -> Game
    PLAYER_READY = pg.USEREVENT + 36            #Game -> WEB

    CARD_CONSUME_REQUEST = pg.USEREVENT + 37    #Scene -> Hand
    CARD_CONSUME_LOCAL = pg.USEREVENT + 38      #Hand -> Dealer (cards:list[int])
    CARD_CONSUME_RESPONSE = pg.USEREVENT + 39   #Dealer -> Scene, Dealer (status:bool, modCard:int, solCard:int)
    CARD_CONSUME = pg.USEREVENT + 40            #Game -> WEB (status:bool, player, modCard:int, solCard:int)
    CARD_CONSUME_GET = pg.USEREVENT + 41        #Logic(web) -> Game (status:bool, player, eventType, modCard:int, solCard:int)

    BOARD_SUMMON_REQUEST = pg.USEREVENT + 42    #Scene -> Hand 
    BOARD_SUMMON_LOCAL = pg.USEREVENT + 43      #Hand -> Dealer (cards:list[int])
    BOARD_SUMMON_FETCH = pg.USEREVENT + 44      #Dealer -> Board (card:Card)
    BOARD_SUMMON_RESPONSE = pg.USEREVENT + 45   #Board -> Scene, Board (card:int, position:tuple)
    BOARD_SUMMON = pg.USEREVENT + 46            #Game -> WEB (player:int, card:int, position:tuple)
    BOARD_SUMMON_GET = pg.USEREVENT + 47        #Logic(web) -> Board (player:int, typeEvent:int, card:int, position:tuple)
    BOARD_SUMMON_GET_FETCH = pg.USEREVENT + 48  #Dealer -> Board, Scene (player:int, typeEvent:int, card:Card, position:tuple)

    BOARD_PHASE_END_LOCAL = pg.USEREVENT + 49   #Scene -> Board
    BOARD_PHASE_END_RESPONSE = pg.USEREVENT + 50#Board -> Scene, Board (status, dead:list[int])
    BOARD_PHASE_END = pg.USEREVENT + 51         #Game -> WEB (status, player)
    BOARD_PHASE_END_GET = pg.USEREVENT + 52     #Logic(web) -> Board (eventType, status, player)
    BOARD_PHASE_END_GET_RESPONSE = pg.USEREVENT + 53#Board -> Dealer, Card, BoardNode (eventType, status, player)
    