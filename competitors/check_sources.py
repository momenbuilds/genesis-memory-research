"""Verify the public source snapshots without running their contents."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import subprocess


def verify(row):
    if not row['url'].startswith('https://raw.githubusercontent.com/'):
        raise ValueError('Unexpected host')
    content = subprocess.check_output(['curl', '-fsS', '--max-time', '45', row['url']])
    if sha256(content).hexdigest() != row['sha256']:
        raise ValueError('Digest mismatch for ' + row['path'])
    return row['path']


if __name__ == '__main__':
    with ThreadPoolExecutor(4) as workers:
        for path in workers.map(verify, json.loads(Path(__file__).with_name('pinned.json').read_text())):
            print('verified', path)
