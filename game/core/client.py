import socket
import selectors
import pygame as pg
from .user_events import UserEvents
import json
import struct

class BroadcastSocketManager():
    '''broadcast socket manager class'''

    def __init__(self):
        self.socketType = Client.SOCKET_SEARCHING

class PlayerSocketManager():
    '''manager used for the TCP player sockets'''

    def __init__(self, sock:socket.socket, addr:str):
        self.socketType = Client.SOCKET_PLAYING

        self.inboxStr = b""
        self.outboxStr = b""

        self.socket = sock
        self.addr = addr

        self.connected = False

        self.connectionStart = 0
        self.lastPing = 0

class Client:
    SOCKET_SEARCHING = 0    #socket is of type UDP discovery packet reciever
    SOCKET_PLAYING = 1      #socket is of type TCP player interaction socket
    
    STATE_START = 0
    STATE_SEARCHING = 1
    STATE_FOUND = 2
    STATE_LOBBY = 3
    STATE_GAME = 4
    STATE_ENDING = 5
    
    MAX_MSG_LEN = 4096
    DISCOVERY_STRING = b"SLIDESWIPE_DISCOVERY"
    TIMEOUT_THRESHOLD = 6000

    SEARCH_INTERVAL = 30*2
    PING_INTERVAL = 30*5

    def __init__(self, isMainScript:bool):
        self.selec = selectors.DefaultSelector()

        self.selecTimeout = 0.0
        if isMainScript == True:
            self.selecTimeout = 1/30

        self.host = ''
        self.portPlaying = 5000
        self.portSearching = 5001
        
        self.inbox:list[pg.event.Event] = []
        self.outbox:list[pg.event.Event] = []
        
        self.state = Client.STATE_START

        self.sockBroadcast:socket.socket|None = None
        self.sockManagPlaying:PlayerSocketManager|None = None

        self.tick = 0

        self.setup_discovery_socket()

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
        msg['eventType'] = event.type

        raw = json.dumps(msg).encode("utf-8")
        return struct.pack("!H", len(raw)) + raw
    
    def unpack_message(self, msg:bytes) -> pg.event.Event | None:
        '''turns a byte stream into an event'''
        try:
            eventMessage:dict = json.loads(msg.decode("utf-8"))
        except Exception as e:
            print("ERROR : Bad message ({})\n>>".format(msg, e))
            return None
        
        eventType = eventMessage.get('eventType', None)

        match eventType:
            case UserEvents.MAP_INFO | UserEvents.PLAYER_ADDED | UserEvents.START_GAME:
                return pg.event.Event(eventType, eventMessage)
            case UserEvents.BOARD_PHASE_END_GET | UserEvents.BOARD_MOVE_GET | UserEvents.BOARD_SUMMON_GET:
                return pg.event.Event(eventType, eventMessage)
            case UserEvents.CARD_PHASE_END_GET | UserEvents.CARD_MOVE_GET | UserEvents.CARD_DRAW_GET | UserEvents.CARD_DISCARD_GET | UserEvents.CARD_CONSUME_GET:
                return pg.event.Event(eventType, eventMessage)
            case UserEvents.PONG:
                return pg.event.Event(eventType, eventMessage)
            case _:
                print('ERROR : Bad message contents, no type ({})'.format(msg))
                return None

        return pg.event.Event(UserEvents.MAP_INFO, eventMessage)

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
    
    def setup_discovery_socket(self) -> bool:
        '''creates the socket used for searching for servers'''
        data = BroadcastSocketManager()

        try:
            sockBroadcast = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            #create an IPv4 UDP socket
            sockBroadcast.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sockBroadcast.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            #sockBroadcast.bind(('', self.portSearching))  # équivalent à 0.0.0.0
            #, that makes broadcast messages
            sockBroadcast.setblocking(False)
            
        except OSError as e:
            print("ERROR ({}): Can't set up broadcast signal socket \n>>({})".format('255.255.255.255', e))
            return False

        print("STATUS (255.255.255.255):{} : Ready to send broadcast signals".format(self.portSearching))

        self.sockBroadcast = sockBroadcast
        self.selec.register(sockBroadcast, selectors.EVENT_READ, data=data)
        return True

    def search_server(self) -> None:
        print('STATUS (255.255.255.255) : Searching for server')
        self.sockBroadcast.sendto(self.DISCOVERY_STRING, ('255.255.255.255', self.portSearching))
        
        return

    def check_server_broadcast_response_valid(self, info:dict) -> bool:
        '''check if the dict sent to us from UDP broadcast has valid data'''
        required_fields = {'playerNum', 'eventType', 'host', 'seed', 'sizeGrid'}
        if not required_fields.issubset(info):
            #if the event doesn't have the following keys
            return False
        
        if not isinstance(info["playerNum"], int):
            return False
        if info["playerNum"] < 0 or info["playerNum"] > 3:
            return False
        
        if not isinstance(info["seed"], int):
            return False
        
        if not isinstance(info["host"], str):
            return False    
        try:
            socket.inet_aton(info["host"])
            #if the IP is valid, it can be converted into a 32bit binary format
        except OSError:
            return False
        
        return True
    
    def setup_game_socket(self) -> bool:
        '''create and customize the game socket'''
        try:
            sockGame = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            #create an IPv4 TCP socket
            sockGame.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sockGame.setblocking(False)
            sockGame.connect_ex((self.host, self.portPlaying))
            
        except OSError as e:
            print("ERROR ({}): Can't set up TCP socket: \n>>{}".format(self.host, e))
            return False

        print('STATUS ({}):{} : Connected to server'.format(self.host, self.portPlaying))
        
        self.sockManagPlaying = PlayerSocketManager(sockGame, self.host)
        self.sockManagPlaying.connectionStart = self.tick
        self.selec.register(sockGame, selectors.EVENT_READ | selectors.EVENT_WRITE, data=self.sockManagPlaying)
        return True

    def manage_server_found(self, key:selectors.SelectorKey, mask:int) -> None:
        '''manage interaction from the UDP socket'''
        sock = key.fileobj
        
        try:
            msg, addr = sock.recvfrom(1024)
        except BlockingIOError:
            return

        if len(msg) < 2:
            return

        length = struct.unpack("!H", msg[:2])[0]

        if length > Client.MAX_MSG_LEN or len(msg) != 2 + length:
            print("ERROR : Message of invalid length.")
            return

        received = self.unpack_message(msg[2:])

        if received == None:
            print("ERROR : Message is not JSON, ignoring")
            return
        
        if self.check_server_broadcast_response_valid(received.dict) == False:
            print('ERROR : JSON response is not properly structured, ignoring')
            return

        self.inbox.append(received)

        self.host = received.dict['host']
        self.state = Client.STATE_FOUND

        #print('INCOMING ({}) : NEW VALID UDP MESSAGE {}'.format(addr, received))

        return

    def parsePlayerInbox(self, sock:socket.socket, data:PlayerSocketManager) -> None:
        '''read what has been sent by the socket and try to understand it'''
        
        while True:
            if len(data.inboxStr) < 2:
                #if the inbox is not even long enough to extract a message length
                break

            message_length = struct.unpack("!H", data.inboxStr[:2])[0]
            #decode the message length from big endian to int

            if message_length > Client.MAX_MSG_LEN:
                print("ERROR : Message is too big. Closing connection")
                self.state = Client.STATE_ENDING
                break

            if len(data.inboxStr) < 2 + message_length:
                #if the inbox doesn't contain the full message yet
                break

            incomingMessage = self.unpack_message(data.inboxStr[2:2+message_length])
            data.inboxStr = data.inboxStr[2+message_length:]
            #extract the message

            if incomingMessage != None:
                self.inbox.append(incomingMessage)
                self.reset_timeout()
                print('STATUS : New message to interpret {}'.format(incomingMessage))
            else:
                #if we received an invalid message, stop everything
                print('STATUS : Invalid message from server, stopping')
                self.state = Client.STATE_ENDING

        return

    def service_server(self, key:selectors.SelectorKey, mask:int) -> None:
        '''manage server events'''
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
                print("LEAVING ({}): Server stopped, stopping".format(data.addr))
                
                self.close_connection(sock)
                self.state = Client.STATE_ENDING

                return
        
        if mask & selectors.EVENT_WRITE:
        
            if not data.connected:
                if self.tick - data.connectionStart > Client.TIMEOUT_THRESHOLD:
                    print('STATUS ({}): Connection Timeout, stopping'.format(data.addr))
                    self.close_connection(sock)
                    self.state = Client.STATE_ENDING
                    return

                err = sock.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)

                if err == 0:
                    print("STATUS ({}): Connected!".format(data.addr))
                    data.connected = True
                    data.lastPing = self.tick
                    self.set_selector_events(sock, selectors.EVENT_READ, data)
                else:
                    print("STATUS ({}): Couldn't connect, stopping".format(data.addr))
                    self.close_connection(sock)
                    self.state = Client.STATE_ENDING
                    return

            if data.outboxStr and data.connected:
                #print("SENDING ({}) : {}".format(data.addr, data.outboxStr))

                try:
                    sent = sock.send(data.outboxStr)  # Should be ready to write
                except (BlockingIOError, ConnectionResetError, OSError) as e:
                    print("ERROR ({}) : Couldn't send, stopping \n>>{}".format(data.addr, e))
                    self.close_connection(sock)
                    self.state = Client.STATE_ENDING
                    return
                
                data.outboxStr = data.outboxStr[sent:]
            
            else: #if there is nothing more to write
                self.set_selector_events(sock, selectors.EVENT_READ, data)
                #stop write events from firing
        return

    def manage_socket_event(self, key:selectors.SelectorKey, mask:int):

        if key.data.socketType == Client.SOCKET_SEARCHING:
            #if the event comes from the UDP socket, it is likely to be a server giving us its IP
            self.manage_server_found(key, mask)

        elif key.data.socketType == Client.SOCKET_PLAYING:
            #the event comes from the TCP socket, a gameplay event is here
            self.service_server(key, mask)
        
        else:
            self.state = Client.STATE_ENDING
        
        return

    def send_events(self) -> None:
        if len(self.outbox) == 0 or self.sockManagPlaying == None:
            return
        
        earliestEvent = self.outbox.pop(0)
        messageToSend = self.pack_message(earliestEvent)

        self.queue_message(self.sockManagPlaying.socket, messageToSend, self.sockManagPlaying)

        return

    def run(self):

        events = self.selec.select(timeout=self.selecTimeout)
        
        for key, mask in events:
            self.manage_socket_event(key, mask)
        
        if self.state == Client.STATE_FOUND:
            if self.sockBroadcast:
                self.close_connection(self.sockBroadcast)
                self.sockBroadcast = None
            self.setup_game_socket()
            self.state = Client.STATE_LOBBY
        
        if self.sockManagPlaying != None and self.sockManagPlaying.connected:
            if self.tick - self.sockManagPlaying.lastPing > Client.TIMEOUT_THRESHOLD:
                print("STATUS : Timeout, stopping")
                self.close_connection(self.sockManagPlaying.socket)
                self.state = Client.STATE_ENDING

        if self.state == Client.STATE_ENDING:
            raise RuntimeError('The server stopped, or communication is erroneous')

        if self.state == Client.STATE_SEARCHING and self.tick % Client.SEARCH_INTERVAL == 0:
            self.search_server()

        if self.state in (Client.STATE_GAME, Client.STATE_LOBBY) and self.tick % Client.PING_INTERVAL == 0:
            info = {}
            info['player'] = -1
            self.outbox.append(pg.event.Event(UserEvents.PING, info))

        if len(self.outbox) != 0:
            self.send_events()

        self.tick += 1
    
    def reset_timeout(self) -> None:
        if self.sockManagPlaying != None:
            self.sockManagPlaying.lastPing = self.tick

def main(isMainScript:bool):
    client = Client(isMainScript)
    client.state = Client.STATE_SEARCHING

    try:
        while True:
            client.run()

    except (KeyboardInterrupt, RuntimeError):
        print("Exiting...")

    finally:
        client.close_network()

    return

if __name__ == '__main__':
    main(1)
#python -m game.core.client