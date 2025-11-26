from Encoder import Encoder
from socket import socket, AF_INET, SOCK_STREAM
import threading


SERVER_IP = '127.0.0.1'
SERVER_PORT = 8002

class Server:
    SERVER_IP = SERVER_IP
    SERVER_PORT = SERVER_PORT

    def __init__(self):
        print("Initializing server...")
        print("Use CTRL+C to stop Server\n")
        self.ip = self.SERVER_IP
        self.port = self.SERVER_PORT
        self.clients: list[socket] = []
        try:
            self.initServer()
        except KeyboardInterrupt:
            print("Keyboard interrupted execution")
            return

    def initServer(self):
        try:
            with socket(AF_INET, SOCK_STREAM) as s:
                s.bind((self.ip, self.port))
                print(f"Listening on {self.ip}:{self.port}")
                chat_thread = threading.Thread(target=self.chat_stream_msg)
                chat_thread.start()
                while True:
                    s.listen()
                    s_client, addr = s.accept()
                    self.clients.append(s_client)
                    thread = threading.Thread(
                        target=self.process_request, 
                        args=(s_client, addr)
                    )
                    thread.start()

        except KeyboardInterrupt:
            print("Server stopped running!")

    def chat_stream_msg(self):
        while True:
            if len(self.clients) > 0:
                try:
                    message = input("Type message to send to clients: ")
                    msg = Encoder.encode("MSG", message.encode())
                    for socket in self.clients:
                        socket.sendall(msg)
                except Exception as e:
                    print(e)

    def process_request(self, socket: socket, addr):
        addr_log = f"{addr[0]}:{addr[1]}"
        with socket:
            log(f"[CONN][{addr_log}] Connection stablished")
            while True:
                data = socket.recv(Encoder.BYTES_SIZE['msg'])
                if data:
                    decoded = Encoder.decode(data)
                    if Encoder.TYPES[decoded["type"]] == "END":
                        self.clients.remove(socket)
                        log(f"[END][{addr_log}] Connection closed")
                        return

                    elif Encoder.TYPES[decoded["type"]] == "MSG":
                        log(f"[MSG][{addr_log}] {decoded["data"].decode()}")

                    elif Encoder.TYPES[decoded["type"]] == "GET":
                        log(f"[GET][{addr_log}][REQUEST] {decoded["data"].decode()}")
                        self.processGet(decoded["data"], socket, addr)
                    else:
                        log(f"[ERROR] Invalid message received {decoded}")
                else:
                    log(f"[CONN][{addr_log}] Connection closed")
                    return
                
    def processGet(self, file_name: str, socket: socket, addr):
        P_SIZE = Encoder.BYTES_SIZE["payload"]
        try:
            with open(f"./{file_name.decode()}", "rb") as f:
                print("Sending file...")
                file_data = f.read()
                file_len = len(file_data)
                hash = Encoder.SHA_256(file_data)
                
                for i in range(0, file_len, P_SIZE):
                    payload = file_data[i:i+P_SIZE]
                    self.send(socket, payload, "DATA", 200, file_len, hash)
                    
        except FileNotFoundError:
            log(f"[GET][{addr[0]}:{addr[1]}][ERROR] File {file_name} not found")
            self.send(socket, f"File {file_name} not found".encode(), "ERR", 404)
        except Exception as e:
            self.send(socket, str(e).encode(), "ERR", 500)

        print("All packages were sent to client!")

    def send(self, socket: socket, msg: str, header: str, code: int = 200, size=0, hash = None):
        socket.sendall(Encoder.encode(header, msg, size, code, hash))

def log(msg):
    return print(f"\n{msg}")