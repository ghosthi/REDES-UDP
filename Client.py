import os
import re
import threading
from Encoder import Encoder
from Server import SERVER_IP, SERVER_PORT
from socket import socket, AF_INET, SOCK_STREAM
import time

class Client:

    def __init__(self, debugCheckFile = False):
        print("Initializing client...\n")
        self.debugCheckFile = debugCheckFile
        self.running = True
        self.output = f'./files/out{time.time_ns()}'
        self.current_length = 0
        self.socket = None
        while self.running:
            try:
                self.getInput()
                self.request()
            except FileNotFoundError:
                continue
            except KeyboardInterrupt:
                print("Keyboard interrupted execution")
                self.close()
                pass
            except:
                print("Server response time out! Try again")

    def getInput(self):
        requiring_addr = True
        while requiring_addr:
            shell_input = input("Please type file path '{IP}:{PORT}' or 'exit' to quit: ")

            if shell_input in ["exit", "quit", "/q", ":wq"]:
                self.running = False
                self.close()
                return

            if self.debugCheckFile and shell_input == "":
                shell_input = f"{SERVER_IP}:{SERVER_PORT}"

            if shell_input.count(":") < 1:
                print("Invalid Address!!!")
            else:
                server_ip = shell_input[0:shell_input.find(":")]
                server_port = shell_input[shell_input.find(":")+1:]
                requiring_addr = False

        self._transmitting = False
        self._ip = server_ip
        self._port = int(server_port)

        with socket(AF_INET, SOCK_STREAM) as s:
            self.socket = s
            self.socket.connect((self._ip, self._port))
            out_t = threading.Thread(target=self.request, daemon=True)
            in_t = threading.Thread(target=self.receive, daemon=True)

            out_t.start()
            in_t.start() 

            out_t.join()
            in_t.join()
    
    def request(self):
        while self.socket is not None :
            print("Choose opperation number or 'exit' to quit: ")
            print("\t[0] File")
            print("\t[1] Chat")
            shell_input = input("").strip()
            
            if not re.match('^(0|1|quit|exit|/q|:wq)$', shell_input):
                print("Invalid opperation!!!")
            else:
                if re.match('quit|exit|/q|:wq', shell_input):
                    self.running = False
                    self.close()
                    print("Goodbye :)")
                    return

                if int(shell_input) == 0:
                    filepath = input("Type file path: ").strip()
                    self.getFile(filepath)
                elif int(shell_input) == 1:
                    msg = input("Type message: ").strip()
                    self.sendMsg(msg)

                filename = shell_input[shell_input.find("/"):]
                self._fname = filename

    def getFile(self, filename: str):
        print(f'requesting {filename}')
        self.socket.send(Encoder.encode("GET", filename.encode()))

    def receive(self):
        while self.socket is not None:
            try:
                msg = self.socket.recv(Encoder.BYTES_SIZE["msg"])
            except (OSError, ConnectionResetError, ConnectionAbortedError):
                return
            if not msg:
                return

            decoded = Encoder.decode(msg)
            if Encoder.TYPES[decoded["type"]] == "DATA":
                self.processData(decoded)
            elif Encoder.TYPES[decoded["type"]] == "MSG":
                print(f"[MSG][SERVER] {decoded["data"].decode()}")
            elif Encoder.TYPES[decoded["type"]] == "ERR":
                print(f"[ERR][SERVER] {decoded["data"].decode()}")

    def sendMsg(self, msg: str):
        self.socket.send(Encoder.encode("MSG", msg.encode()))
    
    def processData(self, decoded: dict):
        type = Encoder.TYPES[decoded["type"]]
        if decoded["code"] == 200:
            self.current_length += len(decoded['data'])
            local = Encoder.SHA_256(decoded['data'])
            hash = decoded['sha256']
            
            if not os.path.exists(self.output):
                with open(self.output, "wb") as f:
                    pass  # cria arquivo vazio
                
            if hash != local:
                print(f"[GET][SHA256][ERROR] Expected: {hash} Local: {local}")
            elif self.debugCheckFile:
                pass # print(f"[GET][SHA256][SUCCESS] Expected: {hash} Local: {local}")

            if self.current_length == decoded['total_size']:
                print(f"[GET][RESPONSE] File {self.output} stored")
                self.output = f'./files/out{time.time_ns()}'
                self.current_length = 0
            else:
                self.writeFile(decoded['data'])
        else:
            print(f"[GET][ERROR][{decoded["code"]}] {decoded['data'].decode()}")

    def writeFile(self, content):
        with open(self.output, "ab") as f: 
            f.write(content)

    def close(self):
        if self.socket is not None:
            self.socket.send(Encoder.encode("END"))
            self.socket.close()
            self.socket = None