"""Core implementation of fixed-size block decomposition.

This module provides a simple, dependency-free way to split a sequence
into fixed-size blocks. The main use case is bulk range updates: when you
need to apply an operation to a contiguous range of elements, it is often
cheaper to update whole blocks and then handle the two partial blocks at
the edges individually.

The library deliberately keeps the block size fixed and the block count
small. It does not attempt to adapt the block size to the data, because
that would make the caller's indexing logic harder to reason about.
"""

from __future__ import annotations

from typing import Generic, Iterator, List, Sequence, TypeVar

T = TypeVar("T")


class BlockDecomposition(Generic[T]):
    """Partition a sequence into fixed-size blocks.

    The sequence is stored by reference; the decomposition does not copy
    elements. Blocks are materialised lazily as lists when requested, so
    iterating over a decomposition of a large sequence does not allocate
    the whole block structure up front.

    Parameters
    ----------
    data:
        The sequence to partition. It must support ``len`` and indexing.
    block_size:
        The number of elements per block. Must be a positive integer.

    Raises
    ------
    ValueError:
        If ``block_size`` is not positive.
    TypeError:
        If ``data`` does not support ``len`` and indexing.
    """

    __slots__ = ("_data", "_block_size")

    def __init__(self, data: Sequence[T], block_size: int) -> None:
        if not isinstance(block_size, int) or isinstance(block_size, bool):
            raise TypeError("block_size must be an integer")
        if block_size <= 0:
            raise ValueError("block_size must be positive")
        if not hasattr(data, "__len__") or not hasattr(data, "__getitem__"):
            raise TypeError("data must support len() and indexing")
        self._data = data
        self._block_size = block_size

    @property
    def data(self) -> Sequence[T]:
        """The original sequence being decomposed."""
        return self._data

    @property
    def block_size(self) -> int:
        """The fixed number of elements per block."""
        return self._block_size

    def __len__(self) -> int:
        """Return the number of blocks.

        The final block may be shorter than ``block_size``. An empty
        sequence has zero blocks.
        """
        n = len(self._data)
        if n == 0:
            return 0
        return (n + self._block_size - 1) // self._block_size

    def block_count(self) -> int:
        """Return the number of blocks (same as ``len(self)``)."""
        return len(self)

    def block_bounds(self, index: int) -> tuple[int, int]:
        """Return the half-open ``[start, stop)`` bounds of a block.

        Parameters
        ----------
        index:
            Zero-based block index.

        Raises
        ------
        IndexError:
            If ``index`` is out of range.
        """
        if index < 0 or index >= len(self):
            raise IndexError("block index out of range")
        start = index * self._block_size
        stop = min(start + self._block_size, len(self._data))
        return start, stop

    def block(self, index: int) -> List[T]:
        """Return the elements of a single block as a new list.

        The returned list is a copy; mutating it does not affect the
        underlying data.
        """
        start, stop = self.block_bounds(index)
        return [self._data[i] for i in range(start, stop)]

    def blocks(self) -> Iterator[List[T]]:
        """Iterate over blocks as lists.

        Each block is materialised on demand, so this is safe for large
        sequences as long as the caller does not retain every block.
        """
        n = len(self._data)
        size = self._block_size
        for start in range(0, n, size):
            stop = min(start + size, n)
            yield [self._data[i] for i in range(start, stop)]

    def __iter__(self) -> Iterator[List[T]]:
        return self.blocks()

    def __getitem__(self, index: int) -> List[T]:
        """Return a block by index, supporting negative indices."""
        count = len(self)
        if index < 0:
            index += count
        return self.block(index)

    def __repr__(self) -> str:
        return (
            f"BlockDecomposition(data=<{type(self._data).__name__} "
            f"of length {len(self._data)}>, block_size={self._block_size})"
        )


def block_decomposition(data: Sequence[T], block_size: int) -> BlockDecomposition[T]:
    """Convenience constructor for :class:`BlockDecomposition`.

    This exists so callers can write ``block_decomposition(xs, 8)`` without
    importing the class name, which reads better at call sites where the
    type is not otherwise mentioned.
    """
    return BlockDecomposition(data, block_size)
