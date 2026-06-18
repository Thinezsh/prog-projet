from __future__ import annotations
import pygame as pg
import random

from game.nodes import button
from game.nodes.textbutton import TextButtonNode

from ..core import resources
from ..core.node import Node
from ..core.cards import Card, SoldierCard, ModifierCard
from ..core.user_events import UserEvents

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene

class CardNode(Node):
    '''template card of the hand'''

    carte_back:pg.Surface = None
    carte_base:pg.Surface = None
    carte_border:pg.Surface = None

    font:pg.freetype.Font = None

    suit_color = {
        SoldierCard.SUIT_SPADES:    "#5b66b2",
        SoldierCard.SUIT_HEARTS:    "#b2625b",
        SoldierCard.SUIT_CLUBS:     "#5bb265",
        SoldierCard.SUIT_DIAMONDS:  "#afb25b"
    }

    border_color:pg.Color = pg.Color(0,0,0,0)
    border_texture:pg.Surface

    STATE_NEUTRAL = 0
    STATE_HELD = 1
    STATE_HOVERED = 2
    STATE_SELECTED = 3

    def __init__(self, card:Card, parent:Scene|Node, context:dict):
        CardNode.load_faces()

        super().__init__(self.surface, (0, 0), 'ABSOLUTE_TOP_LEFT', parent, context)

        self.state = 0
        self.card = card
        #this is the card that cardNode references

        self.rect.topleft = context.get('deckPosition')
        #this makes it so that cards appear on the deck and gravitate towards their true position
        #cards have been modified so that the rect is their true position, but self.position is their target

        self.positionActive = (0, 0)
        self.moveActionOffset = 0
        #these two attributes are helpful whenever we drag cards
        #one tracks where the card first was to see if it moved past another
        #   leading to us moving cards around
        #the other will help us understand where the card was moved on your hand overall
        #   helpful for whenever we send an action online/to dealer.py

    def load_faces() -> None:
        '''loads the images used to display cards'''
        if CardNode.carte_back == None:
            CardNode.carte_back = pg.image.load(resources.image('carte_back.png'))
            CardNode.carte_base = pg.image.load(resources.image('carte_base.png'))
            CardNode.carte_border = pg.image.load(resources.image('carte_border.png'))
            CardNode.font = pg.freetype.Font(resources.font("main.ttf"))

        return None

    def set_border(self, color:pg.Color):
        '''Defines the border color, and creates a new border texture to go along with it.'''
        self.border_color = color
        self.border_texture = self.carte_border.copy()
        self.border_texture.fill(self.border_color, None, pg.BLEND_RGBA_MULT)

    def run(self, context:dict) -> list[Node]:
        '''card have to interpolate to their target position'''
        def interp(start:tuple, end:tuple) -> tuple:
            return ( (start[0] + end[0]) >> 1, (start[1] + end[1]) >> 1 )
        #homes in to next position

        end = (self.parent.rect.left + self.position[0], self.parent.rect.top + self.position[1])
        self.rect.topleft = interp(self.rect.topleft, end)

        return self.children

    def draw(self, display, context) -> list[Node]:
        '''draw the card alongside the shadow, offset and border highlight'''
        y_offset = 0
        match self.state:
            case CardNode.STATE_HOVERED:
                y_offset = 10
            case CardNode.STATE_SELECTED:
                y_offset = 20
            case _:
                y_offset = 0

        #small offset so that drawing an offset card doesn't affect 'hitbox'
        self.rect.top = self.rect.top - y_offset
        display.blit(self.surface, self.rect)
        if self.border_color.a != 0:
            display.blit(self.border_texture, self.rect)
        self.rect.top = self.rect.top + y_offset
        # pg.draw.rect(display, "#00FF88", self.rect, width=2)

        return self.children

    def on_mouse_enter(self, context:dict) -> pg.event.Event|None:
        '''the card is stanced up'''
        if self.state == CardNode.STATE_NEUTRAL:
            self.state = CardNode.STATE_HOVERED
        #This is because the selected state must not be overwritten
        return None

    def on_mouse_exit(self, context:dict) -> pg.event.Event|None:
        '''the card settles down'''
        if self.state == CardNode.STATE_HOVERED:
            self.state = CardNode.STATE_NEUTRAL
        #This is because the selected state must not be overwritten
        return None

    def on_mouse_up(self, action:pg.event.Event, context:dict) -> pg.event.Event|None:
        '''the card becomes selected for modifiers. toggle'''
        self.state = CardNode.STATE_SELECTED if self.state == CardNode.STATE_HOVERED else CardNode.STATE_HOVERED
        return None

    def on_drag_start(self, action:pg.event.Event, context:dict) -> pg.event.Event|None:
        '''the card starts tracking the mouse'''
        self.state = CardNode.STATE_HELD
        self.positionActive = self.rect.topleft
        self.moveActionOffset = 0
        return None

    def on_dragging(self, action:pg.event.Event, context:dict) -> pg.event.Event|None:
        '''the card tracks the mouse'''
        self.position = (self.position[0]+action.rel[0], self.position[1]+action.rel[1])

        nextXPos, nextYPos = self.position

        nextXPos = max(nextXPos, 9)
        nextXPos = min(nextXPos, self.parent.rect.width - self.rect.width)
        #clamp the map on the x axis so that half of the map is always visible

        self.position = (nextXPos, nextYPos)
        nextRectPos = (self.parent.rect.left + self.position[0], self.parent.rect.top + self.position[1])

        if abs(self.positionActive[0] - nextRectPos[0]) > context['cardSpacing']:

            info = {}
            info['card'] = self.card.id
            if self.positionActive[0] > nextRectPos[0]:
                self.positionActive = (self.positionActive[0] - context['cardSpacing'], self.positionActive[1])
                info['towards'] = 'left'
                self.moveActionOffset -= 1
            else:
                self.positionActive = (self.positionActive[0] + context['cardSpacing'], self.positionActive[1])
                info['towards'] = 'right'
                self.moveActionOffset += 1
            #switch will be needed for when we release the mouse
            #the total true movement is given to a CARD_MOVE_LOCAL event, which dealer will handle

            self.reset_layout(context)

            return pg.event.Event(UserEvents.SCENE_CARD_MOVE, info)

        return None

    def on_drag_end(self, action:pg.event.Event, context:dict) -> pg.event.Event|None:
        '''the card snaps to the closest slot'''
        self.state = CardNode.STATE_NEUTRAL
        info = {}
        info['card'] = self.card.id
        info['offset'] = self.moveActionOffset
        return pg.event.Event(UserEvents.CARD_MOVE_LOCAL, info)
        #if the card was moved and released, this action will be broadcast to dealer.py

class SoldierCardNode(CardNode):
    '''represents a soldier card'''

    def __init__(self, card:Card, parent:Scene|Node, context:dict):
        CardNode.load_faces()
        self.setup_surface(card)

        super().__init__(card, parent, context)

    def setup_surface(self, card:Card):
        surface = CardNode.carte_base.copy()
        surface.fill(CardNode.suit_color[card.suit], None, pg.BLEND_RGBA_MULT)
        face = ""
        icon = ""

        # infos
        rank_text = self.font.render(f"{card.data.weapon_type}", pg.Color("#000000bb"), None, size=32)[0]
        atktext = self.font.render(f"{card.data.attack}", pg.Color("#000000bb"), None, size=16)[0]
        deftext = self.font.render(f"{card.data.defense}", pg.Color("#000000bb"), None, size=16)[0]
        spdtext = self.font.render(f"{card.data.speed}", pg.Color("#000000bb"), None, size=16)[0]
        rantext = self.font.render(f"{card.data.range}", pg.Color("#000000bb"), None, size=16)[0]
        surface.blit(atktext, (96,8))
        surface.blit(deftext, (100,22))
        surface.blit(spdtext, (123,8))
        surface.blit(rantext, (127,22))
        surface.blit(rank_text, (16,16))

        if card.suit == SoldierCard.SUIT_HEARTS: #and card.id < 0:
            face = "kinghearts_face.png"
            icon = "symbol_hearts.png"
        if card.suit == SoldierCard.SUIT_SPADES:
            face = "kingspades_face.png"
            icon = "symbol_spades.png"
        if card.suit == SoldierCard.SUIT_DIAMONDS:
            face = "kingdiamonds_face.png"
            icon = "symbol_diamonds.png"
        if card.suit == SoldierCard.SUIT_CLUBS:
            face = "kingclubs_face.png"
            icon = "symbol_clubs.png"
        if icon != "":
            iconimage = pg.image.load(resources.image(icon)).convert_alpha()
            surface.blit(iconimage, (0,0))
        if face != "":
            kingface = pg.image.load(resources.image(face))
            kingface.blit(surface, (0, 0))
            surface = kingface

        self.surface = surface

class ModifierCardNode(CardNode):
    '''represents a modifier card'''

    def __init__(self, card:Card, parent:Scene|Node, context:dict):
        CardNode.load_faces()
        self.surface = CardNode.carte_back.copy()
        super().__init__(card, parent, context)
        self.button = TextButtonNode(
            "UPGRADE", "console", 16,
            pg.Color("red"), pg.Color("black"), (0,0),
            "RELATIVE_TOP_RIGHT", self, context
        )
        self.button.mouseUpFunc = self.use_card

    def draw(self, display, context) -> list[Node]:
        children = super().draw(display, context).copy()
        if self.state != CardNode.STATE_SELECTED:
            children.remove(self.button)
        return children

    def run(self, context: dict) -> list[Node]:
        return super().run(context)
        self.button.reset_layout()

    def use_card(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        selected = [cardNode for cardNode in self.parent.children if cardNode.state == CardNode.STATE_SELECTED]
        selected.remove(self)
        if len(selected) != 1 or not issubclass(selected[0].__class__, SoldierCardNode):
            return None

        card:SoldierCardNode = selected[0]
        print(f"Modify card: {card}")

        self.card.apply_modifier(card.card)
        card.setup_surface(card.card)
        return pg.event.Event(UserEvents.CARD_DESTROY_LOCAL, {
            "": card
        })
