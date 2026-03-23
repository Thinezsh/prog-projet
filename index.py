from random import Random
from time import time
import pygame

from src.card import Card
from src.card_area import CardArea
from src.card_group_manager import CardGroupManager
from src.deck import Deck
from src.drawable import Drawable
from src.soldier_data import StatBuff

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True

font = pygame.font.Font(None, 64)
scene:list[Drawable] = []

card_area:CardArea = CardArea((1000, 64*3.5))
card_area.x = 50
card_area.y = (720-64*3.5)
scene.append(card_area)

rand = Random()
rand.seed(time())

deck:Deck = Deck(font)
deck.player_hand = card_area
deck.x = screen.get_width()*0.95 - Card.width
deck.y = screen.get_height()*0.95 - Card.height
scene.append(deck)
deck.shuffle(rand)

cardgroup = CardGroupManager(rand)
scene.append(cardgroup)
card_area.on_reordered.append(cardgroup.check_bonus_from_area)

while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        for item in scene:
            if item.process_event(event):
                break
        if event.type == pygame.QUIT:
            running = False

    for item in scene:
        item.process()

    # fill the screen with a color to wipe away anything from last frame
    screen.fill("purple")

    for item in scene:
        item.draw(screen)

    # RENDER YOUR GAME HERE

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(60)  # limits FPS to 60

pygame.quit()
