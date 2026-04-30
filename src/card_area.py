
from colorsys import hsv_to_rgb
from typing import Callable
from pygame import Color
from src.card import Card
from src.drawable import Drawable, pygame
from src.soldier_card import SoldierCard
from src.soldier_data import SoldierData


class CardArea(Drawable):
    card_limit:int = 10
    size:tuple[float, float] = (0,0)
    on_reordered:list[Callable[ [list[list[Card]]], None ]] = []
    can_be_interacted_with:bool = True
    can_be_sorted:bool = True

    # Number of cards to reach the whole width.
    def __init__(self, size:tuple[float, float]) -> None:
        super().__init__()
        self.size = size
        self.on_reordered.append(self.color_cards_based_on_group)

    def process(self):
        i = 0
        card_count = len(self.children)
        effective_width = min(self.size[0], Card.width*0.8*card_count)
        offset = (self.size[0] - effective_width)/2.0
        for card in self.children: # Held detection
            if issubclass(card.__class__, Card) and card.held:
                # we found the held card
                # get its position among the stack, and if different from i, just move it
                pos_in_hand = ((card.x - (self.x+offset))/effective_width) * card_count
                rounded_pos:int = round(pos_in_hand)
                if rounded_pos != i and rounded_pos >= 0 and rounded_pos < card_count and abs(pos_in_hand-i) > 1.0:
                    self.children.remove(card)
                    self.children.insert(rounded_pos, card)
                break # no need for the rest of the loop lmao
            i += 1

        i = 0 # reusing variables in the big 26 :skull:

        for card in self.children:
            if issubclass(card.__class__, Card) and not card.held:
                card.x = pygame.math.lerp(
                    card.x,
                    i/card_count * effective_width - card.width*0.1 + self.x + offset,
                    0.3
                )
                card.y = self.y
            i += 1
            card.process()

    def draw(self, screen: pygame.Surface):
        pygame.draw.rect(screen, (0,0,0,50), pygame.Rect(self.x, self.y, self.size[0], self.size[1]))
        if len(self.children) > 0:
            held_card = self.children[len(self.children)-1]
            for card in self.children:
                if card.held:
                    held_card = card
                    continue
                card.draw(screen)
            held_card.draw(screen)


    def add_card(self, card:Card) -> bool:
        if len(self.children) >= self.card_limit:
            return False
        card.card_list = self.children
        self.children.append(card)
        card.on_remove = [self._on_remove]
        return True


    def pop_card(self) -> Card:
        return self.children.pop()

    def process_event(self, event) -> bool | None:
        if not self.can_be_interacted_with:
            return
        value = False
        reversed_array = self.children.copy()
        reversed_array.reverse()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_h:
                print(self.check_combinations())
        for card in reversed_array:
            if event.type == pygame.MOUSEMOTION:
                card.hovered = False
                if not self.can_be_sorted:
                    break
            if not value:
                value = card.process_event(event)
        if event.type == pygame.MOUSEBUTTONUP:
            combos = self.check_combinations()
            for func in self.on_reordered:
                func(combos)
        return value

    def color_cards_based_on_group(self, combos):
        combonum = 0
        for card in self.children:
            card.background_color = Card.background_color
        for combo in combos:
            col = hsv_to_rgb(combonum/7.0, 1, 1)
            for card in combo:
                card.set_border(Color(
                    round(col[0]*255),
                    round(col[1]*255),
                    round(col[2]*255)
                ))
            combonum += 1

    def check_combinations(self) -> list[list[Card]]:
        output:list[list[Card]] = []

        current_combo:list[Card] = []

        # HACK: That's *still* a really ugly way to define a card that's not compatible with any other cards.
        prev_card:SoldierCard = SoldierCard(SoldierData(-1,-1))

        # check suits
        for card in self.children:
            if issubclass(card.__class__, SoldierCard):
                if card.soldier.suit == prev_card.soldier.suit:
                    if len(current_combo) == 0:
                        current_combo.append(prev_card)
                    current_combo.append(card)
                else:
                    if len(current_combo) > 0:
                        output.append(current_combo)
                    current_combo = []
                prev_card = card
        if len(current_combo) > 0:
            output.append(current_combo)


        return output

    def flip_area(self):
        for card in self.children:
            card.flipped = not card.flipped

    def _on_remove(self, card):
        if card in self.children:
            self.children.remove(card)
        del card
