import unittest
from fractions import Fraction
from random import Random
from unittest.mock import patch

from main import candidate_roots, generate_task, solution_parameters


class TestGenerateTask(unittest.TestCase):
    def test_invalid_bounds(self):
        cases = ((3, 2), (0, 0), (True, 2), (1, False), (1.0, 2), (1, "2"))
        for bounds in cases:
            with self.subTest(bounds=bounds):
                with self.assertRaises(Exception) as caught:
                    generate_task(*bounds)
                self.assertIs(type(caught.exception), Exception)

    def test_candidate_roots(self):
        self.assertEqual(candidate_roots(13, 19), [13, 14, 15, 16, 17])
        self.assertEqual(candidate_roots(-19, -13), [-17, -16, -15, -14, -13])
        self.assertEqual(candidate_roots(-2, 3), [-2, -1, 1, 2, 3])

    def test_invariants_on_different_ranges(self):
        ranges = ((-19, -13), (-4, 7), (0, 1), (13, 19))
        with patch("main.random", Random(7)):
            for low, high in ranges:
                with self.subTest(low=low, high=high):
                    task = generate_task(low, high)
                    first_root, second_root = task["roots"]
                    a, b, c = task["a"], task["b"], task["c"]
                    for value in (first_root, second_root, a, b, c):
                        self.assertIs(type(value), int)
                    self.assertTrue(low <= first_root <= second_root <= high)
                    self.assertNotEqual(b * c, 0)
                    self.assertEqual(a, first_root + second_root)
                    self.assertEqual(b * c, first_root * second_root)

    def test_single_nonzero_root(self):
        self.assertEqual(
            generate_task(0, 1),
            {
                "a": 2,
                "b": 1,
                "c": 1,
                "roots": (1, 1),
                "multiplicity": 2,
                "A": Fraction(1),
                "B": Fraction(1),
            },
        )

    def test_distinct_roots_above_nine(self):
        with (
            patch("main.random.randrange", return_value=0),
            patch("main.random.choice", side_effect=max),
        ):
            task = generate_task(13, 19)

        self.assertEqual(
            task,
            {
                "a": 27,
                "b": 13,
                "c": 14,
                "roots": (13, 14),
                "multiplicity": 1,
                "A1": Fraction(-13),
                "A2": Fraction(14),
            },
        )

        determinants = (27, 27**2 - 13 * 14, 27**3 - 2 * 27 * 13 * 14)
        for n, expected in enumerate(determinants, start=1):
            with self.subTest(n=n):
                determinant = task["A1"] * 13**n + task["A2"] * 14**n
                self.assertEqual(determinant, expected)

    def test_repeated_root_formula(self):
        task = generate_task(-2, -2)
        for n, expected in enumerate((-4, 12, -32), start=1):
            with self.subTest(n=n):
                determinant = (task["A"] * n + task["B"]) * (-2) ** n
                self.assertEqual(determinant, expected)

    def test_fractional_coefficients(self):
        self.assertEqual(
            solution_parameters(-1, 1),
            {"multiplicity": 1, "A1": Fraction(1, 2), "A2": Fraction(1, 2)},
        )


if __name__ == "__main__":
    unittest.main()
