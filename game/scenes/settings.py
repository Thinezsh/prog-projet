from __future__ import annotations
import pygame as pg
from ..core.scene import Scene
from ..nodes.text import TextNode
from ..nodes.group import GroupNode
from ..nodes.background import BackgroundBlurNode
from ..nodes.border import BorderNode
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.game import Game
    from ..core.screen import Screen

class SettingsScene(Scene):
    '''settings screen'''

    def __init__(self, game:Game, screen:Screen):
        super().__init__(game, screen)

        self.type = Scene.TYPES['GAMEPLAY']
        self.typeNext = Scene.TYPES['GAMEPLAY']

        titleContainer = GroupNode((50, 25), 'RELATIVE_CENTERED', (50, 50), 'ABSOLUTE', self, self.context)
        
        title = TextNode('PARAMETRES', 'title', 60, 'red', 'black', (0, 0), 'ABSOLUTE_TOP_LEFT', titleContainer, self.context)
        
        titleContainer.size = title.rect.size
        titleContainer.reset_layout(self.context)
        titleContainer.reset_layout_local(self.context)

        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        
        background = BackgroundBlurNode(self.display, self, self.context)
        backgroundLeftBorder = BorderNode(1, background, self.context)
        backgroundRightBorder = BorderNode(0, background, self.context)