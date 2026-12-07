import unittest

from block_decomposition_utils import BlockDecomposition, block_decomposition


class TestBlockDecomposition(unittest.TestCase):
    def test_empty_sequence_has_no_blocks(self):
        bd = BlockDecomposition([], 4)
        self.assertEqual(len(bd), 0)
        self.assertEqual(list(bd), [])

    def test_exact_division(self):
        bd = BlockDecomposition([1, 2, 3, 4], 2)
        self.assertEqual(len(bd), 2)
        self.assertEqual(list(bd), [[1, 2], [3, 4]])

    def test_remainder_block_is_short(self):
        bd = BlockDecomposition([1, 2, 3, 4, 5], 2)
        self.assertEqual(len(bd), 3)
        self.assertEqual(list(bd), [[1, 2], [3, 4], [5]])

    def test_single_block_when_block_size_exceeds_length(self):
        bd = BlockDecomposition([1, 2, 3], 10)
        self.assertEqual(len(bd), 1)
        self.assertEqual(list(bd), [[1, 2, 3]])

    def test_block_size_one(self):
        bd = BlockDecomposition([1, 2, 3], 1)
        self.assertEqual(len(bd), 3)
        self.assertEqual(list(bd), [[1], [2], [3]])

    def test_block_bounds(self):
        bd = BlockDecomposition([0, 1, 2, 3, 4], 2)
        self.assertEqual(bd.block_bounds(0), (0, 2))
        self.assertEqual(bd.block_bounds(1), (2, 4))
        self.assertEqual(bd.block_bounds(2), (4, 5))

    def test_block_bounds_out_of_range(self):
        bd = BlockDecomposition([1, 2, 3], 2)
        with self.assertRaises(IndexError):
            bd.block_bounds(-1)
        with self.assertRaises(IndexError):
            bd.block_bounds(2)

    def test_block_returns_copy(self):
        data = [1, 2, 3, 4]
        bd = BlockDecomposition(data, 2)
        block = bd.block(0)
        block[0] = 99
        self.assertEqual(data, [1, 2, 3, 4])

    def test_getitem_negative_index(self):
        bd = BlockDecomposition([1, 2, 3, 4, 5], 2)
        self.assertEqual(bd[-1], [5])
        self.assertEqual(bd[-2], [3, 4])

    def test_getitem_out_of_range(self):
        bd = BlockDecomposition([1, 2, 3], 2)
        with self.assertRaises(IndexError):
            _ = bd[5]

    def test_properties(self):
        data = [1, 2, 3]
        bd = BlockDecomposition(data, 2)
        self.assertIs(bd.data, data)
        self.assertEqual(bd.block_size, 2)

    def test_invalid_block_size(self):
        with self.assertRaises(ValueError):
            BlockDecomposition([1, 2, 3], 0)
        with self.assertRaises(ValueError):
            BlockDecomposition([1, 2, 3], -1)

    def test_non_integer_block_size(self):
        with self.assertRaises(TypeError):
            BlockDecomposition([1, 2, 3], 1.5)
        with self.assertRaises(TypeError):
            BlockDecomposition([1, 2, 3], True)

    def test_data_without_len_or_getitem(self):
        with self.assertRaises(TypeError):
            BlockDecomposition(42, 2)

    def test_convenience_function(self):
        bd = block_decomposition([1, 2, 3], 2)
        self.assertIsInstance(bd, BlockDecomposition)
        self.assertEqual(list(bd), [[1, 2], [3]])

    def test_repr_mentions_type_and_size(self):
        bd = BlockDecomposition([1, 2, 3], 2)
        text = repr(bd)
        self.assertIn("list", text)
        self.assertIn("block_size=2", text)


if __name__ == "__main__":
    unittest.main()
