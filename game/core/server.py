import socket
import selectors
import time
import json
import pygame as pg
import struct
from .user_events import UserEvents

class BroadcastSocketManager():
    '''broadcast socket manager class'''

    def __init__(self):
        self.socketType = Server.SOCKET_SEARCHING

class PlayerSocketManager():
    '''manager used for the TCP player sockets'''

    def __init__(self, player:int, sock:socket.socket, addr:str):
        self.socketType = Server.SOCKET_PLAYING

        self.inboxStr = b""
        self.outboxStr = b""

        self.player = player
        self.socket = sock
        self.addr = addr

class Server():
    '''basic server management class'''
    SOCKET_SEARCHING = 0    #socket is of type UDP discovery packet reciever
    SOCKET_PLAYING = 1      #socket is of type TCP player interaction socket

    STATE_LOBBY = 1
    STATE_GAME = 2
    STATE_ENDING = 3

    MAX_PLAYERS = 4
    MAX_MSG_LEN = 4096
    DISCOVERY_STRING = b"SLIDESWIPE_DISCOVERY"

    def __init__(self):
        self.selec = selectors.DefaultSelector()

        self.host = ''
        self.portPlaying = 5000
        self.portSearching = 5001

        self.seed = 123456789
        self.sizeGrid = (16, 16)

        self.players:list[PlayerSocketManager] = []
        self.playersReady:int = 0

        self.inbox:list[pg.event.Event] = []
        self.outbox:list[pg.event.Event] = []

        self.state = Server.STATE_LOBBY

        self.set_lan_ip()
        self.setup_searching_socket()
        self.setup_playing_socket()

    def set_selector_events(self, sock:socket.socket, events:int, data:PlayerSocketManager):
        '''modify what the selector listens for in a socket'''
        self.selec.modify(sock, events, data=data)

    def queue_message(self, sock:socket.socket, message:bytes, data:PlayerSocketManager):
        '''ready the socket to send data'''
        data.outboxStr += message
        self.set_selector_events(sock, selectors.EVENT_READ | selectors.EVENT_WRITE, data)
        #Make the selector start firing write events

    def pack_message(self, event: pg.event.Event) -> bytes:
        '''gets a message ready for expediture'''

        msg = event.dict

        raw = json.dumps(msg).encode("utf-8")
        return struct.pack("!H", len(raw)) + raw

    def unpack_message(self, msg:bytes) -> pg.event.Event | None:
        '''turns a byte stream into an event'''
        try:
            eventMessage:dict = json.loads(msg.decode("utf-8"))
        except Exception as e:
            print("ERROR : Bad message ({})\n>>".format(msg, e))
            return

        eventType = eventMessage.get('eventType', None)
        #proper messages will have this attribute

        match eventType:
            case UserEvents.BOARD_PHASE_END | UserEvents.BOARD_MOVE | UserEvents.BOARD_SUMMON:
                return pg.event.Event(eventType, eventMessage)
            case UserEvents.CARD_PHASE_END | UserEvents.CARD_DRAW | UserEvents.CARD_DISCARD:
                return pg.event.Event(eventType, eventMessage)
            case UserEvents.CARD_MOVE | UserEvents.CARD_CONSUME:
                return pg.event.Event(eventType, eventMessage)
            case UserEvents.PING:
                return pg.event.Event(eventType, eventMessage)
            case UserEvents.PLAYER_READY:
                return pg.event.Event(eventType, eventMessage)
            case _:
                print('ERROR : Bad message contents, no type ({})'.format(msg))
                return

        return

    def set_lan_ip(self) -> None:
        '''puts the machine's address for internet connections in self.host . localhost if error'''
        ip:str = '127.0.0.1'

        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        #create an IPv4 UDP socket
        try:
            s.connect(("8.8.8.8", 80))
            #find route to google.com. UDP only does routing on connect, contrary to TCP
            ip = s.getsockname()[0]
            #use the socket address used to get there, it will be the interface for internet
        except OSError:
            ip = '127.0.0.1'
        finally:
            s.close()
            #closing sockets is essential

        self.host = ip
        return None

    def setup_searching_socket(self) -> bool:
        '''creates the socket used for responding to server search broadcast signals'''
        host = ''   #the host needs to be null, because the server needs to look everywhere
        try:
            lsock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            #create an IPv4 UDP socket, that looks for broadcast connections
            lsock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            #let recently closed sockets be used anyways
            lsock.bind((host, self.portSearching))
            lsock.setblocking(False)
        except OSError as e:
            print("ERROR ({}): Can't set up broadcast signal socket \n>>({})".format(host, e))
            return False

        print("STATUS (__.__.__.__):{} : Listening for broadcast signals".format(self.portSearching))

        self.selec.register(lsock, selectors.EVENT_READ, data=BroadcastSocketManager())

        return True

    def setup_playing_socket(self) -> bool:
        '''creates the socket used for accepting new connections'''
        try:
            lsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            #create an IPv4 TCP socket
            lsock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            #let recently closed sockets be used anyways
            lsock.bind((self.host, self.portPlaying))
            #these values are the predefined player port at the interface for internet
            lsock.listen()
            lsock.setblocking(False)
            #listen for new connections without blocking
        except OSError as e:
            print("ERROR ({}): Can't set up TCP socket: \n>>{}".format(self.host, e))
            return False

        print('STATUS ({}):{} : Listening for players'.format(self.host, self.portPlaying))
        self.selec.register(lsock, selectors.EVENT_READ, data=None)
        #the data value being None helps us discern it from the broadcast socket and the players' sockets.
        return True

    def close_connection(self, sock:socket.socket) -> None:
        '''close a socket and remove it from the selector'''
        try:
            self.selec.unregister(sock)
            sock.close()
        except KeyError as e:
            #if the selecor was unregistered somewhere else beforehand
            print('ERROR : socket already closed\n>>{}'.format(e))
        return None

    def close_network(self) -> None:
        '''shuts down the whole network'''
        for key in list(self.selec.get_map().values()):
            #create a static list of all selectors
            self.close_connection(key.fileobj)
            #and delete every single one
        self.selec.close()
        #then close the selector
        return

    def notify_searcher(self, key:selectors.SelectorKey, mask:int) -> None:
        '''informs the searching client of the server's details'''
        sock = key.fileobj
        print('UDP SOCKET NOTIFICATION')
        try:
            data, addr = sock.recvfrom(1024)
        except BlockingIOError:
            return

        print("JOINING ({}) : Request {}".format(addr, data.decode(errors='ignore')))

        if data != Server.DISCOVERY_STRING or self.state != Server.STATE_LOBBY:
            print("LEAVING ({}) : Invalid request, or game already running")
            return None
        #check if packet was meant for us, or if we're available

        # Respond with, server IP, player number, and seed later
        info = {}
        info['eventType'] = UserEvents.MAP_INFO
        info['playerNum'] = len(self.players)
        info['host'] = self.host
        info['seed'] = self.seed
        info['sizeGrid'] = self.sizeGrid
        messageToSend = pg.event.Event(UserEvents.MAP_INFO, info)

        sock.sendto(self.pack_message(messageToSend), addr)

        #print("SENDING ({}) : {}".format(addr, self.pack_message(messageToSend)))

        return

    def manage_new_connection(self, key, mask) -> None:
        '''handles the new connection of a client'''
        sock = key.fileobj

        try:
            conn, addr = sock.accept()  # accept connection
        except BlockingIOError:
            #unless of race conditions, improbable circumstances
            return

        print("JOINING ({}) : player wants to join".format(addr))

        # Game already running → refuse connection
        if self.state != Server.STATE_LOBBY or len(self.players) >= Server.MAX_PLAYERS:
            print("LEAVING ({}) : Refusing connection (game full or already in progress)".format(addr))
            conn.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack('ii', 1, 0))
            #Instead of the normal TCP handshake on closing connection, and sends a TCP RST instead, showing an error on the client
            conn.close()    #Accepting and immediately closing the socket
            return

        print("JOINING ({}) : Accepted connection".format(addr))

        conn.setblocking(False)

        player_id = len(self.players)
        data = PlayerSocketManager(player_id, conn, addr)
        self.players.append(data)

        info = {}
        info['eventType'] = UserEvents.PLAYER_ADDED
        info['player'] = player_id
        self.outbox.append(pg.event.Event(UserEvents.PLAYER_ADDED, info))
        #notify all other players of his arrival

        # Register the new client socket
        self.selec.register(conn, selectors.EVENT_READ, data=data)
        return

    def parsePlayerInbox(self, sock:socket.socket, data:PlayerSocketManager) -> None:
        '''read what has been sent by the socket and try to understand it'''

        while True:
            if len(data.inboxStr) < 2:
                #if the inbox is not even long enough to extract a message length
                break

            message_length = struct.unpack("!H", data.inboxStr[:2])[0]
            #decode the message length from big endian to int

            if message_length > Server.MAX_MSG_LEN:
                print("ERROR : Message is too big.")
                self.state = Server.STATE_ENDING
                break


            if len(data.inboxStr) < 2 + message_length:
                #if the inbox doesn't contain the full message yet
                break

            incomingMessage = self.unpack_message(data.inboxStr[2:2+message_length])
            data.inboxStr = data.inboxStr[2+message_length:]
            #extract the message

            if incomingMessage != None:
                self.inbox.append(incomingMessage)
                print('STATUS : New message to interpret {}'.format(incomingMessage))
            else:
                #if we received an invalid message, stop everything
                print('STATUS : Invalid message from client, stopping')
                self.state = Server.STATE_ENDING

        return

    def service_connection(self, key:selectors.SelectorKey, mask:int) -> None:
        '''handles new socket event from players'''
        sock:socket.socket = key.fileobj
        data:PlayerSocketManager = key.data

        if mask & selectors.EVENT_READ:
            try:
                recv_data = sock.recv(1024)  #read what has been sent
            except (ConnectionResetError, OSError):
                recv_data = b''

            if recv_data:   #if the data is to read
                data.inboxStr += recv_data
                #print('INCOMING ({}) : Receiving data {}'.format(data.addr, recv_data))
                self.parsePlayerInbox(sock, data)

            else:           #if the socket is closing
                print("LEAVING ({}): Player left".format(data.addr))

                self.close_connection(sock)
                self.players.remove(data)

                self.state = Server.STATE_ENDING

                return

        if mask & selectors.EVENT_WRITE:
            if data.outboxStr:
                #print("SENDING ({}) : {}".format(data.addr, data.outboxStr))

                try:
                    sent = sock.send(data.outboxStr)  # Should be ready to write
                except (BlockingIOError, ConnectionResetError, OSError) as e:
                    print("ERROR ({}) : Couldn't send \n>>{}".format(data.addr, e))
                    return

                data.outboxStr = data.outboxStr[sent:]

            else: #if there is nothing more to write
                self.set_selector_events(sock, selectors.EVENT_READ, data)
                #stop write events from firing

        return

    def manage_socket_event(self, key:selectors.SelectorKey, mask:int) -> None:
        '''manage the socket event that was fired'''

        if key.data == None:    #helps identify the listening socket
            #means a player wants to join
            self.manage_new_connection(key, mask)
            return

        match key.data.socketType:
            case Server.SOCKET_SEARCHING:
                self.notify_searcher(key, mask)
                #this is a client searching for a server through UDP discovery
            case Server.SOCKET_PLAYING:
                self.service_connection(key, mask)
            case _:
                pass

        return

    def process_events(self) -> None:
        '''process the earliest event in the inbox'''

        if len(self.inbox) == 0:
            return
        earliestEvent = self.inbox.pop(0)

        eventType = earliestEvent.dict.get('eventType', None)

        match eventType:
            case UserEvents.BOARD_PHASE_END:
                earliestEvent.dict['eventType'] = UserEvents.BOARD_PHASE_END_GET
                self.outbox.append(pg.event.Event(UserEvents.BOARD_PHASE_END_GET, earliestEvent.dict))
            case UserEvents.BOARD_MOVE:
                earliestEvent.dict['eventType'] = UserEvents.BOARD_MOVE_GET
                self.outbox.append(pg.event.Event(UserEvents.BOARD_MOVE_GET, earliestEvent.dict))
            case UserEvents.BOARD_SUMMON:
                earliestEvent.dict['eventType'] = UserEvents.BOARD_SUMMON_GET
                self.outbox.append(pg.event.Event(UserEvents.BOARD_SUMMON_GET, earliestEvent.dict))
            case UserEvents.CARD_PHASE_END:
                earliestEvent.dict['eventType'] = UserEvents.CARD_PHASE_END_GET
                self.outbox.append(pg.event.Event(UserEvents.CARD_PHASE_END_GET, earliestEvent.dict))
            case UserEvents.CARD_MOVE:
                print("CARD_MOVE: "+str(earliestEvent.dict))
                earliestEvent.dict['eventType'] = UserEvents.CARD_MOVE_GET
                self.outbox.append(pg.event.Event(UserEvents.CARD_MOVE_GET, earliestEvent.dict))
            case UserEvents.CARD_DRAW:
                earliestEvent.dict['eventType'] = UserEvents.CARD_DRAW_GET
                self.outbox.append(pg.event.Event(UserEvents.CARD_DRAW_GET, earliestEvent.dict))
            case UserEvents.CARD_DISCARD:
                earliestEvent.dict['eventType'] = UserEvents.CARD_DISCARD_GET
                self.outbox.append(pg.event.Event(UserEvents.CARD_DISCARD_GET, earliestEvent.dict))
            case UserEvents.CARD_CONSUME:
                earliestEvent.dict['eventType'] = UserEvents.CARD_CONSUME_GET
                self.outbox.append(pg.event.Event(UserEvents.CARD_CONSUME_GET, earliestEvent.dict))
            case UserEvents.PING:
                earliestEvent.dict['eventType'] = UserEvents.PONG
                self.outbox.append(pg.event.Event(UserEvents.PONG, earliestEvent.dict))
            case UserEvents.PLAYER_READY:
                self.playersReady += 1
                if self.playersReady == len(self.players):
                    #If all players are ready, start the game
                    self.state = Server.STATE_GAME
                    info = {}
                    info['player'] = -1
                    info['eventType'] = UserEvents.START_GAME
                    self.outbox.append(pg.event.Event(UserEvents.START_GAME, info))
            case _:
                print('ERROR : INBOX WITH UNKNOWN EVENT {}'.format(earliestEvent))
        return

    def broadcast_events(self) -> None:
        '''process the earliest event in the outbox'''

        if len(self.outbox) == 0:
            return
        earliestEvent = self.outbox.pop(0)

        eventPlayerId = earliestEvent.dict.get('player', None)
        #find the id of the player that has sent the event

        if eventPlayerId == None:
            print('ERROR : EVENT IN OUTBOX WITH INVALID DATA {}'.format(earliestEvent))
            return

        playersToBroadcastTo = [sockManag for sockManag in self.players if sockManag.player != eventPlayerId]
        #find all players to which we must send the event

        messageToSend = self.pack_message(earliestEvent)

        for sockManag in playersToBroadcastTo:
            self.queue_message(sockManag.socket, messageToSend, sockManag)

        return

    def run(self) -> None:
        '''iterate over sockets to update connections'''
        events = self.selec.select(timeout=0.1)
        for key, mask in events:
            self.manage_socket_event(key, mask)

        if len(self.inbox) != 0:
            self.process_events()

        if self.state == Server.STATE_ENDING:
            raise RuntimeError('A player disconnected, or communication is erroneous')

        if len(self.outbox) != 0:
            self.broadcast_events()

def main() -> None:
    server = Server()

    try:
        while True:
            server.run()

    except (KeyboardInterrupt, RuntimeError):
        print("Exiting...")

    finally:
        server.close_network()

    return

main()
