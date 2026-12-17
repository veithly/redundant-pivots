# Redundant Pivots

Find a column order that exposes multiple independent choices of a triangular
pivot at every step of a sparse matrix. Requires Python 3.10+ and no packages.

Pass row supports, not coefficients. Each row lists distinct zero-based indices
of nonzero columns. Separate rows may have identical supports.

```python
from redundant_pivots import peel, verify

rows = [[2], [2], [0, 2], [0, 2], [1, 0], [1, 0]]
cert = peel(3, rows, copies=2)
assert verify(3, rows, cert, copies=2)
assert cert.complete
assert cert.order == (2, 0, 1)
assert cert.witnesses == ((0, 1), (2, 3), (4, 5))
```

A step removes one column with at least `copies` rows supported only on that
column among the columns still present. A complete certificate means that
deleting **any fewer than `copies` rows** leaves full column rank over any
field, provided the specified entries remain nonzero. Pick one surviving
witness per step: these distinct rows form a triangular submatrix in removal
order. No determinant arithmetic is needed.

If the algorithm stalls, `remaining` gives a core in which no column has enough
singleton rows. No choice of earlier steps can eliminate that entire core:
the first removal from it would already require enough singleton witnesses
within it. This proves impossibility for this **peeling criterion only**;
nontriangular rank certificates may still exist. `verify` checks the steps and
the stall, so check `cert.complete` separately.

The search updates each row's remaining degree and XOR of its column indices.
Every entry is read a constant number of times and every row can become a
singleton at most once. Expected time and space are linear in rows, columns
and nonzeros, assuming ordinary machine-width indices and hash-table costs.

Run `python -m unittest -v` and `python -m doctest redundant_pivots.py`. Tests
include all 1,716 multisets of six supports on three columns, each checked at
three redundancy levels against a search over every legal order, and 500
seeded random instances.

MIT license.
