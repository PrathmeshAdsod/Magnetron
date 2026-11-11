import hashlib
import json
from pathlib import Path
from typing import Protocol

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

class Artifacts(Protocol):
    def put(self, project_id: str, value: dict) -> tuple[str, str]: ...
    def read(self, project_id: str, key: str, expected_digest: str) -> dict: ...

class LocalArtifacts:
    """Immutable local adapter; the separate R2 SDK port is not composed here."""
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def path(self, project_id, key):
        if not project_id.isalnum() or not key.startswith(project_id + "/"):
            raise ValueError("Artifact scope mismatch")
        target = (self.root / key).resolve()
        if not target.is_relative_to(self.root / project_id):
            raise ValueError("Invalid artifact path")
        return target

    def put(self, project_id, value):
        data = canonical(value)
        checksum = hashlib.sha256(data).hexdigest()
        key = f"{project_id}/{checksum}.json"
        target = self.path(project_id, key)
        target.parent.mkdir(exist_ok=True)
        try:
            with target.open("xb") as handle:
                handle.write(data)
        except FileExistsError:
            if target.read_bytes() != data:
                raise ValueError("Artifact integrity conflict")
        return key, checksum

    def put_bytes(self, project_id, data, media_type="application/octet-stream"):
        if not isinstance(data, bytes) or not 0 < len(data) <= 16_000_000:
            raise ValueError("Binary artifact exceeds the local byte limit")
        checksum = hashlib.sha256(data).hexdigest()
        key = f"{project_id}/{checksum}.bin"
        target = self.path(project_id, key)
        target.parent.mkdir(exist_ok=True)
        try:
            with target.open("xb") as handle: handle.write(data)
        except FileExistsError:
            if target.read_bytes() != data: raise ValueError("Artifact integrity conflict")
        return key, checksum

    def read_bytes(self, project_id, key, expected_digest):
        target = self.path(project_id, key)
        if not 0 < target.stat().st_size <= 16_000_000: raise ValueError("Artifact exceeds the local byte limit")
        data = target.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected_digest: raise ValueError("Artifact integrity check failed")
        return data

    def read(self, project_id, key, expected_digest):
        data = self.path(project_id, key).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected_digest:
            raise ValueError("Artifact integrity check failed")
        return json.loads(data)
