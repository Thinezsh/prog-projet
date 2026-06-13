# events are an ID and a dict of things

# okay so we need to send events from a player to all the others if possible
import socket
import threading
from server_thread import clientThread, encode_data

gameServerSemaphore = threading.Semaphore()


class server:
    def __init__(self, host, port):
        # Game server variables
         # GAME LOGIC AREA
        self.gameServerData = {"players": {}, "ready":[]}
        self.sockets = {}
        self.playerCount = 0

        # Connection variables
        self.host = host
        self.port = port

        # Init the socket
        self.serversocket = socket.socket(
            socket.AF_INET, socket.SOCK_STREAM)
        self.serversocket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.serversocket.bind((self.host, self.port))

        # Listen for connections, with a Queue of 5
        # Then call the main listen loop
        self.serversocket.listen(5)
        self.listenForClints()

    # Set the game data
    def setGameServerData(self, data, player_id):
        print(data)
        gameServerSemaphore.acquire()
        self.gameServerData['players'][player_id] = data
        gameServerSemaphore.release()
        return True

    # Get the game data
    def getGameServerData(self):
        gameServerSemaphore.acquire()
        localCopy = self.gameServerData
        gameServerSemaphore.release()
        return localCopy

    def getPlayerData(self, player_id):
        gameServerSemaphore.acquire()
        local_player_data = self.gameServerData['players'][player_id]
        gameServerSemaphore.release()
        return local_player_data

    def set_ready(self, player_id):
        gameServerSemaphore.acquire()
        if player_id not in self.gameServerData["ready"]:
            self.gameServerData['ready'].append(player_id)
        gameServerSemaphore.release()

    def setPlayerData(self, data, player_id):
        gameServerSemaphore.acquire()
        self.gameServerData['players'][player_id] = data
        gameServerSemaphore.release()

    def broadcastData(self, data):
        for socket_id in self.sockets:
            self.sockets[socket_id].send(encode_data(data))

    # Function to log a player disconnecting
    # This will remove them from the game data as well
    def sayGoodbye(self, player_id, game_id):
        print(f"goodbye from player {player_id}")

        gameServerSemaphore.acquire()

        self.gameServerData["players"].pop(str((player_id)))
        self.sockets.pop(str(player_id))
        if player_id in self.gameServerData["ready"]:
            self.gameServerData["ready"].remove(player_id)
        print(self.gameServerData)
        self.broadcastData({"command":"player_left", "data":player_id})

        gameServerSemaphore.release()

    # This is where we will run forever listening for clients to connect
    # Once they connect we update our game variables, send them their ID, and then spawn a new thread for them
    def listenForClints(self):
        while True:
            try:
                # establish a connection
                clientsocket, addr = self.serversocket.accept()
                print("Got a connection from %s" % str(addr))

                # Add the player to the game data
                gameServerSemaphore.acquire()
                self.gameServerData["players"][str(self.playerCount)] = {
                    'id': str(self.playerCount), "position": [100, 100]}
                gameServerSemaphore.release()
                print(self.gameServerData["players"][str(self.playerCount)])

                # Send the players ID back to the client
                data = {
                    "command":"set_id",
                    "data":self.gameServerData["players"][str(self.playerCount)]['id']
                }
                clientsocket.send(encode_data(data))

                # Start a new thread for this specific client
                threading.Thread(target=clientThread,
                                 args=(clientsocket,
                    {
                        "player_count": self.playerCount,
                        "get_game_server_data": self.getGameServerData,
                        "set_game_server_data": self.setGameServerData,
                        "broadcast_data": self.broadcastData,
                        "bye": self.sayGoodbye,
                        "set_ready": self.set_ready
                    }
                                )).start()

                self.sockets[str(self.playerCount)] = clientsocket
                # Increase the player count
                self.broadcastData({"command":"player_joined", "data":self.playerCount})
                self.playerCount += 1

            # Handle any errors that came in during the connection
            except socket.error as e:
                print("error making client thread")
                print(e)


# Setting our IP and Port to listen on
host = '127.0.0.1'
port = 9999

# Starting the server!
server1 = server(host, port)
