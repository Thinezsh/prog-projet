
from pygame import Color
from src.drawable import Drawable, pygame


class Card(Drawable):
    weapon_type:int
    suit:int
    font:pygame.font.Font
    width:float = 64*2.5
    height:float = 64*3.5
    hovered:bool = False
    selected:bool = False
    held:bool = False
    background_color:Color = Color(255,255,255)
    orig_pos:tuple[float, float]

    def __init__(self, weapon_type, suit) -> None:
        super().__init__()
        self.weapon_type = weapon_type
        self.suit = suit

    def draw(self, screen:pygame.Surface):
        offset = -5
        if self.hovered:
            offset = -10
        if self.selected:
            offset = -20
        # this is very much a placeholder: we're just drawing rectangles with text on them
        pygame.draw.rect(screen, (0,0,0,100), pygame.Rect(self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, self.background_color, pygame.Rect(self.x, self.y + offset, self.width, self.height))
        text = self.font.render(str(self.weapon_type), True, (0,0,0))
        screen.blit(text, (self.x,self.y+offset))
        text = self.font.render(str(self.suit), True, (0,0,0))
        screen.blit(text, (self.x,self.y+48+offset))

    ## Returns whether or not the position is over the card
    def is_in_region(self, pos):
        return self.is_pos_in_rect(pos, pygame.Rect(
            self.x, self.y, self.width,self.height
        ))

    def process(self):
        if self.held:
            target = pygame.mouse.get_pos()
            self.x = pygame.math.lerp(self.x, target[0] - self.width / 2, 0.3)
            self.y = pygame.math.lerp(self.y, target[1] - self.height/ 2, 0.3)

    def process_event(self, event):
        if event.type == pygame.MOUSEMOTION and not self.held:
            # print(event.pos)
            if self.is_in_region(event.pos):
                self.hovered = True
                return True
            else:
                self.hovered = False
        if event.type == pygame.MOUSEBUTTONDOWN and self.hovered:
            self.held = self.is_in_region(event.pos)
            self.orig_pos = (self.x + self.width/2, self.y + self.height/2)
        if event.type == pygame.MOUSEBUTTONUP and self.held:
            self.held = False
            self.selected = abs(event.pos[0] - self.orig_pos[0]) < Card.width \
                and abs(event.pos[1] - self.orig_pos[1]) < Card.height and not self.selected
