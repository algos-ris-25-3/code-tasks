import unittest

from schedule import build_schedule


class TestBuildSchedule(unittest.TestCase):
    """Проверяет порядок выполнения, интервалы и простои исполнителей."""

    def test_equal_durations_and_initial_idle(self):
        """Равные длительности сохраняют входной порядок и дают стартовое ожидание."""
        result = build_schedule([(3, 3), (3, 3)])

        self.assertEqual(result["order"], [1, 2])
        self.assertEqual(result["initial_idle"], (0, 3))
        self.assertEqual(result["internal_idles"], [])
        self.assertEqual(result["makespan"], 9)
        self.assertEqual(result["first_stage"], [(1, 0, 3), (2, 3, 6)])
        self.assertEqual(result["second_stage"], [(1, 3, 6), (2, 6, 9)])

    def test_job_waits_while_second_worker_is_busy(self):
        """Готовая деталь ждёт занятого исполнителя без простоя исполнителя."""
        result = build_schedule([(2, 4), (2, 2)])

        self.assertEqual(result["internal_idles"], [])
        self.assertEqual(result["makespan"], 8)

    def test_no_idle_when_moments_match(self):
        """Деталь готова ровно к освобождению второго исполнителя."""
        result = build_schedule([(2, 2), (2, 3)])

        self.assertEqual(result["second_stage"], [(1, 2, 4), (2, 4, 7)])
        self.assertEqual(result["internal_idles"], [])

    def test_multiple_internal_idles(self):
        """Считает каждую внутреннюю паузу отдельно от стартового ожидания."""
        result = build_schedule([(2, 2), (2, 2), (3, 2), (4, 2)])

        self.assertEqual(result["order"], [1, 2, 3, 4])
        self.assertEqual(result["initial_idle"], (0, 2))
        self.assertEqual(result["internal_idles"], [(6, 7), (9, 11)])
        self.assertEqual(result["makespan"], 13)
        self.assertEqual(
            result["second_stage"], [(1, 2, 4), (2, 4, 6), (3, 7, 9), (4, 11, 13)]
        )

    def test_johnson_sorts_both_groups(self):
        """Сортирует первую группу по первому этапу, вторую по второму этапу."""
        result = build_schedule([(4, 1), (3, 6), (1, 4), (5, 2)])

        self.assertEqual(result["order"], [3, 2, 4, 1])

    def test_assignment_variant_four(self):
        """Воспроизводит расписание варианта 4 с двумя внутренними простоями."""
        jobs = [(4, 6), (6, 2), (5, 1), (8, 4), (3, 5), (10, 11), (14, 14)]
        result = build_schedule(jobs)

        self.assertEqual(result["order"], [5, 1, 6, 7, 4, 2, 3])
        self.assertEqual(result["initial_idle"], (0, 3))
        self.assertEqual(result["internal_idles"], [(14, 17), (28, 31)])
        self.assertEqual(result["makespan"], 52)

    def test_empty_jobs(self):
        """Пустой список заданий вызывает ValueError."""
        with self.assertRaisesRegex(ValueError, "не может быть пустым"):
            build_schedule([])


if __name__ == "__main__":
    unittest.main()
