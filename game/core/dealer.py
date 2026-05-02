from __future__ import annotations
import pygame as pg
import random

from .cards import Card, ModifierCard, SoldierCard, StatBuff

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game

class Player():
    '''contains a player's cards, groups and buffs, etc'''
    
    initial_groups:dict[int, StatBuff] = {}

    def __init__(self):
        cards:Card = []
    
    def generate_groups(self, rand:random.Random) -> None:
        '''generate the groups of cards buffing the soldiers'''
        numCreatedGroups = 0
        while numCreatedGroups < 5:
            groupingSet = [rand.randint(2, 5) for j in range(3)]
            if sum(groupingSet) > 10:
                groupingSet[2] = 0
            #create groups of 2 to 5 cards

            matchingBuff = StatBuff(1, 0, 0, 0)
            randbuffname = rand.randint(0, 3)
            match randbuffname:
                case 1:
                    matchingBuff = StatBuff(0,1,0,0)
                case 2:
                    matchingBuff = StatBuff(0,0,1,0)
                case 3:
                    matchingBuff = StatBuff(0,0,0,1)
            
            num = groupingSet[0]*100 + groupingSet[1]*10 + groupingSet[2]
            
            if num in Player.initial_groups:
                continue

            Player.initial_groups[num] = matchingBuff
            numCreatedGroups += 1

        return

class Deck():
    '''is deck'''
    
    cards:Card = []

    def generate_cards() -> None:
        '''generates 40 cards and adds them to the deck'''
        for i in range(10):
            new_card = ModifierCard(i//2)
            Deck.add_card(new_card)
        
        for i in range(40):
            new_card = SoldierCard(i%10, i//10)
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
        self.players:list[Player] = []

    def handle(action:pg.event.Event) -> None|pg.event.Event:
        '''handles all events related to the cards'''
        raise NotImplementedError('GET TO IT TOO')

    def add_player(self, player:Player) -> None:
        '''add a player to the game'''
        self.players.append(player)
        return

    def give_cards(self, rand:random.Random) -> None:
        '''distribute cards'''
        Deck.generate_cards()
        Deck.shuffle(rand)

        for player in self.players:
            for _ in range(10):
                player.cards.append(Deck.pop())
            player.generate_groups()
        
        return None