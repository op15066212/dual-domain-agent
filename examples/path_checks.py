"""Finite checks for compatible observations and future actions. No I/O."""
from itertools import product


def compatible(views):
    """Each view lists allowed assignments on its own keys. Preserve all witnesses."""
    answers = [{}]
    for view in views:
        answers = [a | b for a, b in product(answers, view)
                   if all(k not in a or a[k] == v for k, v in b.items())]
    return answers


def distinguish(labels, edges):
    """Return first distinguishing depth per ordered pair in a closed finite graph.

    Edges are triples (source, observable action, target). A missing action
    means unavailable, not 'unobserved'. Unknown graphs must not be supplied.
    """
    moves = {s: set() for s in labels}
    for source, action, target in edges:
        if target not in labels:
            raise ValueError('unobserved target')
        moves[source].add((action, target))
    depth = {(s, t): 0 for s, t in product(labels, repeat=2) if labels[s] != labels[t]}

    def matches(s, t):
        return all(any(a == b and (u, v) not in depth for b, v in moves[t])
                   for a, u in moves[s])

    step = 1
    while True:
        removed = {(s, t): step for s, t in product(labels, repeat=2)
                   if (s, t) not in depth and not (matches(s, t) and matches(t, s))}
        if not removed:
            return depth
        depth.update(removed)
        step += 1
