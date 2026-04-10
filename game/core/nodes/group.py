# game/core/nodes/group.py
from ..node import Node
import pygame as pg

class GroupNode(Node):
    NULL_SURFACE = None
    def __init__(self, alignment, position, size, parent):
        if GroupNode.NULL_SURFACE == None:
            GroupNode.NULL_SURFACE = pg.Surface((10,10))
        self.alignment = alignment
        super().__init__(GroupNode.NULL_SURFACE, position, parent)
        self.rect.size = size

    def reset_layout(self) -> list[Node]:
        if self.alignment == 1:
            self.rect.topleft = (self.parent.rect.right - self.position[0], self.parent.rect.top + self.position[1])   
        return self.children

    def draw(self, cxt:pg.Surface) -> list[Node]:
        return self.children
