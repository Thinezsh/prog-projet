import socket
import json
import pygame
# import select

# ## Monitor socket for readiness
# readable, writable, exceptional = select.select(
#     [socket_list], [write_sockets], [error_sockets], timeout
# )

class ClientConnection:
    def __init__(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setblocking(False)
        self.socket.settimeout(0.01)
        host = '127.0.0.1'
        port = 9999
        self.headerLength = 10
        self.socket.connect((host, port))
        # self.id = self.socket.recv(256).decode()
        # print(f"Connected to {host} with id of {self.id}")

    ## Read n bytes, and treat that as a json string.
    def _recieve_JsonMsg(self, msgLength):
        try:
            print(msgLength)
            msgVal = self.socket.recv(msgLength)
            print(msgVal)
            return json.loads(msgVal)
        except socket.error as e:
            print("error in recv_PickledMsg")
            print(e)

    def recieveHeader(self):
        try:
            msgLength = (str(self.socket.recv(10).decode()))
            if(msgLength):
                msgLength = int(msgLength)
                msg = self._recieve_JsonMsg(msgLength)
                return msg
            else:
                print("error in msg_recv")
        except socket.error as e:
            if str(e) == "timed out":
                return
            print("error in recieveHeader")
            print(e)

    def sendMsg(self, msg:dict):
        encodedMsg = json.dumps(msg)
        lenMsg = len(encodedMsg)
        raw_message = (f"{lenMsg:>{self.headerLength}}"+encodedMsg).encode()
        self.socket.send(raw_message)
