import os

BASE_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "assets")
#Find the path to the assets folder

def image(name:str) -> str:
    '''returns an absolute path to an image file'''
    return os.path.join(BASE_PATH, "images", name)

def sound(name:str) -> str:
    '''returns an absolute path to a sound file'''
    return os.path.join(BASE_PATH, "sounds", name)

def font(name:str) -> str:
    '''returns an absolute path to a font file'''
    return os.path.join(BASE_PATH, "fonts", name)