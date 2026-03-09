import pygame


## Drawable: a thing that can be drawn and processed. That's about it.
## It does nothing on its own. Please extend it.
class Drawable:
    x:float = 0.0
    y:float = 0.0
    children:list = []
    def __init__(self) -> None:
        pass

    ## The drawing part. This is the thing where you draw. Draw!
    def draw(self, screen:pygame.Surface):
        pass

    ## Called every frame for processing and updating things.
    def process(self):
        pass

    ## Called for every event that fires. See pygame's events for what you can do with that
    def process_event(self, event) -> bool|None:
        pass
