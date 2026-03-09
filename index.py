import pygame

from src.card import Card
from src.card_area import CardArea
from src.drawable import Drawable

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True

font = pygame.font.Font(None, 64)
scene:list[Drawable] = []

card_area:CardArea = CardArea((1000, 64*3))
card_area.x = (1280-1000)/2
card_area.y = (720-64*3)
for i in range(10):
    test_card:Card = Card(i+1,0)
    test_card.font = font
    card_area.children.append(test_card)
scene.append(card_area)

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
