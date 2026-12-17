import itertools as it
import unittest
from dataclasses import replace
from functools import lru_cache
from random import Random

from redundant_pivots import Certificate, peel, verify


def terminal_cores(width, rows, copies):
    """Try every legal pivot choice. Deliberately no degree or XOR cache."""
    @lru_cache(None)
    def rec(live):
        choices = [c for c in live
                   if sum(live.intersection(row) == {c} for row in rows) >= copies]
        if choices:
            return set().union(*(rec(live - {c}) for c in choices))
        return {tuple(sorted(live))}
    return rec(frozenset(range(width)))


class PivotTests(unittest.TestCase):
    def test_chain(self):
        rows = [[2], [2], [0, 2], [0, 2], [1, 0], [1, 0]]
        c = peel(3, rows)
        self.assertTrue(c.complete and verify(3, rows, c))
        self.assertEqual(c.order, (2, 0, 1))
        self.assertEqual(c.witnesses, ((0, 1), (2, 3), (4, 5)))

    def test_partial(self):
        rows = [[], [0], [0], [1, 2], [1, 2], [2]]
        c = peel(3, rows)
        self.assertEqual(c.remaining, (1, 2))
        self.assertTrue(verify(3, rows, c))
        self.assertFalse(c.complete)

    def test_empty(self):
        self.assertEqual(peel(0, []), Certificate((), (), ()))
        self.assertTrue(verify(0, [[], []], peel(0, [[], []])))
        self.assertEqual(peel(2, []).remaining, (0, 1))

    def test_invalid(self):
        for args in ((-1, [], 2), (1, [], False), (1, [[1]], 1), (1, [[0, 0]], 2),
                     (2, [[True]], 1), (2, [[]], 0), (0, [[0]], 2)):
            with self.assertRaises(ValueError):
                peel(*args)

    def test_reject_tampering(self):
        rows = [[0], [0], [0, 1], [0, 1]]
        c = peel(2, rows)
        for bad in (replace(c, order=(1, 0)), replace(c, remaining=(1,)),
                    replace(c, witnesses=((0, 0), (2, 3))),
                    replace(c, witnesses=((0, 1), (2, 9))),
                    replace(c, order=(False, 1)), Certificate((), (), (0, 1))):
            self.assertFalse(verify(2, rows, bad))

    def test_exhaustive(self):
        supports = [tuple(j for j in range(3) if m >> j & 1) for m in range(8)]
        for rows in it.combinations_with_replacement(supports, 6):
            for copies in (1, 2, 3):
                cert = peel(3, rows, copies)
                self.assertTrue(verify(3, rows, cert, copies))
                self.assertEqual(terminal_cores(3, rows, copies), {cert.remaining})

    def test_random(self):
        rng = Random(613)
        for _ in range(500):
            w = rng.randrange(9)
            rows = [rng.sample(range(w), rng.randrange(w + 1))
                    for _ in range(rng.randrange(18))]
            copies = rng.randrange(1, 5)
            cert = peel(w, (iter(row) for row in rows), copies)
            self.assertTrue(verify(w, rows, cert, copies))
            self.assertEqual(terminal_cores(w, rows, copies), {cert.remaining})


if __name__ == "__main__":
    unittest.main()
