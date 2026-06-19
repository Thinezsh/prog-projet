from __future__ import annotations
import pygame as pg
import random
from typing import Callable

from .cards import Card, ModifierCard, SoldierCard, StatBuff
from .player import Player
from .user_events import UserEvents

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game

class Hand():
    '''contains a player's cards, groups and buffs, etc'''

    initial_groups:dict[int, StatBuff] = {}
    team_id:int = -1 # Change that!

    def __init__(self, team:int):
        self.cards:list[Card] = []
        self.cardLimit = 10
        self.discardLimit = 3
        self.team_id = team

    def generate_groups(self, rand:random.Random):
        """Set up the "buffed groups", which are groupings of cards that give bonuses"""
        for i in range(5):
            thing = [rand.randint(2,5) for j in range(3)]
            if thing[0]+thing[1]+thing[2] > 10:
                thing[2] = 0
            buff = StatBuff(1,0,0,0)
            randbuffname = rand.randint(0,3)
            match randbuffname:
                case 1:
                    buff = StatBuff(0,1,0,0)
                case 2:
                    buff = StatBuff(0,0,1,0)
                case 3:
                    buff = StatBuff(0,0,0,1)

            num = thing[0]*100 + thing[1]*10 + thing[2]
            if num in self.initial_groups:
                i -= 1
                continue
            self.initial_groups[num] = buff

    def get_current_bonus(self, combo_list:list[list]) -> StatBuff|None:
        """Gives you the stat bonus associated with that arrangement of cards, or None."""
        combonumber:int = 0
        for combo in combo_list:
            combonumber = combonumber * 10 + len(combo)
        if combonumber < 100: # case where we got 2 groups
            combonumber *= 10
            # don't even consider the case where there's only one group because it cannot generate a valid group
        if combonumber in self.initial_groups:
            return self.initial_groups[combonumber]
        return None



class Deck():
    '''is deck'''

    cards:list[Card] = []

    def generate_cards() -> None:
        '''generates 40 cards and adds them to the deck'''
        for i in range(10):
            new_card = ModifierCard(i, i//2, 0)
            Deck.add_card(new_card)

        for i in range(40):
            new_card = SoldierCard(10+i, i%10, i//10, 0)
            Deck.add_card(new_card)

        return None

    def add_card(card:Card) -> bool:
        '''adds a card to the deck'''
        Deck.cards.append(card)

        return True

    def shuffle(rand:random.Random) -> None:
        '''shuffle the deck'''
        rand.shuffle(Deck.cards)
        return None

class Dealer():
    '''takes care of players' cards'''

    def __init__(self, parent:Game):
        self.gameObject = parent
        self.players:list[Hand] = []
        self.playerLocalIndex = 0
        self.numPlayers = 0

    def is_our_turn(self) -> int:
        '''tells us if it is our turn'''

        turn = self.get_turn() % (self.numPlayers*2)
        #if 4 players, 0 through 7 with even numbers card phase, odd numbers soldier phase

        turn = turn // 2

        return self.playerLocalIndex == turn

    def get_phase(self) -> int:
        '''tells us the phase of whichever player's turn it is'''
        return self.get_turn() % 2

    def is_our_phase(self) -> bool:
        '''tells us if it is the dealer's phase of whichever player's turn'''
        return self.get_phase() == 0

    def find_card_hand(self, id:int) -> Hand|None:
        '''find the hand containing a card through its id'''
        for hand in self.players:
            if id in [card.id for card in hand.cards]:
                return hand

        return None

    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handles all events related to the cards'''
        result = None
        match action.type:
            case UserEvents.CARD_MOVE_LOCAL:
                result = self.handle_move_local(action)
            case UserEvents.CARD_DRAW_LOCAL:
                result = self.handle_draw_deck_local(action)
            case UserEvents.CARD_DRAW_RESPONSE:
                result = self.handle_draw_response(action)
            case UserEvents.CARD_DISCARD_LOCAL:
                result = self.handle_discard_local(action)
            case UserEvents.CARD_DISCARD_RESPONSE:
                result = self.handle_discard_response(action)
            case UserEvents.CARD_MOVE_RESPONSE:
                result = self.handle_move_response(action)
            case UserEvents.CARD_MOVE_GET:
                result = self.handle_move_get(action)
            case UserEvents.CARD_PHASE_END_LOCAL:
                result = self.handle_phase_end_local(action)
            case UserEvents.CARD_PHASE_END_RESPONSE:
                result = self.handle_phase_end_response(action)
            case UserEvents.CARD_DISCARD_GET:
                result = self.handle_discard_get(action)
            case UserEvents.CARD_DRAW_GET:
                result = self.handle_draw_get(action)
            case UserEvents.CARD_CONSUME_LOCAL:
                result = self.handle_consume_local(action)
            case UserEvents.CARD_CONSUME_RESPONSE:
                result = self.handle_consume_response(action)
            case UserEvents.CARD_CONSUME_GET:
                result = self.handle_consume_get(action)
            case UserEvents.BOARD_SUMMON_LOCAL:
                result = self.handle_summon_local(action)
            case UserEvents.BOARD_SUMMON_GET:
                result = self.handle_summon_get(action)
            case UserEvents.BOARD_PHASE_END_RESPONSE:
                result = self.handle_board_phase_end_response(action)
            case UserEvents.BOARD_PHASE_END_GET_RESPONSE:
                result = self.handle_board_phase_end_response(action)
            case _:
                pass
        return result
    
    def handle_board_phase_end_response(self, action:pg.event.Event) -> None|pg.event.Event:
        if action.dict['status'] == False:
            return
        
        deadUnits = action.dict['dead']

        for deadUnit in deadUnits:
            deadUnitHand = self.find_card_hand(deadUnit)
            idsOfHand = [card.id for card in deadUnitHand.cards]

            indexOfDead = idsOfHand.index(deadUnit)

            deadCard = deadUnitHand.pop(indexOfDead)
            idsOfHand.pop(indexOfDead)

            Deck.insert(0, deadCard)

        return 
    
    def handle_summon_get(self, action:pg.event.Event) -> None|pg.event.Event:
        handToUse = self.players[action.dict['player']]
        action.dict['card'] = next((card for card in handToUse.cards if card.id == action.dict['card']))

        return pg.event.Event(UserEvents.BOARD_SUMMON_GET_FETCH, action.dict)
    
    def handle_summon_local(self, action:pg.event.Event) -> None|pg.event.Event:
        
        cardsToSummon = action.dict['cards']

        if len(cardsToSummon) != 1:
            return None

        handInQuestion = self.find_card_hand(cardsToSummon[0])

        info = {}
        info['card'] = next((cardObj for cardObj in handInQuestion.cards if cardObj.id in cardsToSummon), None)

        if info['card'] == None:
            return None
        
        if isinstance(info['card'], ModifierCard):
            return None

        return pg.event.Event(UserEvents.BOARD_SUMMON_FETCH, info)

    def handle_consume_get(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handle other people consuming cards'''
        #(status:bool, player, eventType, modCard:int, solCard:int)
        handToConsumeCardsFrom = self.find_card_hand(action.dict['modCard'])

        idsOfHand = [card.id for card in handToConsumeCardsFrom.cards]

        modCard = idsOfHand.index(action.dict['modCard'])
        solCard = idsOfHand.index(action.dict['solCard'])

        handToConsumeCardsFrom.cards[modCard].apply_modifier(handToConsumeCardsFrom.cards[solCard])

        Deck.cards.insert(0, handToConsumeCardsFrom.cards.pop(modCard))
        
        return

    def handle_consume_response(self, action:pg.event.Event) -> None|pg.event.Event:
        '''broadcast consume response'''
        if action.dict['status'] == True:
            action.dict['player'] = self.playerLocalIndex
            return pg.event.Event(UserEvents.CARD_CONSUME, action.dict)
        else:
            return None

    def handle_consume_local(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handle consuming cards'''
        cardsToDiscard = action.dict.get('cards')

        info = {}
        info['status'] = False
        
        if not (self.is_our_turn() and self.is_our_phase()):
            return pg.event.Event(UserEvents.CARD_DISCARD_RESPONSE, info)

        if len(cardsToDiscard) != 2:
            return pg.event.Event(UserEvents.CARD_DISCARD_RESPONSE, info)
        
        handToManipulate = self.players[self.playerLocalIndex]
        idsOfHand = [card.id for card in handToManipulate.cards]

        firstCard = idsOfHand.index(cardsToDiscard[0])
        secondCard = idsOfHand.index(cardsToDiscard[1])

        if isinstance(handToManipulate.cards[firstCard], ModifierCard) and isinstance(handToManipulate.cards[secondCard], SoldierCard):
            modCard = firstCard
            info['modCard'] = cardsToDiscard[0]
            solCard = secondCard
            info['solCard'] = cardsToDiscard[1]
        elif isinstance(handToManipulate.cards[firstCard], SoldierCard) and isinstance(handToManipulate.cards[secondCard], ModifierCard):
            solCard = firstCard
            info['solCard'] = cardsToDiscard[0]
            modCard = secondCard
            info['modCard'] = cardsToDiscard[1]
        else:
            return pg.event.Event(UserEvents.CARD_DISCARD_RESPONSE, info)
        
        handToManipulate.cards[modCard].apply_modifier(handToManipulate.cards[solCard])
        #apply the modifier to the card

        Deck.cards.insert(0, handToManipulate.cards.pop(modCard))
        
        info['status'] = True

        print('eiubzeipubz', info)

        return pg.event.Event(UserEvents.CARD_CONSUME_RESPONSE, info)
    
    def handle_discard_get(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handles other players' discard'''
        print(action.dict)
        handToDiscardCardsFrom = self.find_card_hand(action.dict['cards'][0])

        print('aoufoaeb', action.dict)

        if handToDiscardCardsFrom == None:
            return

        idsOfHand = [card.id for card in handToDiscardCardsFrom.cards]

        for id in action.dict['cards']:
            indexOfCardToRemove = idsOfHand.index(id)
            Deck.cards.insert(0, handToDiscardCardsFrom.cards.pop(indexOfCardToRemove))
            idsOfHand.pop(indexOfCardToRemove)

        return None
    
    def handle_draw_get(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handles other players' draw'''
        handInQuestion = self.players[action.dict['player']]
        
        card = Deck.cards.pop()
        card.team_id = handInQuestion.team_id
        handInQuestion.cards.append(card)
        
        return None
    
    def handle_phase_end_local(self, action) -> None|pg.event.Event:
        '''handle player wanting to end phase'''
        info = {}
        info['player'] = self.playerLocalIndex

        if self.is_our_turn() and self.is_our_phase():
            info['status'] = True
        else:
            info['status'] = False
        
        return pg.event.Event(UserEvents.CARD_PHASE_END_RESPONSE, info)

    def handle_phase_end_response(self, action) -> None|pg.event.Event:
        '''if the phase end was valid, broadcast'''
        if action.dict['status'] == True:
            return pg.event.Event(UserEvents.CARD_PHASE_END, action.dict)
        
        return None

    def handle_move_get(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handle card moving from other players'''
        #(status, player:int, card:int, offset:int)
        def move(hand:Hand, index1:int, index2:int) -> None:
            pluckedCard = hand.cards.pop(index1)
            hand.cards.insert(index2, pluckedCard)
            return None

        handToMove = next((player for player in self.players if player.team_id == action.dict['player']), None)
        
        cardIndex = [card.id for card in handToMove.cards].index(action.dict['card'])

        move(handToMove, cardIndex, cardIndex + action.dict.get('offset'))

        return

    def can_be_discardable(self, card:Card, hand:Hand) -> bool:
        '''custom check to find if a card can be discarded'''
        if len(hand.cards) == 1 or hand.discardLimit == 0:
            return False

        return True

    def handle_discard_local(self, action:pg.event.Event) -> None|pg.event.Event:
        '''discard all cards from the deck and such'''
        cardsToDiscard = action.dict.get('cards')
        handToManipulate = self.players[self.playerLocalIndex]

        info = {}
        info['status'] = False
        info['cards'] = []

        if not (self.is_our_turn() and self.is_our_phase()):
            return pg.event.Event(UserEvents.CARD_DISCARD_RESPONSE, info)

        cardIndex = 0
        while cardIndex < len(handToManipulate.cards):
            card = handToManipulate.cards[cardIndex]
            if card.id in cardsToDiscard and self.can_be_discardable(card, handToManipulate):
                Deck.cards.insert(0, handToManipulate.cards.pop(cardIndex))
                info['status'] = True
                info['cards'] += [card.id]
                handToManipulate.discardLimit -= 1
            else:
                cardIndex += 1

        return pg.event.Event(UserEvents.CARD_DISCARD_RESPONSE, info)

    def handle_discard_response(self, action:pg.event.Event) -> None|pg.event.Event:
        '''reroute a response event into a broadcasting event'''
        if action.dict.get('status') == False:
            return None

        info = {}
        info['player'] = self.playerLocalIndex
        info['cards'] = action.dict.get('cards')
        return pg.event.Event(UserEvents.CARD_DISCARD, info)

    def handle_move_local(self, action:pg.event.Event) -> None|pg.event.Event:
        '''the card needs to insert itself somewhere else. for the local player'''
        def move(hand:Hand, index1:int, index2:int) -> None:
            pluckedCard = hand.cards.pop(index1)
            hand.cards.insert(index2, pluckedCard)
            return None
        #swaps two cards in a hand

        info = {}
        info['status'] = False
        info['player'] = self.playerLocalIndex
        info['card'] = action.card
        info['offset'] = action.dict.get('offset')

        if action.dict.get('offset') == 0 or not (self.is_our_turn() and self.is_our_phase()):
            return pg.event.Event(UserEvents.CARD_MOVE_RESPONSE, info)
        #if the card was moved in place, don't do anything

        info['status'] = True
        cardHand = self.players[self.playerLocalIndex]
        cardIndex = [card.id for card in cardHand.cards].index(action.dict['card'])

        move(cardHand, cardIndex, cardIndex + action.dict.get('offset'))

        return pg.event.Event(UserEvents.CARD_MOVE_RESPONSE, info)

    def handle_move_response(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handle the response of the dealer regarding the card moving. broadcast if valid'''
        if action.dict['status'] == False:
            return None
        #if the local player's action was invalid, don't broadcast it

        action.dict['player'] = self.playerLocalIndex
        return pg.event.Event(UserEvents.CARD_MOVE, action.dict)


    def handle_draw_deck_local(self, action:pg.event.Event) -> None|pg.event.Event:
        '''check and add a card to the local player'''

        info = {}

        cardHand = self.players[self.playerLocalIndex]

        if len(cardHand.cards) >= cardHand.cardLimit or len(Deck.cards) == 0 or not(self.is_our_turn() and self.is_our_phase()):
            info['status'] = False
        else:
            info['status'] = True
            print([card.id for card in cardHand.cards])
            card = Deck.cards.pop()
            card.team_id = cardHand.team_id
            cardHand.cards.append(card)
            print([card.id for card in cardHand.cards])

        return pg.event.Event(UserEvents.CARD_DRAW_RESPONSE, info)

    def handle_draw_response(self, action:pg.event.Event) -> None|pg.event.Event:
        '''reroute a response event into a broadcasting event'''
        if action.dict.get('status') == False:
            return None

        info = {}
        info['player'] = self.playerLocalIndex
        return pg.event.Event(UserEvents.CARD_DRAW, info)

    def add_player(self, player:Hand) -> None:
        '''add a player to the game'''
        self.players.append(player)
        return None

    def generate_cards(self, rand:random.Random) -> None:
        '''distribute cards'''
        Deck.generate_cards()
        Deck.shuffle(rand)

        return None

    def start(self, players:list[Player], playerLocalIndex:int, numPlayers:int, get_turn:Callable, rand:random.Random) -> None:
        '''gives hands to players'''

        self.playerLocalIndex = playerLocalIndex
        self.numPlayers = numPlayers
        self.get_turn = get_turn

        for player in players:
            #for every player in the match
            hand = Hand(player.team_id)
            for _ in range(hand.cardLimit - 1):
                #make a hand with 10 cards
                card = Deck.cards.pop()
                card.team_id = hand.team_id
                hand.cards.append(card)
            # generate the target groups
            hand.generate_groups(rand)
            player.hand = hand
            self.players.append(hand)
            #and tie everything to them
