"""Patch89 host-only test preparation, applied to the verified Patch88 observer.
Run on a disposable copy of the observer, never on a game ROM or save.
Exact full diff is also in the private Patch89 validation archive.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
changes = {
    "bridge.c": [
        ("after.counter==4", "after.counter==5"),
        ("route29_field(&after,5)", "route29_field(&after,6)"),
        ("route29_field(&ex,5)", "route29_field(&ex,6)"),
        ("SG_PATCH88_DISPOSABLE", "SG_PATCH89_DISPOSABLE"),
    ],
    "victory_save.h": [
        ("route29_field(s,4)", "route29_field(s,5)"),
        ("route29_identity(s,4)", "route29_identity(s,5)"),
    ],
    "test_victory_save.c": [
        (".counter=4,", ".counter=5,"),
        ("bad.counter=5;", "bad.counter=6;"),
    ],
    "start.sh": [
        ("SG_PATCH88_DISPOSABLE", "SG_PATCH89_DISPOSABLE"),
    ],
}
prepared = {}
for name, pairs in changes.items():
    path = root / name
    data = path.read_bytes()
    for old, new in pairs:
        old, new = old.encode(), new.encode()
        if data.count(old) != 1:
            raise ValueError(f"Unexpected parent identity: {name}: {old!r}")
        data = data.replace(old, new)
    prepared[path] = data
for path, data in prepared.items():
    path.write_bytes(data)
