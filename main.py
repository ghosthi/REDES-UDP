from Server import Server
from Client import Client
import sys
import shutil

shutil.rmtree('__pycache__')

if __name__ == "__main__":
    server = Server()