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

class Client:
    SOCKET_SEARCHING = 0    #socket is of type UDP discovery packet reciever
    SOCKET_PLAYING = 1      #socket is of type TCP player interaction socket
    
    STATE_SEARCHING = 1
    STATE_LOBBY = 2
    STATE_GAME = 3
    STATE_ENDING = 4
    
    MAX_MSG_LEN = 4096
    DISCOVERY_STRING = b"SLIDESWIPE_DISCOVERY"

    def __init__(self):
        self.selec = selectors.DefaultSelector()

        self.host = ''
        self.portPlaying = 5000
        self.portSearching = 5001
        
        self.inbox:list[pg.event.Event] = []
        self.outbox:list[pg.event.Event] = []
        
        self.state = Client.STATE_SEARCHING

        self.sockBroadcast:socket.socket = None

        self.tick = 0

        self.setup_discovery_socket()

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
            print("Bad message:", e)
            return

        #eventType = eventMessage.get('eventType', None)
        #proper messages will have this attribute
        #TODO : transform dict into event with dict

        return pg.event.Event(UserEvents.MAP_INFO, eventMessage)

    def close_connection(self, sock:socket.socket) -> None:
        '''close a socket and remove it from the selector'''
        try:
            self.selec.unregister(sock)
            sock.close()
        except KeyError as e:
            #if the selecor was unregistered somewhere else beforehand
            print('socket already closed {}'.format(e))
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
            #, that makes broadcast messages
            sockBroadcast.setblocking(False)
            
        except OSError as e:
            print("Error while setting up broadcast signal socket {}".format(e))
            return False

        print("Ready to send broadcast signals on {}".format(('255.255.255.255', self.portSearching)))

        self.sockBroadcast = sockBroadcast
        self.selec.register(sockBroadcast, selectors.EVENT_READ, data=data)
        return True
    
    def search_server(self) -> None:
        self.sockBroadcast.sendto(self.DISCOVERY_STRING, ('255.255.255.255', self.portSearching))
        return

    def manage_socket_event(self, key:selectors.SelectorKey, mask:int):
        sock = key.fileobj

        msg, addr = sock.recvfrom(1024)

        if len(msg) < 2:
            return
        
        length = struct.unpack("!H", msg[:2])[0]

        received = self.unpack_message(msg[2:2+length])

        print('NEW MESSAGE FROM {} : {}'.format(addr, received))

    def run(self):

        if self.tick % 10 == 0:
            self.search_server()

        events = self.selec.select(timeout=0.1)
        for key, mask in events:
            self.manage_socket_event(key, mask)
        
        self.tick += 1

def main() -> None:
    #start = time.time()
    client = Client()

    try:
        while True:
            client.run()

    except (KeyboardInterrupt, RuntimeError):
        print("Exiting...")

    finally:
        client.close_network()

    return

main()