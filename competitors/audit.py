"""Recount published labels only. Default is offline. --live checks for drift."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
URL = 'https://supermemory.ai/research/runs/longmemeval/'


def parse(raw):
    rows = []
    for item in re.findall(r'<li class="q".*?</li>', raw.decode(), re.DOTALL):
        qid, category, label = [re.search(r'data-' + key + r'="([^"]+)"', item)[1]
                                for key in ('id', 't', 'o')]
        rows.append(dict(id=qid, category=category, passed=str(int(label == 'pass')),
                         tuning=str(int('>tuning<' in item))))
        assert label in ('pass', 'miss')
    assert len(rows) == len({r['id'] for r in rows}) == 500
    return rows


def summarize(rows):
    counts = collections.defaultdict(lambda: dict(total=0, passed=0))
    for row in rows:
        for key in ('overall', row['category'], 'flagged' if row['tuning']=='1' else 'unflagged'):
            counts[key]['total'] += 1
            counts[key]['passed'] += int(row['passed'])
    return json.dumps(counts, indent=2, sort_keys=True)


if __name__ == '__main__':
    dest = ROOT / 'vendor_labels.csv'
    if len(sys.argv) == 3 and sys.argv[1] == '--import':
        source = Path(sys.argv[2]).read_bytes()
        data = parse(source)
        with dest.open('x', newline='') as stream:
            writer = csv.DictWriter(stream, list(data[0]))
            writer.writeheader()
            writer.writerows(data)
        with (ROOT/'vendor_recount.json').open('x') as stream:
            json.dump(dict(url=URL, sha256=hashlib.sha256(source).hexdigest(),
                           counts=json.loads(summarize(data))), stream, indent=2)
    else:
        with dest.open(newline='') as stream:
            data = list(csv.DictReader(stream))
        if '--live' in sys.argv:
            source = subprocess.check_output(['curl', '-fsSL', '--max-time', '60', URL])
            assert parse(source) == data, 'public rows or order changed'
        record = json.loads((ROOT/'vendor_recount.json').read_text())
        assert record['counts'] == json.loads(summarize(data))
    print(summarize(data))
