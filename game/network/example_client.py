
import socket
import pickle
import pygame
from client_connection import *
import random

# board move example
example_packet = (pygame.USEREVENT + 10, {"targetId": 1, "status": "move"})

class clientGame:
    def __init__(self):
        # Pygame setup
        # Test commit
        pygame.init()
        self.SCREEN_WIDTH = 200
        self.SCREEN_HEIGHT = 200
        self.screen = pygame.display.set_mode(
            (self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        self.gameState = "running"
        self.playerColor = (random.randint(0, 255), random.randint(
            0, 255), random.randint(0, 255))
        self.clock = pygame.time.Clock()
        pygame.display.set_caption("Test Game")
        # Client network setup
        self._client = clientConnection()
        self.id = -1

        # Call main game loop
        self.mainGameLoop()

    def drawGame(self, gameData):
        pygame.draw.rect(self.screen, (255, 255, 255),
                         (0, 0, self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        for playerID, playerData in gameData["players"].items():
            xPos = gameData['players'][playerID]["position"][0]
            yPos = gameData['players'][playerID]['position'][1]

            pygame.draw.rect(self.screen, self.playerColor,
                             (xPos, yPos, 10, 10))
        pygame.display.update()

    def get_pos_from_server(self):
        self._client.sendMsg({"command":"get_position"})
        data = None
        attempts = 0
        while data == None and attempts < 10:
            package = self._client.recieveHeader()
            print(package)
            if package != None:
                if package["command"] == "your_position":
                    data = package["data"]
                else:
                    self.handle_message(package)
            attempts += 1
        return data


    def getGameData(self):
        self._client.sendMsg({"command":"get_game_data"})
        data = None
        attempts = 0
        while data == None and attempts < 10:
            package = self._client.recieveHeader()
            print(package)
            if package != None:
                if package["command"] == "game_data":
                    data = package["data"]
                else:
                    self.handle_message(package)
            attempts += 1
        return data

    def handle_message(self, message):
        match message["command"]:
            case "test_broadcast":
                print(f"TEST from {message['player']}: {message['data']}")
            case "set_id":
                self.id = message["data"]

    # After connection we will then run our main game loop forever
    # Here we will continually ask the server for the newest game data, perform our own actions, send the actions back to the server so it can update the global game state
    # and then lastly draw all the changes
    def mainGameLoop(self):
        # Run forever!
        while self.gameState == "running":

            # Handle the user quiting the game via the X button
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.gameState == "quit"
                    quit()

            # Get the full game data from the server, this calls the helper function in our clientNetwork file
            # gameData = self.getGameData()

            # Set a local instance of the specific player from the global game data
            # localPlayer = gameData["players"][self.id]

            # GAME LOGIC AREA -> First check if the game data exists though for safety
            # Perform player actions here
            # if gameData != None:
            should_update = False
            keys = pygame.key.get_pressed()
            if keys[pygame.K_w]:
                localPlayer['position'][1] -= 1
                should_update = True
            if keys[pygame.K_a]:
                localPlayer['position'][0] -= 1
                should_update = True
            if keys[pygame.K_d]:
                localPlayer['position'][0] += 1
                should_update = True
            if keys[pygame.K_s]:
                localPlayer['position'][1] += 1
                should_update = True
            if keys[pygame.K_e]:
                self._client.sendMsg({"command": "TEST", "data":"bangbang"})
            if should_update:
                self._client.sendMsg({"command": "MOVE", "data":localPlayer["position"]})

            # else:
            #     print("ERROR in gamedata")
            #     print(gameData)
            #     continue

            # Now update the instance of the global game data you recieved from the server with your new player
            # Draw the updates on your screen for your local player and all other players
            # gameData["players"][self.id] = localPlayer
            self.drawGame(gameData)

            self._client.recieveHeader()
            self.clock.tick(60)


game = clientGame()
