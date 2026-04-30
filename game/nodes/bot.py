import pygame as pg
from game.core.node import Node
from game.nodes.card import CardNode
from game.nodes.card_interface import PlayerCardInterface
from game.nodes.cardarea import CardAreaNode
from game.nodes.deck import Deck
from game.nodes.group_manager import CardGroupManager
from game.nodes.soldier_card import SoldierCard


class BotNode(Node):
    ## Represents a bot's AI, but will not try to steal your job.

    # random ramblings related to bot ai:
    # - always knows what arrangements are possible, picks one depending on the situation
    # - if a lot of enemies in close proximities

    player_ui:PlayerCardInterface
    deck:Deck
    group_manager:CardGroupManager

    def __init__(self, parent, context, player_ui):
        super().__init__(pg.Surface((1,1)),(0,0), parent, context)
        self.player_ui = player_ui

    def reorder_cards(self):
        card_area:CardAreaNode = self.player_ui.card_area
        arrangements = self.group_manager.initial_groups
        arrangement_keys = list(arrangements.keys())
        card_list = sorted(card_area.children, key=lambda k : int(k.soldier.suit) if issubclass(k.__class__, SoldierCard) else 4)
        card_count_per_suit:list[int] = [0,0,0,0,0]
        cards_per_suit:list[list[CardNode]] = [[],[],[],[],[]]
        for card in card_list:
            suit = card.soldier.suit if issubclass(card.__class__, SoldierCard) else 4
            card_count_per_suit[suit] += 1
            cards_per_suit[suit].append(card)
        card_count_per_suit.pop() # ignore modifiers (modifiers are last ids)
        picked_arrangement = 0
        picked_list_thing:list[int] = []
        for i in range(len(arrangements)):
            relevant_pairs:list[int] = []
            arr = arrangement_keys[i]
            list_thing = [int(k) for k in str(arr)]
            if list_thing[len(list_thing)-1] == 0:
                list_thing.pop() # ignore zeros
            # a "pair" well more like a number of paired cards (2-??)
            for pair in list_thing:
                if pair in card_count_per_suit:
                    pos = card_count_per_suit.index(pair)
                    if pos not in relevant_pairs:
                        relevant_pairs.append(pos)

            #uhm. now relevant_pairs contains every "pair" that matches the number of cards of a pair of that arrangement.

            # okay so list_thing represents the current arrangement in integer list form
            if len(relevant_pairs) < len(list_thing):
                continue
            # check if we have the same amount of numbers (we could have 223 against 233)

            relevant_pairs_copy = relevant_pairs.copy()
            for thing in list_thing:
                if thing in relevant_pairs_copy:
                    relevant_pairs_copy.remove(thing)
            if len(relevant_pairs_copy) != 0:
                continue


            picked_arrangement = arrangement_keys[i]
            picked_list_thing = list_thing
            break
        if picked_arrangement == 0: # no valid pairs
            card_area.children = card_list # just regular sorted thing.
        else:
            # Sort!
            final_order = []
            for num in picked_list_thing:
                id_to_pick = card_count_per_suit.index(num)
                final_order += cards_per_suit[id_to_pick]
                card_count_per_suit.pop(id_to_pick)
                cards_per_suit.pop(id_to_pick)
            for group in cards_per_suit:
                final_order += group
            card_area.children = final_order
            pass
