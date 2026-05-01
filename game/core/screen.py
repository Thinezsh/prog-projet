from __future__ import annotations
import pygame as pg
from pygame._sdl2.video import Window
import os

from . import resources
from .user_events import UserEvents

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game

class Screen():
    '''Keeps track of the size of the screen, and it's state'''

    aspectRatioValues = {
        "16:9": 16/9,
        "4:3": 4/3,
    }
    
    #types of windows
    WINDOWED = 0
    FULLSCREEN = 1

    def __init__(self, game:Game):
        pg.display.set_caption("SLIDESWIPE")
        icon = pg.image.load(resources.image("icon.png"))
        pg.display.set_icon(icon)
        #Set icon and caption

        pg.mouse.set_visible(False)
        #Set mouse to invisible, we have our own cursor

        self.size = (640, 480)
        self.sizeWindowed = (640, 480)
        self.sizeFullscreen = (1200, 800)
        self.aspectRatio = "4:3"
        self.mode = Screen.WINDOWED
        self.flags = pg.RESIZABLE
        #Default values, that will soon change

        self.display:pg.Surface = None
        self.rect:pg.Rect = None
        #These values will change soon
        
        self.game = game

        self.display = pg.display.set_mode(self.size, self.flags)
        self.reset_display()    #Create a temporary window

        self.monitorSize = pg.display.get_desktop_sizes()
        self.sdlWindow = Window.from_display_module()
        self.sizeFullscreen = self.monitorSize[self.sdlWindow.display_index]
        #Find which monitor it was created on, and get its size

        self.rect.size = (int(self.sizeFullscreen[0] * 0.75), int(self.sizeFullscreen[1] * 0.75))
        self.fit_screen()
        #Our window is three quarters the size of the monitor, and respects the aspect ratio
        
        self.sizeWindowed = self.rect.size
        self.size = self.sizeWindowed
        os.environ["SDL_VIDEO_CENTERED"] = "1"
        #Screen will now always start off centered and windowed

        self.display = pg.display.set_mode(self.size, self.flags)
        self.reset_display()
        self.fit_screen()
        #Set the size, the position and open the window for real

    def reset_display(self) -> None:
        '''resets the display and rect for whenever we resize the screen'''
        #self.display = pg.display.set_mode(self.size, self.flags)
        self.rect = pg.Rect(0,0,self.size[0], self.size[1])

    def get_display(self) -> pg.Surface:
        '''get a reference to the display'''
        return self.display

    def get_rect(self) -> pg.Rect:
        '''get a copy of the screen's rect'''
        return pg.Rect.copy(self.rect)

    def get_aspect_ratio(self) -> float:
        '''get preferred aspect ratio'''
        return Screen.aspectRatioValues[self.aspectRatio]

    def handle(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handles screen actions and gives back an answer'''
        match action.type:
            case pg.WINDOWFOCUSGAINED | pg.WINDOWFOCUSLOST:
                pass
            case pg.WINDOWRESIZED | pg.VIDEORESIZE:
                return self.handle_resize(action)
            case pg.WINDOWMOVED:
                return self.handle_moved(action)
            case UserEvents.TOGGLE_FULLSCREEN:
                return self.handle_toggle_fullscreen(action)
            case UserEvents.TOGGLE_ASPECT_RATIO:
                return self.handle_toggle_aspect_ratio(action)
            case _:
                pass
        return None
    
    def handle_toggle_aspect_ratio(self, action:pg.event.Event) -> None|pg.event.Event:
        '''changes the aspect ratio and resizes the screen appropriately'''
        self.aspectRatio = "16:9" if self.aspectRatio == "4:3" else "4:3"
        
        self.reset_display()
        self.fit_screen()
        
        return None
    
    def handle_moved(self, action:pg.event.Event) -> None|pg.event.Event:
        '''change sizeFullscreen if switched to another monitor'''
        self.update_size_fullscreen()
        
        return None

    def handle_toggle_fullscreen(self, action:pg.event.Event) -> None|pg.event.Event:
        '''switch between windowed and fullscreen and update sizes, flags'''
        self.mode = not self.mode
        
        if(self.mode == Screen.FULLSCREEN):
            self.flags = pg.NOFRAME | pg.RESIZABLE# | pg.FULLSCREEN
            self.size = self.sizeFullscreen
        else:
            self.flags = pg.RESIZABLE
            self.size = self.sizeWindowed
        
        self.display = pg.display.set_mode(self.size, self.flags)
        self.reset_display()
        self.fit_screen()
        
        return None

    def update_size_fullscreen(self) -> None:
        '''Updates self.sizeFullscreen to the appropriate monitor's size. For multiple monitors'''
        #TODO : FIX THIS INCOMPATIBILITY ISSUE
        # screenIndex = self.sdlWindow.display_index
        # self.sizeFullscreen = self.monitorSize[screenIndex]
        pass

        return None

    def handle_resize(self, action:pg.event.Event) -> None|pg.event.Event:
        '''set size, refresh scene'''
        if action.type == pg.WINDOWRESIZED:
            self.size = action.x, action.y
        elif action.type == pg.VIDEORESIZE:
            self.size = action.size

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
            #shrunk width that conforms to aspect ratio

            borderSize = int((widthRaw - widthTarget)/2)
            #size of a border on one of the sides of the screen

            self.rect.left = borderSize
            self.rect.width = widthTarget
            #Center and resize the rect representing the surface
        else:
            # 4/3 > 16/9 more tall than wide
            self.isWiderThanTall = False
            
            heightRaw = self.rect.height
            heightTarget = int(self.rect.width/(self.get_aspect_ratio()))
            #shrunk height that conforms to aspect ratio

            borderSize = int((heightRaw - heightTarget)/2)
            #size of a border on the top or the bottom of the screen

            self.rect.top = borderSize
            self.rect.height = heightTarget
            #Center and resize the rect representing the surface*
        
        return None
