"""Run from the repository root. Baseline is read from Git, never executed remotely."""
from pathlib import Path
import json
import runpy
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory
from timeit import timeit

ROOT = Path(__file__).resolve().parents[1]
BASE = '51092489296e0b250aca25914c708364c0a45215'
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT / 'examples')]
from examples.explore import Tool, reusable


def blob(name, revision=BASE):
    return subprocess.check_output(['git', 'show', revision + ':' + name], cwd=ROOT)


def main():
    previous = '91930f091f548d30d2c31e9391f6fbffa0eabac8'
    result = {'baseline': BASE, 'previous': previous, 'python': sys.version.split()[0], 'graphs': []}
    with TemporaryDirectory() as folder:
        path = Path(folder) / 'explore.py'
        prior = {}
        for label, revision in (('old', BASE), ('previous', previous)):
            path.write_bytes(blob('examples/explore.py', revision))
            prior[label] = runpy.run_path(str(path))['reusable']
        for n in (4, 15, 1200):
            if n == 1200:
                catalog = {str(i): Tool(1, ((str(i - 1), 1),) if i else ()) for i in range(n)}
                target = str(n - 1)
            else:
                catalog = {'0': Tool(1)}
                for i in range(1, n + 1):
                    for side in 'ab':
                        deps = tuple((x + str(i - 1), 1) for x in 'ab') if i > 1 else (('0', 1),)
                        catalog[side + str(i)] = Tool(1, deps)
                target = 'a' + str(n)
            # The old recursive implementation is intentionally not timed on the 1,200-node chain.
            funcs = [('previous', prior['previous']), ('new', reusable)]
            if n != 1200:
                funcs.insert(0, ('old', prior['old']))
            samples = {label: [] for label, _ in funcs}
            for turn in range(9):
                for label, fn in (funcs if turn % 2 == 0 else reversed(funcs)):
                    assert fn(catalog, target, 1)
                    count = 1 if label == 'old' and n == 15 else 20
                    samples[label].append(timeit(lambda: fn(catalog, target, 1), number=count) * 1e6 / count)
            pair = {label + '_median_us': round(statistics.median(ts), 1) for label, ts in samples.items()}
            result['graphs'].append({'nodes' if n == 1200 else 'layers': n, **pair})
    fence = chr(96) * 3
    for name, raw in (('old', blob('PROMPT.md')), ('new', (ROOT / 'PROMPT.md').read_bytes())):
        body = raw.decode('utf8').replace('\r\n', '\n').split(fence + 'text\n')[1].split('\n' + fence)[0].strip()
        result[name + '_prompt'] = {'characters': len(body), 'bytes': len(body.encode('utf8'))}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
