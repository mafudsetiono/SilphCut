from abc import ABC, abstractmethod
from typing import BinaryIO
from pathlib import Path
import shutil

class StorageProvider(ABC):
    @abstractmethod
    def save(self, path: str, data: bytes) -> None:
        pass
        
    @abstractmethod
    def delete(self, path: str) -> None:
        pass
        
    @abstractmethod
    def exists(self, path: str) -> bool:
        pass
        
    @abstractmethod
    def move(self, src: str, dest: str) -> None:
        pass
        
    @abstractmethod
    def copy(self, src: str, dest: str) -> None:
        pass
        
    @abstractmethod
    def get_uri(self, path: str) -> str:
        pass
        
    @abstractmethod
    def get_local_path(self, path: str) -> str:
        pass
        
    @abstractmethod
    def open_stream(self, path: str, mode: str = "rb") -> BinaryIO:
        pass

class LocalStorageProvider(StorageProvider):
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
    def _full_path(self, path: str) -> Path:
        return self.base_path / path

    def save(self, path: str, data: bytes) -> None:
        p = self._full_path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def delete(self, path: str) -> None:
        p = self._full_path(path)
        if p.exists():
            p.unlink()

    def exists(self, path: str) -> bool:
        return self._full_path(path).exists()

    def move(self, src: str, dest: str) -> None:
        s = self._full_path(src)
        d = self._full_path(dest)
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(s), str(d))

    def copy(self, src: str, dest: str) -> None:
        s = self._full_path(src)
        d = self._full_path(dest)
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(s), str(d))

    def get_uri(self, path: str) -> str:
        return f"file://{self._full_path(path).absolute()}"

    def get_local_path(self, path: str) -> str:
        return str(self._full_path(path).absolute())

    def open_stream(self, path: str, mode: str = "rb") -> BinaryIO:
        p = self._full_path(path)
        return open(p, mode)
