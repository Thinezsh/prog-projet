
import pygame
from game.main import start


# from src import game
# from src.drawable import Drawable

if __name__ == "__main__":
    start()


# pygame setup
# pygame.init()
# screen = pygame.display.set_mode((1280, 720))
# clock = pygame.time.Clock()
# running = True

# font = pygame.font.Font(None, 64)
# scene:list[Drawable] = []

# scene = game.setup_game(scene, screen, font)
# print(scene)

# while running:
#     # poll for events
#     # pygame.QUIT event means the user clicked X to close your window
#     for event in pygame.event.get():
#         for item in scene:
#             if item.process_event(event):
#                 break
#         if event.type == pygame.QUIT:
#             running = False

#     for item in scene:
#         item.process()

#     # fill the screen with a color to wipe away anything from last frame
#     screen.fill("purple")

#     for item in scene:
#         item.draw(screen)

#     # RENDER YOUR GAME HERE

#     # flip() the display to put your work on screen
#     pygame.display.flip()

#     clock.tick(60)  # limits FPS to 60

# pygame.quit()
