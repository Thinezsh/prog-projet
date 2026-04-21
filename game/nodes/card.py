

from typing import Callable
from pygame import font, Color, Surface, image
import pygame as pg
from game.core.node import Node



class CardNode(Node):
    font:font.Font
    width:float = 64*2.5
    height:float = 64*3.5
    hovered:bool = False
    selected:bool = False
    held:bool = False
    background_color:Color = Color(255,255,255)
    orig_pos:tuple[float, float]
    border_texture:Surface
    back_texture:Surface
    border:Surface|None = None
    card_list:list
    on_remove:list[Callable[ ["CardNode"], None ]] = []
    flipped:bool = False


    def __init__(self, position:tuple, parent:Node, context:dict) -> None:
        self.shadow = Surface((self.width, self.height))
        self.shadow.set_alpha(100)
        self.border_texture = image.load('assets/carte_border.png').convert_alpha()
        self.back_texture = image.load('assets/carte_back.png').convert_alpha()
        self.rect = self.back_texture.get_rect()
        super().__init__(self.back_texture, position, parent, context)

    def draw(self, display:Surface, context:dict):
        offset = -5
        if self.hovered:
            offset = -10
        if self.selected:
            offset = -20
        display.blit(self.shadow, (self.rect.x, self.rect.y))
        if self.flipped:
            display.blit(self.back_texture, (self.rect.x, self.rect.y+offset))
        else:
            pg.draw.rect(display, self.background_color, pg.Rect(self.rect.x, self.rect.y + offset, self.width, self.height))
            if self.border_texture:
                display.blit(self.border_texture, (self.rect.x, self.rect.y+offset))
        return self.children

    def is_pos_in_rect(self, pos:tuple[float,float], rect:pg.Rect) -> bool:
        return pos[0] > rect.x and pos[0] < rect.x + rect.width \
           and pos[1] > rect.y and pos[1] < rect.y + rect.height
    ## Returns whether or not the position is over the card
    def is_in_region(self, pos):
        return self.is_pos_in_rect(pos, self.rect)

    def run(self, context:dict):
        if self.held:
            target = pg.mouse.get_pos()
            self.rect.x = int(pg.math.lerp(self.rect.x, target[0] - self.width / 2, 0.3))
            self.rect.y = int(pg.math.lerp(self.rect.y, target[1] - self.height/ 2, 0.3))
        return []

    def set_border(self, color:Color|None):
        if color is None:
            self.border = None
            return
        self.border = self.border_texture.copy()
        self.border.fill(color, None, pg.BLEND_RGBA_MULT)


    def process_event(self, event):
        if event.type == pg.MOUSEMOTION and not self.held:
            # print(event.pos)
            if self.is_in_region(event.pos):
                self.hovered = True
                return True
            else:
                self.hovered = False
        if event.type == pg.MOUSEBUTTONUP and self.held:
            self.held = False
            self.selected = abs(event.pos[0] - self.orig_pos[0]) < self.width \
                and abs(event.pos[1] - self.orig_pos[1]) < self.height and not self.selected

    def on_mouse_down(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_mouse_down". returns None'''
        return None
    def on_mouse_up(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_mouse_up". returns None'''
        self.selected = not self.selected
        return None
    def on_drag_start(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_drag_start". returns None'''
        self.held = context.get('activeElement') == self
        self.orig_pos = (self.rect.x + self.width/2, self.rect.y + self.height/2)
        return None
    def on_dragging(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_dragging". returns None'''
        return None
    def on_drag_end(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''template method for a node to handle "on_drag_end". returns None'''
        self.held = False
        # self.selected = abs(context.get("mousePos")[0] - self.orig_pos[0]) < self.width \
        #     and abs(context.get("mousePos")[1] - self.orig_pos[1]) < self.height and not self.selected
        return None

    def remove(self):
        for event in self.on_remove:
            event(self)
