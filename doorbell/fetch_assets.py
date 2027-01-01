"""Fetch the pinned Poly Haven sources."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
lock = json.loads(Path(__file__).with_name('assets.json').read_text())

def fetch(item):
    name, entry = item
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    data = path.read_bytes() if path.exists() else b''
    if hashlib.md5(data).hexdigest() != entry['md5']:
        data = subprocess.check_output(['curl', '-fsSL', '--retry', '2', '--max-time', '60', entry['url']])
        if len(data) != entry['size'] or hashlib.md5(data).hexdigest() != entry['md5']:
            raise ValueError(f'Asset digest mismatch: {name}')
        path.write_bytes(data)
    print(name, flush=True)

with ThreadPoolExecutor(max_workers=6) as pool:
    list(pool.map(fetch, lock.items()))
