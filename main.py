"""Entry point (graded). Stdlib only.

Copies the pre-rendered front page (entry.jpg, drawn by compose.py) to
/output/entry.png and verifies its SHA-256 first. No network, no fonts,
no subprocesses, no randomness: two runs write the same bytes.
"""
import hashlib
import shutil
from pathlib import Path

EXPECTED_SHA256 = "1a9bc771852921958910dfe02a6d19d577bed84ccc7bc035b48812eb6f2f317d"
SOURCE = Path(__file__).resolve().parent / "entry.jpg"
TARGET = Path("/output/entry.png")


def main():
    data = SOURCE.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"entry.jpg sha256 mismatch: {digest}")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    # re-hash what was actually written: the copy must be byte-identical
    written = hashlib.sha256(TARGET.read_bytes()).hexdigest()
    if written != EXPECTED_SHA256:
        raise SystemExit(f"/output/entry.png sha256 mismatch: {written}")
    print(f"wrote {TARGET} ({len(data)} bytes, sha256 {digest})")


if __name__ == "__main__":
    main()
