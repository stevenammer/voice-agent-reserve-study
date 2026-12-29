"""Splits silence into the wait before a reply starts and the pauses inside it. Standard library only."""
import gzip, json
from pathlib import Path
H = Path(__file__).resolve().parent
with gzip.open(H / 'test.json.gz', 'rt') as f: D = json.load(f)
mean = lambda v: sum(v) / len(v)
def row(speed, way):
    r = [x for x in D if x['slow'] == speed and x['way'] == way]
    # every reply counts the same, as in the main table
    start, every = 1000 * mean([v for x in r for v in x['first']]), 1000 * mean([v for x in r for v in x['quiet']])
    return start, every - start, every
def table():
    out = ['| Voice speed | Just enough: before it starts | Just enough: pauses inside | Higher bar: before it starts | Higher bar: pauses inside |', '| --- | ---: | ---: | ---: | ---: |']
    for s in (1, 2, 3, 4, 5):
        e, b = row(s, 'enough'), row(s, 'bar'); out.append(f'| {s}x | {e[0]:.0f} | {e[1]:.0f} | {b[0]:.0f} | {b[1]:.0f} |')
    return '\n'.join(out)
if __name__ == '__main__':
    print(table())
    page = (H / 'README.md').read_text()
    if '## Where the silence went' in page: assert table() in page, 'the split table on the page is out of date'
