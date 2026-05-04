from __future__ import annotations
import pygame as pg

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.scene import Scene
    from ..core.node import Node

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..core.game import Game

class CardNode(Node):
    '''represents a card of the hand'''

    def __init__(self, parent:Scene|Node, context:dict):
        pass