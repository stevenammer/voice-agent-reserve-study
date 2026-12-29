"""Recompute round 2's published output and README table using only Python."""
import gzip
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WAYS = ('whole', 'first', 'two', 'enough')


def ms(rows):
    return 1000 * sum(sum(r['quiet']) for r in rows) / sum(len(r['quiet']) for r in rows)


def far(a, b, rng):
    ids = sorted(a)
    def difference(sample):
        return ms([a[s] for s in sample]) - ms([b[s] for s in sample])
    values = sorted(difference([rng.choice(ids) for _ in ids]) for _ in range(10000))
    return difference(ids), values[28], values[9971]


def main():
    with gzip.open(HERE / 'test2.json.gz', 'rt') as f:
        data = json.load(f)
    rng = random.Random(22)
    good = True
    lines, table = [], []
    for speed in range(1, 6):
        groups = {w: {r['seed']: r for r in data if r['slow'] == speed and r['way'] == w} for w in WAYS}
        expected = set(range(11200, 11280))
        if any(set(g) != expected for g in groups.values()):
            raise ValueError('Unexpected seeds or missing rows')
        diffs = {w: far(groups['enough'], groups[w], rng) for w in WAYS[:3]}
        good &= all(d[2] < 0 if speed >= 3 else d[0] <= 20 for d in diffs.values())
        scores = {w: round(ms(list(g.values()))) for w, g in groups.items()}
        lines.append(f'{speed}x slower, silence in ms: {scores} | just enough minus ' + ', '.join('%s %+.0f (%+.0f to %+.0f)' % (w, *d) for w, d in diffs.items()))
        d = diffs['two']
        table.append('| %dx | %d | %d | %d | %d | %+.0f (%+.0f to %+.0f) |' % (speed, *(scores[w] for w in WAYS), *d))
    lines.append('Holds up in a fair fight: ' + ('YES' if good else 'NO'))
    if len(data) != 5 * 4 * 80:
        raise ValueError('Unexpected number of rows')
    if '\n'.join(lines) + '\n' != (HERE / 'result2.txt').read_text():
        raise ValueError('Recomputed output differs from result2.txt')
    readme = (HERE / 'README.md').read_text()
    actual = [line for line in readme.splitlines() if line.startswith(tuple(f'| {n}x |' for n in range(1, 6)))]
    if actual != table:
        raise ValueError('Recomputed table differs from README')
    if ('**NO**' in readme) != (not good):
        raise ValueError('README verdict differs')
    print('Round 2 output, README table and verdict match.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        print(f'Check failed: {exc}', file=sys.stderr)
        sys.exit(1)
