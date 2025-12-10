from datetime import datetime 
import random
from socket import socket, AF_INET, SOCK_STREAM
import threading
from Request import Request, CODES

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


    def process_request(self, socket: socket, addr):
        addr_log = f"{addr[0]}:{addr[1]}"
        with socket:
            log(f"[CONN][{addr_log}] Connection stablished")
            raw = socket.recv(2048)
            if raw:
                method, headers = Request.parse(raw)
                if not Request.is_method_valid(method):
                    log(f"[{method}][{addr[0]}:{addr[1]}][RESPONSE][CODE] 501")
                    Request.response(socket, CODES['Method Not Allowed'])
                elif method == "GET":
                    log(f"[GET][{addr_log}][REQUEST] {headers[0]}")
                    self.processGet(headers, socket, addr)
            
            socket.close()
            log(f"[CONN][{addr_log}] Connection closed")

    def processGet(self, headers: list, socket: socket, addr):
        try:
            path = headers[0].split(" ")[1]
            if "Server.py" in path or "Request.py" in path:
                log(f"[GET][{addr[0]}:{addr[1]}][RESPONSE][CODE] 401")
                Request.response(socket, 401)
            elif headers[0].split(" ")[2] != "HTTP/1.1":
                log(f"[GET][{addr[0]}:{addr[1]}][RESPONSE][CODE] 505")
                Request.response(socket, 505)
            elif datetime.now().month == 4 and datetime.now().day == 1 and random.random() < 0.001:
                log(f"[GET][{addr[0]}:{addr[1]}][RESPONSE][CODE] 418")
                Request.response(socket, 418, b"I'm a teapot")
            else:
                with open(f"./{path}", "rb") as f:
                    file_data = f.read()
                    if file_data == b"":
                        log(f"[GET][{addr[0]}:{addr[1]}][RESPONSE][CODE] 204")
                        Request.response(socket, 204, file_data, path.split("/")[-1])
                    else:
                        log(f"[GET][{addr[0]}:{addr[1]}][RESPONSE][CODE] 200")
                        Request.response(socket, 200, file_data, path.split("/")[-1])
                    
        except FileNotFoundError:
            log(f"[GET][{addr[0]}:{addr[1]}][RESPONSE][CODE] 404")
            Request.response(socket, 404)
        except Exception as e:
            log(e)
            log(f"[GET][{addr[0]}:{addr[1]}][RESPONSE][CODE] 500")
            Request.response(socket, 500)

def log(msg):
    return print(f"\n{msg}")