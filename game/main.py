from .core.game import Game

def start() -> None:
    '''Everything starts here'''
    game = Game()
    game.run()
