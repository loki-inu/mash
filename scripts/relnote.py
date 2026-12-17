#!/usr/bin/env -S pkgx +git python@3
"""Launch a SHA-256 pinned relnote zipapp."""

import hashlib
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

VERSION = "v0.3.8"
URL = (
    "https://github.com/loki-inu/relnote/releases/download/"
    f"{VERSION}/relnote.pyz"
)
EXPECTED_SHA256 = "49a485a39a7f6642e5677177784d5c24e6fb8734a8f17a33a715b12bb9195a69"


def cache_path() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or ""
    root = Path(base).expanduser() if base else Path.home() / ".cache"
    return root / "relnote" / VERSION / "relnote.pyz"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def die(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def reject(path: Path, digest: str) -> None:
    path.unlink(missing_ok=True)
    die(
        f"error: SHA-256 mismatch for {path}\n"
        f"expected {EXPECTED_SHA256}\n"
        f"got      {digest}"
    )


def download(dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(
        prefix=".relnote-", suffix=".partial", dir=dest.parent
    )
    tmp = Path(name)
    try:
        with os.fdopen(fd, "wb") as out:
            request = urllib.request.Request(
                URL, headers={"User-Agent": "relnote-mash/0.3.8"}
            )
            with urllib.request.urlopen(request, timeout=120) as response:
                while True:
                    chunk = response.read(64 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
            out.flush()
            os.fsync(out.fileno())
        digest = sha256_file(tmp)
        if digest != EXPECTED_SHA256:
            reject(tmp, digest)
        os.replace(tmp, dest)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def main() -> None:
    dest = cache_path()
    if not dest.is_file():
        download(dest)
    digest = sha256_file(dest)
    if digest != EXPECTED_SHA256:
        reject(dest, digest)
    os.execv(sys.executable, [sys.executable, os.fspath(dest), *sys.argv[1:]])


if __name__ == "__main__":
    main()
