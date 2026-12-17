"""Find and check redundant triangular elimination orders on sparse row supports.

>>> rows = [[2], [2], [0, 2], [0, 2], [1, 0], [1, 0]]
>>> cert = peel(3, rows)
>>> cert.order
(2, 0, 1)
>>> cert.witnesses
((0, 1), (2, 3), (4, 5))
>>> verify(3, rows, cert)
True
>>> peel(2, [[0], [1], [0, 1]]).remaining
(0, 1)
"""
from collections import deque
from dataclasses import dataclass
from typing import Iterable

Rows = Iterable[Iterable[int]]


@dataclass(frozen=True)
class Certificate:
    """Witness row IDs correspond to the order of elimination, not column IDs."""
    order: tuple[int, ...]
    witnesses: tuple[tuple[int, ...], ...]
    remaining: tuple[int, ...]

    @property
    def complete(self) -> bool:
        return not self.remaining


def _normalize(width: int, rows: Rows, copies: int) -> list[tuple[int, ...]]:
    if type(width) is not int or width < 0:
        raise ValueError("width must be a nonnegative integer")
    if type(copies) is not int or copies < 1:
        raise ValueError("copies must be a positive integer")
    result = []
    for row in rows:
        cells = tuple(row)
        if any(type(c) is not int or not 0 <= c < width for c in cells):
            raise ValueError("column index out of range")
        if len(set(cells)) != len(cells):
            raise ValueError("duplicate column index within one row")
        result.append(cells)
    return result


def peel(width: int, rows: Rows, copies: int = 2) -> Certificate:
    """Return a deterministic maximal peel, including a stalled core if necessary."""
    matrix = _normalize(width, rows, copies)
    degree, checksum = [], []
    incident = [[] for _ in range(width)]
    exposed = [[] for _ in range(width)]
    ready: deque[int] = deque()

    def expose(r: int) -> None:
        if degree[r] == 1:
            c = checksum[r]
            exposed[c].append(r)
            if len(exposed[c]) == copies:
                ready.append(c)

    for r, row in enumerate(matrix):
        degree.append(len(row))
        code = 0
        for c in row:
            code ^= c
            incident[c].append(r)
        checksum.append(code)
        expose(r)

    order, witnesses = [], []
    while ready:
        c = ready.popleft()
        order.append(c)
        witnesses.append(tuple(exposed[c][:copies]))
        for r in incident[c]:
            degree[r] -= 1
            checksum[r] ^= c
            expose(r)
    done = set(order)
    core = tuple(c for c in range(width) if c not in done)
    return Certificate(tuple(order), tuple(witnesses), core)


def verify(width: int, rows: Rows, cert: Certificate, copies: int = 2) -> bool:
    """Independently verify every pivot and that the residual core really stalls."""
    matrix = _normalize(width, rows, copies)
    if not isinstance(cert, Certificate):
        return False
    order, witnesses, core = cert.order, cert.witnesses, cert.remaining
    if not all(isinstance(t, tuple) for t in (order, witnesses, core)):
        return False
    if len(order) != len(witnesses):
        return False
    live = set(range(width))
    used = set()
    for c, ids in zip(order, witnesses):
        if type(c) is not int or c not in live:
            return False
        if not isinstance(ids, tuple) or len(ids) != copies:
            return False
        for r in ids:
            if type(r) is not int or not 0 <= r < len(matrix) or r in used:
                return False
            used.add(r)
            if live.intersection(matrix[r]) != {c}:
                return False
        live.remove(c)
    if any(type(c) is not int for c in core):
        return False
    if core != tuple(c for c in range(width) if c in live):
        return False
    counts = {c: 0 for c in live}
    for row in matrix:
        left = live.intersection(row)
        if len(left) == 1:
            c = left.pop()
            counts[c] += 1
            if counts[c] >= copies:
                return False
    return True
