"""Build a deterministic theme payload and sign it with the publisher's local key."""
import base64
import json
from pathlib import Path
import subprocess
import sys
import zlib

if len(sys.argv) != 3:
    sys.exit("Usage: python3 pack.py owner/repository release-number")
repository, version = sys.argv[1:]
sheets = {}
for path in sorted(Path(".build/art").glob("*.rgba")):
    name, width, height, count = path.stem.rsplit("-", 3)
    data = path.read_bytes()
    assert len(data) == int(width) * int(height) * int(count) * 4
    sheets[name] = [int(width), int(height), int(count),
                    base64.b64encode(zlib.compress(data, 9)).decode()]
payload = dict(schema=1, release=int(version), repository=repository,
               source=Path("theme.py").read_text(), sheets=sheets)
Path(".build").mkdir(exist_ok=True)
Path(".build/payload.json").write_text(json.dumps(payload, separators=(",", ":")))
subprocess.run(["xcrun", "swift", "Sign.swift"], check=True)
