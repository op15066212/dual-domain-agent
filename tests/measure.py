"""Run from the repository root. Baseline is read from Git, never executed remotely."""
from pathlib import Path
import json
import runpy
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory
from timeit import repeat

ROOT = Path(__file__).resolve().parents[1]
BASE = '51092489296e0b250aca25914c708364c0a45215'
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT / 'examples')]
from examples.explore import Tool, reusable


def blob(name):
    return subprocess.check_output(['git', 'show', BASE + ':' + name], cwd=ROOT)


def main():
    result = {'baseline': BASE, 'python': sys.version.split()[0], 'graphs': []}
    with TemporaryDirectory() as folder:
        path = Path(folder) / 'explore.py'
        path.write_bytes(blob('examples/explore.py'))
        old = runpy.run_path(str(path))['reusable']
        for n in (4, 15):
            catalog = {'0': Tool(1)}
            for i in range(1, n + 1):
                for side in 'ab':
                    dependencies = tuple((x + str(i - 1), 1) for x in 'ab') if i > 1 else (('0', 1),)
                    catalog[side + str(i)] = Tool(1, dependencies)
            pair: dict[str, float] = {'layers': n}
            for name, fn in (('old', old), ('new', reusable)):
                assert fn(catalog, 'a' + str(n), 1)
                pair[name + '_median_us'] = round(statistics.median(repeat(
                    lambda: fn(catalog, 'a' + str(n), 1), number=1, repeat=5)) * 1e6, 1)
            result['graphs'].append(pair)
    fence = chr(96) * 3
    for name, raw in (('old', blob('PROMPT.md')), ('new', (ROOT / 'PROMPT.md').read_bytes())):
        body = raw.decode('utf8').replace('\r\n', '\n').split(fence + 'text\n')[1].split('\n' + fence)[0].strip()
        result[name + '_prompt'] = {'characters': len(body), 'bytes': len(body.encode('utf8'))}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
