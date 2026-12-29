"""Check locked inputs, both analyses, and the published page."""
import gzip
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    for line in (HERE / 'FROZEN.sha256').read_text().splitlines():
        digest, name = line.split('  ', 1)
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, f'Hash mismatch: {name}')
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for letter in 'abcd':
            path = Path(tmp) / f'machine-{letter}.json'
            with gzip.open(HERE / f'machine-{letter}.json.gz', 'rb') as source:
                path.write_bytes(source.read())
            paths.append(str(path))
        for script, output in (('score14.py', 'result.txt'), ('recount.py', 'recount.txt')):
            actual = subprocess.run([sys.executable, str(HERE / script), *paths], check=True, capture_output=True, text=True).stdout
            require(actual == (HERE / output).read_text(), f'{script} differs from {output}')
    result = (HERE / 'result.txt').read_text()
    page = (HERE / 'README.md').read_text()
    for letter in 'abcd':
        block = re.search(rf'machine-{letter}:.*?(?=machine-[abcd]:|\n\nPlain speed)', result, re.S).group()
        rate, seeds = re.search(r'([\d.]+) s to make 1 s of speech, (\d+) of', block).groups()
        scores = [re.search(rf'  {way}\s+silence (\d+)', block).group(1) for way in ('first', 'two', 'enough')]
        diff = re.search(r'just enough minus two ([^,]+)', block).group(1)
        counted = 'No' if 'LEFT OUT' in block else 'Yes'
        row = f'| {letter.upper()} | {rate} | {seeds} | ' + ' | '.join(scores) + f' | {diff} | {counted} |'
        require(row in page, f'Table mismatch: {letter}')
    for phrase in ('Main: just enough minus always two -53 (-104 to -3) YES',
                   'Second: just enough minus first +73 (-4 to +160) CAN\'T TELL',
                   'Main: just enough minus always two +374 (+259 to +513) NO, it loses',
                   'Second: just enough minus first +423 (+264 to +600) NO, it loses',
                   'Advice: just enough only at plain speed'):
        require(phrase in result, f'Verdict mismatch: {phrase}')
    for phrase in ('My advice failed on a real slow voice', 'I can\'t tell',
                   'just enough only at plain speed', "I wouldn't build on it", "hasn't been tried on a real machine"):
        require(phrase in page, f'Page verdict missing: {phrase}')
    clean = re.sub(r'\]\([^)]*\)', ']', page)
    numbers = re.findall(r'(?<![\w.])[+-]?\d+(?:,\d{3})*(?:\.\d+)?', clean)
    expected = '14 +374 97.5 +259 +513 120 +423 +264 +600 199 53 -104 -3 60 1.88 1.8 -44 -114 +26 289 362 415 +73 -4 +160 12 1.61 60 289 415 362 -53 -104 -3 1.88 60 309 422 378 -44 -114 +26 2.66 60 1418 1609 1827 +217 +97 +342 3.01 60 2066 1968 2504 +537 +351 +780 11 15 15 16082 16959 11461 11649 1.61 1.88 1.2 2.66 3.01 2.4'.split()
    require(numbers == expected, f'Page number inventory differs: {numbers}')
    print('Hashes, outputs, table, verdicts and page numbers match.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f'Check failed: {exc}', file=sys.stderr)
        sys.exit(1)
