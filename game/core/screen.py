from __future__ import annotations
import pygame as pg
from ..assets.loader import image
from .user_events import UserEvents
from pygame._sdl2.video import Window
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .game import Game

class Screen():
    """
    Keeps track of the size of the screen, and it's state
    """
    aspectRatioValues = {
        "16:9":16/9,
        "4:3":4/3,
    }
    WINDOWED = 0
    FULLSCREEN = 1

    def __init__(self, game:Game):
        pg.display.set_caption("SLIDESWIPE")
        icon = pg.image.load(image("icon.png"))
        pg.display.set_icon(icon)

        pg.mouse.set_visible(False)

        self.size = (640, 480)
        self.sizeWindowed = (640, 480)
        self.sizeFullscreen = (1200, 800)
        self.aspectRatio = "4:3"
        self.mode = Screen.WINDOWED
        self.flags = pg.RESIZABLE

        self.display:pg.Surface = None
        self.rect:pg.Rect = None
        self.isWiderThanTall:bool = False
        
        self.game = game

        self.reset_display()    #Create a window to find the monitor it starts on
        
        self.sdlWindow = Window.from_display_module()
        self.monitorSize = pg.display.get_desktop_sizes()
        self.sizeFullscreen = self.monitorSize[self.sdlWindow.display_index]

        sizeWindW = (self.sizeFullscreen[0] >> 1) + (self.sizeFullscreen[0] >> 2)
        sizeWindH = (self.sizeFullscreen[1] >> 1) + (self.sizeFullscreen[1] >> 2)
        #The window size is halved from the monitor's size when beginning the game

        aspectRatioRaw = sizeWindW/sizeWindH
        if self.get_aspect_ratio() < aspectRatioRaw: # 16/9 < 17/9 more wide than tall
            sizeWindW = int(sizeWindH*(self.get_aspect_ratio()))
        else: # 4/3 > 16/9 more tall than wide
            sizeWindH = int(sizeWindW/(self.get_aspect_ratio()))
        #Make the dimensiosn representing the screen fit the aspect ratio.
        
        self.sizeWindowed = (sizeWindW, sizeWindH)
        self.size = self.sizeWindowed

        os.environ["SDL_VIDEO_CENTERED"] = "1"
        self.reset_display()
        self.fit_screen()    
        #Set the size, the position and open the window for real
    
    def reset_display(self) -> None:
        '''resets the display and rect for whenever we resize the screen'''
        self.display = pg.display.set_mode(self.size, self.flags)
        self.rect = self.display.get_rect()

    def get_display(self) -> pg.Surface:
        return self.display
    
    def get_rect(self) -> pg.Rect:
        return pg.Rect.copy(self.rect)
    
    def get_aspect_ratio(self) -> float:
        return Screen.aspectRatioValues[self.aspectRatio]
    
    def handle(self, instruction:pg.event.Event) -> None|pg.event.Event:
        '''handles instructions and gives back an answer'''
        match instruction.type:
            case pg.WINDOWFOCUSGAINED | pg.WINDOWFOCUSLOST:
                pass
            case pg.WINDOWRESIZED:
                return self.handle_resize(instruction)
            case pg.WINDOWMOVED:
                return self.handle_moved(instruction)
            case UserEvents.TOGGLE_FULLSCREEN:
                return self.handle_toggle_fullscreen(instruction)
            case _:
                pass
        return None
    
    def handle_moved(self, instruction:pg.event.Event) -> None:
        self.update_size_fullscreen()
        return None
    
    def handle_toggle_fullscreen(self, instruction:pg.event.Event) -> None:
        self.toggle_fullscreen()
        return None
    
    def update_size_fullscreen(self) -> None:
        '''Updates self.sizeFullscreen to the appropriate monitor's size. For multiple monitors'''
        screenIndex = self.sdlWindow.display_index
        self.sizeFullscreen = self.monitorSize[screenIndex]

    def handle_resize(self, event:pg.event) -> None:
        '''set size, refresh scene'''
        self.size = event.x, event.y
        if self.mode == Screen.WINDOWED:
            self.sizeWindowed = self.size
            #Remember it for whenever we go back from fullscreen for comfort
        self.reset_display()
        self.fit_screen()
        self.update_size_fullscreen()
        return None
    
    def fit_screen(self) -> None:
        '''Positions and resizes rect to fit a target aspect resolution'''
        aspectRatioRaw = self.rect.width/self.rect.height
        if self.get_aspect_ratio() < aspectRatioRaw:
            # 16/9 < 17/9 more wide than tall
            self.isWiderThanTall = True
            widthRaw = self.rect.width
            widthTarget = int(self.rect.height*(self.get_aspect_ratio()))
            #This is what our scene's width should be to conform to the aspect ratio
            
            borderSize = int((widthRaw - widthTarget)/2)
            #Borders on the sides of the screen
            
            self.rect.left = borderSize
            self.rect.width = widthTarget
            #Center and resize the rect representing the surface
        else:
            # 4/3 > 16/9 more tall than wide
            self.isWiderThanTall = False
            heightRaw = self.rect.height
            heightTarget = int(self.rect.width/(self.get_aspect_ratio()))
            #This is what our scene's height should be to conform to the aspect ratio
            
            borderSize = int((heightRaw - heightTarget)/2)
            #Borders on the top and bottom of the screen
            
            self.rect.top = borderSize
            self.rect.height = heightTarget
            #Center and resize the rect representing the surface
    
    def toggle_fullscreen(self) -> None:
        '''change size and flags, refresh scene'''
        self.mode = not self.mode
        if(self.mode == Screen.FULLSCREEN):
            self.flags = pg.NOFRAME | pg.RESIZABLE# | pg.FULLSCREEN
            self.size = self.sizeFullscreen
        else:
            self.flags = pg.RESIZABLE
            self.size = self.sizeWindowed
        self.reset_display()
        self.fit_screen()
