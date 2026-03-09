
from src.card import Card
from src.drawable import Drawable, pygame


class CardArea(Drawable):
    card_limit:int = 10
    #
    size:tuple[float, float] = (0,0)
    # Number of cards to reach the whole width.
    def __init__(self, size:tuple[float, float]) -> None:
        super().__init__()
        self.size = size

    def process(self):
        i = 0
        card_count = len(self.children)
        effective_width = min(self.size[0], Card.width*0.8*card_count)
        offset = (self.size[0] - effective_width)/2.0
        for card in self.children: # Held detection
            if type(card) is Card and card.held:
                # we found the held card
                # get its position among the stack, and if different from i, just move it
                pos_in_hand = round(((card.x - self.x)/effective_width) * card_count)
                if pos_in_hand != i and pos_in_hand >= 0 and pos_in_hand < card_count:
                    self.children.remove(card)
                    self.children.insert(pos_in_hand, card)
                break # no need for the rest of the loop lmao
            i += 1

        i = 0 # reusing variables in the big 26 :skull:

        for card in self.children:
            if type(card) is Card and not card.held:
                card.x = i/card_count * effective_width - card.width*0.1 + self.x + offset
                card.y = self.y
            i += 1
            card.process()

    def draw(self, screen: pygame.Surface):
        pygame.draw.rect(screen, (0,0,0,50), pygame.Rect(self.x, self.y, self.size[0], self.size[1]))
        for card in self.children:
            card.draw(screen)


    def add_card(self, card:Card) -> bool:
        if len(self.children) >= self.card_limit:
            return False
        self.children.append(card)
        return True

    def pop_card(self) -> Card:
        return self.children.pop()

    def process_event(self, event) -> bool | None:
        value = False
        reversed_array = self.children.copy()
        reversed_array.reverse()
        for card in reversed_array:
            if event.type == pygame.MOUSEMOTION:
                card.hovered = False
            if not value:
                value = card.process_event(event)
        return value
