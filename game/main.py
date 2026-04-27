from .core.game import Game

def start() -> None:
    '''Everything starts here'''
    game = Game()
    game.run()

if __name__ == "__main__":
    start()
