from __future__ import annotations
import pygame as pg

from ..nodes.box import BoxNode
from ..core.dealer import Hand

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene
    from ..core.node import Node

class HandNode(BoxNode):
    '''represents the hand of a player'''

    def __init__(self, position:tuple, positionMode:int, size:tuple, sizeMode:int, parent:Scene|Node, context:dict):
        super().__init__('grey', 'black', position, positionMode, size, sizeMode, parent, context)
        self.hand:Hand = None
    
    def set_hand(self, hand:Hand) -> None:
        '''sets the hand that the node represents'''

        self.hand = hand

        return None