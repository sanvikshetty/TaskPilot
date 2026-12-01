import unittest

from week2.dsa.algorithms import (
    binary_search, bubble_sort, climbing_stairs, coin_change, factorial,
    fibonacci, is_palindrome, linear_search, longest_increasing_subsequence,
    merge_sort,
)


class AlgorithmTests(unittest.TestCase):
    def test_searching(self):
        self.assertEqual(linear_search([4, 8, 2], 8), 1)
        self.assertEqual(linear_search([4, 8, 2], 9), -1)
        self.assertEqual(binary_search([1, 3, 5, 7], 5), 2)
        self.assertEqual(binary_search([1, 3, 5, 7], 2), -1)

    def test_sorting(self):
        values = [5, 1, 4, 2]
        self.assertEqual(bubble_sort(values), [1, 2, 4, 5])
        self.assertEqual(merge_sort(values), [1, 2, 4, 5])
        self.assertEqual(values, [5, 1, 4, 2])

    def test_recursion_and_dynamic_programming(self):
        self.assertEqual(factorial(5), 120)
        self.assertEqual(fibonacci(7), 13)
        self.assertEqual(climbing_stairs(4), 5)
        self.assertEqual(coin_change([1, 2, 5], 11), 3)
        self.assertEqual(coin_change([2], 3), -1)
        self.assertEqual(longest_increasing_subsequence([10, 9, 2, 5, 3, 7, 101, 18]), 4)

    def test_edge_cases(self):
        with self.assertRaises(ValueError):
            factorial(-1)
        with self.assertRaises(ValueError):
            fibonacci(-1)
        with self.assertRaises(ValueError):
            climbing_stairs(-1)
        with self.assertRaises(ValueError):
            coin_change([0, 1], 4)
        self.assertEqual(longest_increasing_subsequence([]), 0)
        self.assertTrue(is_palindrome("A man, a plan, a canal: Panama"))
        self.assertFalse(is_palindrome("library"))
