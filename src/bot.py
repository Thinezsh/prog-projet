from src.drawable import Drawable
from src.card_area import CardArea
from src.deck import Deck
from src.card_group_manager import CardGroupManager

class Bot(Drawable):
    ## Represents a bot's AI, but will not try to steal your job.

    # random ramblings related to bot ai:
    # - always knows what arrangements are possible, picks one depending on the situation
    # - if a lot of enemies in close proximities

    card_area:CardArea
    deck:Deck

    def __init__(self, card_area, deck):
        self.card_area = card_area

    def draw(self, screen):
        self.card_area.draw(screen)
        self.deck.draw(screen)

    def reorder_cards(self, group_manager:CardGroupManager):
        card_area:CardArea = self.card_area
        arrangements = group_manager.initial_groups
        card_list = sorted(card_area, lambda k : k.soldier.suit if issubclass(k.__class__, SoldierCard) else 4)
        card_count_per_suit:list[int] = [0,0,0,0,0]
        for card in card_area.children:
            card_count_per_suit[card.soldier.suit if issubclass(card.__class__, SoldierCard) else 4] += 1
        card_count_per_suit.pop() # ignore modifiers (modifiers are last ids)
        for i in range(len(arrangements)):
            relevant_pairs:list[int]
            arr = arrangements.keys()[i]
            list_thing = [int(k) for k in str(arr).split("")]
            if list_thing[len(list_thing)-1] == 0:
                list_thing.pop()
            # a "pair" well more like a number of paired cards (2-??)
            for pair in list_thing:
                if pair in card_count_per_suit:
                    pos = card_count_per_suit.index(pair)
                    if not pos in relevant_pairs:
                        relevant_pairs.append(pos)
        
            #uhm. now relevant_pairs contains every pair we'd need for that arrangement.

                    

