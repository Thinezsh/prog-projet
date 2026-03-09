
from src.card import Card
from src.drawable import Drawable, pygame


class CardArea(Drawable):
    #
    size:tuple[float, float] = (0,0)
    # Number of cards to reach the whole width.
    def __init__(self, size:tuple[float, float]) -> None:
        self.size = size

    def process(self):
        i = 0
        card_count = len(self.children)
        effective_width = min(self.size[0], self.children[0].width*0.8*card_count)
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
                card.x = i/card_count * effective_width - card.width*0.1 + self.x
                card.y = self.y
            i += 1
            card.process()

    def draw(self, screen: pygame.Surface):
        pygame.draw.rect(screen, (0,0,0,50), pygame.Rect(self.x, self.y, self.size[0], self.size[1]))
        for card in self.children:
            card.draw(screen)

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
