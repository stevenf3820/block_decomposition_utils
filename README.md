# block_decomposition_utils

Partition a sequence into fixed-size blocks so that bulk range updates can be applied to whole blocks instead of individual elements.

```python
from block_decomposition_utils import block_decomposition

xs = [0, 1, 2, 3, 4, 5, 6, 7, 8]
bd = block_decomposition(xs, 4)

len(bd)              # 3
bd.block_bounds(1)   # (4, 8)
bd[2]                # [8]
list(bd)             # [[0, 1, 2, 3], [4, 5, 6, 7], [8]]

for start, stop in (bd.block_bounds(i) for i in range(len(bd))):
    # apply a bulk update to xs[start:stop]
    pass
```

## Why this exists

Range updates over an array are often cheaper when you touch whole blocks and then patch the two partial blocks at the edges. The bookkeeping is small but easy to get wrong: off-by-one errors in the last block, negative indices, and empty inputs. This library centralises that bookkeeping behind a tiny API.

The trade-off is deliberate: the block size is fixed at construction time and the decomposition is a view over the original sequence, not a copy. That keeps memory flat and makes the bounds arithmetic obvious, but it means callers who want to resize or rebalance blocks must build a new decomposition.

## Edge case to know about

The final block is shorter than `block_size` whenever the sequence length is not a multiple of the block size. `block_bounds` always returns a half-open `[start, stop)` pair, and `stop` is clamped to `len(data)`, so the short block is handled without a special case in caller code. An empty sequence has zero blocks, and `block_bounds` raises `IndexError` for any index outside `[0, len(bd))`.

## API

- `block_decomposition(data, block_size)` — convenience constructor returning a `BlockDecomposition`.
- `BlockDecomposition(data, block_size)` — class with:
  - `.data` — the original sequence.
  - `.block_size` — the fixed block size.
  - `len(bd)` / `bd.block_count()` — number of blocks.
  - `bd.block_bounds(i)` — `(start, stop)` half-open bounds of block `i`.
  - `bd.block(i)` — a new list containing block `i`.
  - `bd.blocks()` / `iter(bd)` — iterate over blocks as lists.
  - `bd[i]` — block `i`, supporting negative indices.

`block_size` must be a positive integer; otherwise `ValueError` or `TypeError` is raised. `data` must support `len()` and indexing.
