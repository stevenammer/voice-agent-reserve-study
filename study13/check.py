"""Rebuild both results and check the numbers on the study pages."""
import gzip
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent.parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    data = {}
    with tempfile.TemporaryDirectory() as tmp:
        for study in (13, 10):
            folder = ROOT / f'study{study}'
            paths = []
            for machine in 'ab':
                source = folder / f'machine-{machine}.json.gz'
                target = Path(tmp) / f'{study}-{machine}.json'
                with gzip.open(source, 'rb') as src, target.open('wb') as dst:
                    dst.write(src.read())
                data[study, machine] = json.loads(target.read_text())
                paths.append(str(target))
            output = subprocess.run([sys.executable, str(folder / f'score{study}.py'), *paths], check=True, capture_output=True, text=True).stdout
            require(output == (folder / 'result.txt').read_text(), f'Study {study} scorer output differs')
    for machine, expected in zip('ab', ((16, 179), (20, 150))):
        ladder = dict(data[13, machine]['ladder'])
        require(tuple(round(1000 * ladder[n]) for n in (20, 22)) == expected and data[13, machine]['calls'] == 22, 'Practice load mismatch')
    for machine, expected in zip('ab', (3.75, 1.13)):
        values = [x for row in data[10, machine]['rows'] if row['arm'] == 'whole' for x in row['extra']]
        require(round(1000 * mean(values), 2) == expected, 'Study 10 extra wait mismatch')
    rules = (ROOT / 'study13/PREREGISTRATION.md').read_text()
    require('3.9 ms and 1.2 ms' in rules and '40 to 150 ms' in rules and 'more than 100 ms' in rules, 'Study 13 rules changed')
    require('under 5 ms' in (ROOT / 'study10/PREREGISTRATION.md').read_text(), 'Study 10 load rule changed')
    recount = (ROOT / 'study13/recount.txt').read_text()
    require('lower with first in 20, the same in 11, higher in 29 of 60; middle seed +0 ms, range -2319 to +3061' in recount, 'Recount changed')
    # These inventories cover every number on both pages, including study names.
    expected = {
        13: '10 13 22 5 +223 95 -25 +494 40 150 10 10 3.75 1.13 5 3.88 1.17 13 20 16 20 22 179 150 22 60 1486 827 145 51 18864 1709 862 180 73 18110 +395 -62 +888 +47 -41 +141 22 5 39 100 5 20 11 29 60 0 3,061 18 9 117 20 20 22 16 20 150 179 10 10 13',
        10: '10 13 10 13',
    }
    for study in (13, 10):
        text = (ROOT / f'study{study}/README.md').read_text()
        # Ignore link destinations and code names; visible text remains checked.
        text = re.sub(r'\]\([^)]*\)', ']', text)
        text = re.sub(r'`[^`]*`', '', text)
        nums = re.findall(r'(?<![\w.])[+-]?\d+(?:,\d{3})*(?:\.\d+)?', text)
        require(nums == expected[study].split(), f'Study {study} page numbers differ: {nums}')
    print('Both scorer outputs, practice loads, rules, recount and page numbers match.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f'Check failed: {exc}', file=sys.stderr)
        sys.exit(1)
