"""Rebuild Study 12 results and check the published page."""
import gzip
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / 'study12'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    locked = {}
    for line in (HERE / 'FROZEN.sha256').read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        locked[name.strip()] = digest
    for name in ('PREREGISTRATION.md', 'run12.py', 'score12.py'):
        require(name in locked and hashlib.sha256((HERE / name).read_bytes()).hexdigest() == locked[name], f'Locked file differs: {name}')
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for machine in 'ab':
            target = Path(tmp) / f'machine-{machine}.json'
            with gzip.open(HERE / f'machine-{machine}.json.gz', 'rb') as source:
                target.write_bytes(source.read())
            paths.append(str(target))
        for script, output in (('score12.py', 'result.txt'), ('recount.py', 'recount.txt')):
            actual = subprocess.run([sys.executable, str(HERE / script), *paths], check=True, capture_output=True, text=True).stdout
            require(actual == (HERE / output).read_text(), f'{script} output differs from {output}')
    page = (HERE / 'README.md').read_text()
    page = re.sub(r'\]\([^)]*\)', ']', page)
    page = re.sub(r'`[^`]*`', '', page)
    numbers = re.findall(r'(?<![\w.])[+-]?\d+(?:,\d{3})*(?:\.\d+)?', page)
    expected = '29 2026 14 12 49 -90 -9 131 -179 -84 +4 -46 +57 -102 -162 -43 -144 -118 5 5 815 771 44 3,746 668 241 426 2,566 671 480 192 3,141 772 720 52 3,614 756 259 497 2,726 654 422 231 3,156 241 259 480 422 426 497 192 231 5 2,566 2,726 3,141 3,156 1.6 11 1.21 1.15 -730 -120 2.2'.split()
    require(numbers == expected, f'Page numbers differ: {numbers}')
    print('Locked files, both outputs and page numbers match.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f'Check failed: {exc}', file=sys.stderr)
        sys.exit(1)
