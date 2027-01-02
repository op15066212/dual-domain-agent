"""Independent forward checks for the two finite experiments in orbit-cases.md."""


def walk(start, steps):
    points = [start]
    word = ''
    for _ in range(steps):
        n = points[-1]
        word += 'O' if n % 2 else 'E'
        points.append((3*n+1)//2 if n % 2 else n//2)
    return points, word


def cell(y):
    level, d = 0, 1
    while d <= 2*y:
        level += 1
        d += (d+1)//2
    return level, int(6*y*y >= d*d)


def reset(y):
    # Compute the survivor directly, independently of the layer calculation.
    winner = 0
    for size in range(2, y+1):
        winner = (winner+3) % size
    return int(3*winner < y)


def observe(start):
    points, prefix = walk(start, 4)
    if prefix != 'OOEE':
        raise ValueError('expected OOEE')
    ends = (start, points[3], points[4])
    record = tuple(map(cell, ends)), tuple(map(reset, ends[1:]))
    return ends, record, walk(ends[-1], 3)[1]


def futures():
    return [observe(2211+16*i) for i in range(8)]


def histories():
    # 2^18 * target = 3^12 * start + a strictly positive offset.
    limit = (246260 * 2**18 - 1) // 3**12
    for start in range(1, limit+1):
        points, word = walk(start, 18)
        if points[-1] == 246260 and word.count('O') == 12:
            yield points, word


if __name__ == '__main__':
    for ends, record, future in futures():
        print(ends, record, future)
    for points, word in histories():
        print(points[0], word, points[-1], min(points[1:]), min(points[1:]) > points[0])
