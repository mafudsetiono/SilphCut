import hashlib
from typing import BinaryIO

class AssetHasher:
    @staticmethod
    def calculate_sha256(stream: BinaryIO) -> str:
        hasher = hashlib.sha256()
        for chunk in iter(lambda: stream.read(4096), b""):
            hasher.update(chunk)
        stream.seek(0)
        return hasher.hexdigest()
