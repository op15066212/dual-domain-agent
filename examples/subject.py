"""Finite AWM experiment. Labels are an external contract, never learned in place."""
from itertools import combinations, product
from math import ceil, log

# Commission, prediction, observation, independent, current, disagrees.
# Four fixed readings train every candidate. The two identity checks are
# deliberately confounded until an entire unrelated trial is substituted.
TRAIN = (
    (7, 7, 7, True, True, True),
    (7, 7, 7, False, True, True),
    (7, 7, 7, True, False, True),
    (7, 7, 7, True, True, False),
)
PROBES = ((7, 7, 9, True, True, True), (7, 9, 9, True, True, True))


def labels(row):
    """Independent fixture: an auditor compares both records with the request."""
    requested, first, second, witnessed, live, different = row
    return witnessed and live and different and {first, second} == {requested}


def features(row):
    requested, first, second, witnessed, live, different = row
    return first == second, witnessed, live, different, first == requested


def accepts(rule, row):
    values = features(row)
    return all(values[i] for i in rule)


def candidates(rows):
    # Finite positive-clause fragment. No exceptions or label lookup.
    return [rule for n in range(6) for rule in combinations(range(5), n)
            if all(accepts(rule, x) == labels(x) for x in rows)]


def shrink_bits(rows, trial):
    """Worst-case reduction of log2 version space, for unit trial costs."""
    rules = candidates(rows)
    larger = max(sum(accepts(r, trial) == b for r in rules) for b in (True, False))
    return log(len(rules) / larger, 2)


def discriminate(rows, pool):
    return max(pool, key=lambda x: shrink_bits(rows, x))


def learn():
    rows = list(TRAIN)
    choices = list(PROBES)
    while choices:
        trial = discriminate(rows, choices)
        rows.append(trial)
        choices.remove(trial)
    return candidates(rows)


def identify(expected_subject, observed, references):
    """Identify one selected record against independently frozen references.

    An equal title or subject only locates a family. A collision, unknown
    representation or missing observation cannot certify a version.
    """
    if observed is None or observed[0] != expected_subject or not observed[1]:
        return None
    hits = [name for name, record in references.items() if record == observed]
    return hits[0] if len(hits) == 1 else None


def profile(row, interventions):
    """Reassign only the commission. Preserve all predicted responses."""
    return tuple(labels((target, *row[1:])) for target in interventions)


def score(rule, rows):
    # A unary clause length, three bits per literal from the fixed dictionary,
    # and a unary error count followed by fixed-width row indices.
    errors = sum(accepts(rule, x) != labels(x) for x in rows)
    return 2 + 4 * len(rule) + (1 + (len(rows) - 1).bit_length()) * errors


def cross_measure(subject, refs, observations):
    """Same frozen records, two readers. A family match may be ambiguous."""
    for expected, record in observations:
        family = [key for key, ref in refs.items() if ref[0] == record[0]]
        exact = identify(subject, record, refs)
        yield expected, tuple(family), exact


def compare():
    # All methods see the same six answers before any evaluation.
    rows = TRAIN + PROBES
    refs = {'A': ('report', 'signed by A'), 'B': ('report', 'signed by B')}
    for expected, family, exact in cross_measure('report', refs, refs.items()):
        print('reference', expected, 'family', family, 'exact', exact)
    old = (0, 1, 2, 3)
    fitted = candidates(rows)
    # Length-only ablation counts one unit per included literal and ignores errors.
    # Same fixed feature dictionary for all masks. This is a toy score, not MDL.
    masks = [rule for n in range(6) for rule in combinations(range(5), n)]
    short = min(masks, key=lambda r: len(r))
    compressed = min(masks, key=lambda r: score(r, rows))
    print('encoded bits without shared dictionary', score(compressed, rows),
          'consistent', score(fitted[0], rows))
    rules = {'old': old, 'length_only': short, 'encoded': compressed, 'consistent': fitted[0],
             'active_consistent': learn()[0]}
    domains = {'commission': (7, 9), 'parcel': ('red', 'blue', 'green')}
    for name, ids in domains.items():
        tests = list(product(ids, ids, ids, (False, True), (False, True), (False, True)))
        for key, rule in rules.items():
            wrong = sum(accepts(rule, x) != labels(x) for x in tests)
            print(name, key, 'errors', wrong, '/', len(tests), 'literals', len(rule))
    for i in range(5):
        reduced = tuple(j for j in fitted[0] if j != i)
        print('remove', i, 'errors on six', sum(accepts(reduced, x) != labels(x) for x in rows))
    print('bits repeat, first probe, second after first',
          shrink_bits(TRAIN, TRAIN[0]), shrink_bits(TRAIN, PROBES[0]),
          shrink_bits(TRAIN + PROBES[:1], PROBES[1]))
    print('consistent hypotheses after four and six', len(candidates(TRAIN)), len(fitted))
    print('iid sufficient n at epsilon=.1 delta=.05', ceil(log(32 / .05) / .1))


if __name__ == '__main__':
    compare()
