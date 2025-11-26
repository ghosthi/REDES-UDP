import hashlib
import zlib

class Encoder:
    TYPES = {
        1: "GET",
        2: "DATA",
        3: "MSG",
        4: "END",
        5: "ERR"
    }

    BYTES_SIZE = {
        "type": 2,
        "code": 2,
        "len": 4,
        "total_size": 8,
        "sha256": 32,
        "header": 48,
        "msg": 1024,
        "payload": 976,
    }

    # checksum sha256
    SHA_256 = lambda content: hashlib.sha256(content).digest()

    # Encode binário big endian
    BIN_ENC = lambda d, s: d.to_bytes(Encoder.BYTES_SIZE[s], 'big')

    # Decode binário big endian
    BIN_DEC = lambda d: int.from_bytes(d, 'big')

    @staticmethod
    def encode(header: str, data: bytes = b'', size: int = 0, code: int = 200, hash = None) -> bytes:        
        type = [h_id for h_id, h in Encoder.TYPES.items() if h == header][0]
        if size == 0:
            size = len(data)
        if hash is None:
            hash = Encoder.SHA_256(data)

        bytes = Encoder.BIN_ENC(type,"type") + Encoder.BIN_ENC(code, "code")
        bytes += Encoder.BIN_ENC(len(data), "len") + Encoder.BIN_ENC(size, "total_size")
        bytes += hash + data
        
        return bytes

    @staticmethod
    def decode(data):
        len = Encoder.BIN_DEC(data[4:8])
        return {
            "type": Encoder.BIN_DEC(data[0:2]),
            "code": Encoder.BIN_DEC(data[2:4]),
            "len": len,
            "total_size": Encoder.BIN_DEC(data[8:16]),
            "sha256": data[16:48],
            "data": data[48:48+len]
        }