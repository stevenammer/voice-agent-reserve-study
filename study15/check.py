"""Check the locked inputs, independent recount and every number on the page."""
import ast
import gzip
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WAYS = ('first', 'two', 'enough', 'bar')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def hashes(manifest, base, names=None):
    lines = manifest.read_text().splitlines()
    entries = [line.split('  ', 1) for line in lines]
    if names is not None:
        require({name for _, name in entries} == names, 'Frozen file list differs')
    for digest, name in entries:
        require(hashlib.sha256((base / name).read_bytes()).hexdigest() == digest, f'Hash mismatch: {name}')


def main():
    hashes(HERE / 'FROZEN.sha256', HERE, {'RULES.md', 'bar.py', 'knobs.json', 'SOURCES.sha256'})
    hashes(HERE / 'SOURCES.sha256', ROOT)
    out = subprocess.run([sys.executable, str(HERE / 'recount.py')], capture_output=True, text=True, check=True).stdout
    require(out == (HERE / 'recount.txt').read_text(), 'Recount differs')
    with gzip.open(HERE / 'test.json.gz', 'rt') as f:
        data = json.load(f)
    require(len(data) == 5 * 4 * 160 and len({(r['slow'], r['way'], r['seed']) for r in data}) == len(data), 'Test rows differ')
    page = (HERE / 'README.md').read_text()
    result = (HERE / 'result.txt').read_text().splitlines()
    verdict = {w: True for w in WAYS[:3]}
    scores_by_speed = {}
    shares_by_speed = {}
    for speed, line in enumerate(result[:5], 1):
        match = re.fullmatch(r"(\d)x slower, silence in ms: (\{.*?\}) \| wasted share: (\{.*?\}) \| higher bar minus (.*)", line)
        require(match and int(match[1]) == speed, 'Result format differs')
        scores, shares = ast.literal_eval(match[2]), ast.literal_eval(match[3])
        differences = {}
        for way, point, low, high in re.findall(r'(first|two|enough) ([+-]?\d+) \(([+-]?\d+) to ([+-]?\d+)\)', match[4]):
            differences[way] = (int(point), int(low), int(high))
            verdict[way] &= int(high) < 0 if speed >= 3 else int(point) <= 20
        require(set(differences) == set(WAYS[:3]), 'Missing differences')
        for way in WAYS:
            rows = [r for r in data if r['slow'] == speed and r['way'] == way]
            require({r['seed'] for r in rows} == set(range(15000, 15160)), 'Seeds differ')
            score = round(1000 * sum(sum(r['quiet']) for r in rows) / sum(len(r['quiet']) for r in rows))
            share = round(sum(r['wasted'] for r in rows) / sum(r['work'] for r in rows), 2)
            require(score == scores[way] and share == shares[way], f'Point or waste differs at {speed}x {way}')
        d = differences['enough']
        table = f'| {speed}x | ' + ' | '.join(str(scores[w]) for w in WAYS) + f' | {d[0]} ({d[1]} to {d[2]}) |'
        require(table in page, f'Table differs at {speed}x')
        scores_by_speed[speed], shares_by_speed[speed] = differences, shares
    require(all(verdict.values()) and result[5:] == ['1. Beats both fixed rules: YES', '2. Beats just enough: YES'] and page.count('**YES.**') == 2, 'Verdicts differ')
    require([abs(scores_by_speed[v]['enough'][0]) for v in (1, 2, 5, 4)] == [5, 12, 48, 61], 'Gain differs')
    require([abs(scores_by_speed[v]['first'][0]) for v in (4, 5)] == [281, 506], 'First-only gains differ')
    require([(round(shares_by_speed[v]['bar'] * 100), round(shares_by_speed[v]['enough'] * 100)) for v in (3, 4, 5)] == [(27, 31), (30, 35), (32, 38)], 'Waste summary differs')
    knobs = json.loads((HERE / 'knobs.json').read_text())
    require([(round(knobs[f'{v} bar'][0], 2), round(sum(knobs[f'{v} bar']), 2)) for v in range(1, 6)] == [(0.3, 0.75), (0.2, 0.65), (0.2, 0.65), (0.2, 0.5), (0.2, 0.5)], 'Thresholds differ')
    clean = re.sub(r'`[^`]*`', '', re.sub(r'\]\([^)]*\)', ']', page))
    nums = re.findall(r'(?<![\w.])[+-]?\d+(?:\.\d+)?', clean)
    expected = '29 2026 14 15 160 1 5 11 99.4 99.4 1 80 99 80 75 -5 -8 -1 2 257 333 257 245 -12 -20 -3 3 615 644 560 541 -19 -36 -3 4 1194 1001 974 913 -61 -85 -38 5 1893 1448 1435 1387 -48 -79 -15 383 339 1 78 0 73 0 2 243 7 234 4 3 507 38 439 90 4 911 44 711 186 5 1346 66 963 405 5 1 12 2 48 61 4 5 281 506 0.75 1 0.65 2 3 0.50 4 5 0.30 1 0.20 3 5 27 31 30 35 32 38 14'.split()
    require(nums == expected, f'Page number inventory differs: {nums}')
    split = subprocess.run([sys.executable, str(HERE / 'split.py')], capture_output=True, text=True, check=True).stdout.strip()
    require(split in page, 'Split table differs')
    print('Hashes, recount, points, waste, verdicts, thresholds and page numbers match.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as exc:
        print(f'Check failed: {exc}', file=sys.stderr)
        sys.exit(1)
