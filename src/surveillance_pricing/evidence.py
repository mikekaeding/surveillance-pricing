"""Evidence-file helpers for observation auditability."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path


def hash_optional_file(path: str | None) -> str | None:
    """Return the SHA-256 digest for an optional local file path."""

    if not path:
        return None
    return hash_file(Path(path))


def hash_file(path: Path) -> str:
    """Return the SHA-256 digest for a local evidence file."""

    digest = sha256()
    with path.open("rb") as evidence_file:
        for chunk in iter(lambda: evidence_file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
