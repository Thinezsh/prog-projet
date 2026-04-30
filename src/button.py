
from typing import Callable
from pygame import Color, Rect, Surface
import pygame
from pygame.draw import rect
from src.drawable import Drawable


class Button(Drawable):
    width:float
    height:float
    color:Color
    text:str
    hovered:bool = False
    on_press:Callable

    def __init__(self, size:tuple[float,float], position:tuple[float,float], color:Color, text:str, on_press:Callable) -> None:
        self.x = position[0]
        self.y = position[1]
        self.width = size[0]
        self.height = size[1]
        self.color = color
        self.text = text
        self.on_press = on_press

        super().__init__()

    def draw(self, screen: Surface):
        rect(screen, self.color, Rect(self.x,self.y,self.width,self.height))
        return super().draw(screen)

    def process_event(self, event) -> bool | None:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.is_pos_in_rect(event.pos, Rect(self.x,self.y,self.width,self.height))
        if self.hovered and event.type == pygame.MOUSEBUTTONDOWN:
            self.on_press()
        return super().process_event(event)
