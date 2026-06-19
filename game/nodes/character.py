from __future__ import annotations
import pygame as pg

from ..core.character import Character, PlayerCharacter, SoldierCharacter

from ..core.node import Node
from ..core import resources
from ..core.cards import SoldierCard

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Scene

class CharacterNode(Node):
    '''represents a character on the board'''
    atlas = None
    initialised = False
    atlasIndex = {
        SoldierCard.WEAPON_KNUCKLE: 0,
        SoldierCard.WEAPON_CLUB: 1,
        SoldierCard.WEAPON_DAGGER: 2,
        SoldierCard.WEAPON_AXE: 3,
        SoldierCard.WEAPON_LANCE: 4,
        SoldierCard.WEAPON_CHAINS: 5,
        SoldierCard.WEAPON_SLINGSHOT: 6,
        SoldierCard.WEAPON_BOW: 7,
        SoldierCard.WEAPON_FIRE: 8,
        SoldierCard.WEAPON_MEDIC: 9,
        SoldierCard.WEAPON_MAIN: 10
    }

    healthRect = pg.rect.Rect(0, 28, 32, 4)

    def __init__(self, character:Character, parent:dict, context:dict):
        if not CharacterNode.initialised:
            CharacterNode.atlas = pg.image.load(resources.image('atlasCHR.png')).convert()
            CharacterNode.initialised = True
        self.character = character
        self.card = character.card

        self.surface = pg.Surface((32, 32))
        self.index = CharacterNode.atlasIndex[character.card.data.weapon_type]
        self.set_atlas_img(self.index)

        super().__init__(self.surface, (0, 0), 'ABSOLUTE_TOP_LEFT', parent, context)
    
    def set_atlas_img(self, index:int) -> None:
        '''the index will set a corresponding surface out of the atlas'''
        x, y = (index%8)*32, (index//8)*32
        pg.Surface.blit(self.surface, CharacterNode.atlas, (-x, -y, 32, 32), None)
        self.surface.set_colorkey("#FF00FF")
    
    def reset_layout(self, context):
        '''the node need to update position based on character.position'''
        self.position = (self.character.position[0]*context['tileWidthBase'][0], self.character.position[1]*context['tileWidthBase'][1])
        self.rect.size = context['tileWidthBase']
        return super().reset_layout(context)

    def draw(self, display:pg.Surface, context:dict) -> list[Node]:
        '''draws character on board directly instead of display'''
        context['boardRenderSurface'].blit(self.surface, self.position)
        remainingHealth = self.card.data.health / 20

        healthBar = CharacterNode.healthRect.copy()
        healthBar.topleft = self.position
        healthBar.width = int(remainingHealth * 32)

        pg.draw.rect(context['boardRenderSurface'], 'red', healthBar)

        return self.children

    def contains(self, point:tuple):
        '''the board will manage tiles and characters'''
        return False
