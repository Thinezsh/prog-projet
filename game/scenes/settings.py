from __future__ import annotations
import pygame as pg

from ..core.user_events import UserEvents
from ..core.scene import Scene

from ..nodes.pointer import PointerNode
from ..nodes.text import TextNode
from ..nodes.textbutton import TextButtonNode
from ..nodes.box import BoxNode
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

        self.type = Scene.SETTINGS
        self.typeNext = Scene.SETTINGS

        self.callbackScene = 0
        #every time the settings are open, this attribute will let us remember where to go back once closed

        settingsContainer = BoxNode('black', 'grey', (50, 50), 'RELATIVE_CENTERED', (330, 400), 'ABSOLUTE', self, self.context)
        #basic box containing the parameters
        
        title = TextNode('PARAMETRES', 'title', 60, 'red', None, (50, 10), 'RELATIVE_CENTERED', settingsContainer, self.context)

        resumeButton = TextButtonNode('REPRENDRE LA PARTIE', 'title', 40, 'red', 'black', (50, 30), 'RELATIVE_CENTERED', settingsContainer, self.context)
        resumeButton.mouseUpFunc = self.close_settings

        aspectRatioButton = TextButtonNode("FORMAT D'IMAGE", 'title', 40, 'red', 'black', (50, 50), 'RELATIVE_CENTERED', settingsContainer, self.context)
        aspectRatioButton.mouseUpFunc = self.toggle_aspect_ratio
        
        fullscreenButton = TextButtonNode('PLEIN ECRAN', 'title', 40, 'red', 'black', (50, 70), 'RELATIVE_CENTERED', settingsContainer, self.context)
        fullscreenButton.mouseUpFunc = self.toggle_fullscreen

        quitButton = TextButtonNode('QUITTER', 'title', 40, 'red', 'black', (50, 90), 'RELATIVE_CENTERED', settingsContainer, self.context)
        quitButton.mouseUpFunc = self.quit_game
        #parameters of the settings screen

        leftBorder = BorderNode(1, self, self.context)
        rightBorder = BorderNode(0, self, self.context)
        #borders of the screen
        
        self.background = BackgroundBlurNode(self.display, self, self.context)
        #blurry background
    
    def refresh(self, screen:Screen) -> None:
        '''update mouse position and blurry background'''
        self.rect = screen.get_rect()
        self.background.set_background(self.rect, self.display)
        #we need a screenshot of the older scene first. 
        #restarting the scene also updates rect but does too many other things
        #resizing the scene then switching to another one makes the rects mismatch

        super().refresh(screen)
        return None

    def quit_game(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function used whenever we click quit on the settings screen'''
        if self.callbackScene == self.TITLE:
            self.typeNext = self.QUIT
        else:
            self.typeNext = self.TITLE
        return None
    
    def toggle_aspect_ratio(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function used whenever the user switches aspect ratios'''
        return pg.event.Event(UserEvents.TOGGLE_ASPECT_RATIO)

    def toggle_fullscreen(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function used whenever the user changes from/to windowed from/to fullscreen'''
        return pg.event.Event(UserEvents.TOGGLE_FULLSCREEN)
    
    def close_settings(self, action:pg.event.Event, context:dict) -> None|pg.event.Event:
        '''button function used for whenever the user clicked the resume button, or the escape key was pressed'''
        self.typeNext = self.callbackScene
        return None
