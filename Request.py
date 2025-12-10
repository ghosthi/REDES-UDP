import mimetypes
import socket

CODES = {
    200: "OK",
    204: "No Content",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    418: "I'm a teapot",
    500: "Internal Server Error",
    501: "Not Implemented",
    505: "HTTP Version Not Supported"
}

METHODS = [
    "GET",
	"HEAD",
	"POST",
	"PUT",
	"DELETE",
	"CONNECT",
	"OPTIONS",
    "TRACE"
]

class Request:

    @staticmethod
    def parse(raw: bytes):
        head, _, _ = raw.partition(b"\r\n\r\n")

        lines = head.split(b"\r\n")
        headers = [line.decode() for line in lines]

        method = None
        if lines:
            parts = lines[0].decode().split()
            if len(parts) >= 1:
                method = parts[0]

        return method, headers

    @staticmethod
    def is_method_valid(method) -> bool:
        return method in METHODS
    
    @staticmethod
    def is_code_valid(code) -> bool:
        return code in CODES.keys()

    @staticmethod
    def response(s: socket, code: int, file_bytes: bytes = b"", filename: str = "") -> bytes:
        CRLF = "\r\n"
        headers = []

        if not Request.is_code_valid(code):
            code = 500
            print("[ERROR][INVALID_HTTP] Responding 500 instead!!!")

        mime, _ = mimetypes.guess_type(filename)
        if mime is None:
            mime = "text/plain; charset=utf-8"

        if code == 200:
            headers = [
                f"Content-Type: {mime}",
                f"Content-Length: {len(file_bytes)}",
                "Connection: close"
            ]

        if file_bytes != b"":
            headers.append(f'{CRLF}{file_bytes.decode()}')

        headers.insert(0, f"HTTP/1.1 {code} {CODES[code]}")
        response = "".join(h + CRLF for h in headers)
        log(response)
        s.sendall(response.encode())

def log(msg):
    return print(f"\n{msg}")