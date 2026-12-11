import subprocess
import sys
import unittest
from itertools import pairwise
from pathlib import Path
from unittest.mock import patch

from main import (
    build_request,
    generate_jobs,
    parse_integer,
    render_schedule,
    render_table,
    validate_inputs,
)
from schedule import build_schedule

VALID_REQUESTS = (
    (1, 1, 1, 0),
    (1, 1, 20, 0),
    (2, 1, 2, 1),
    (4, 2, 4, 2),
    (5, 30, 31, 4),
    (6, 3, 3, 0),
)
EXAMPLE_JOBS = [(2, 2), (2, 2), (3, 2), (4, 2)]
EXAMPLE_SCHEDULE = {
    "order": [1, 2, 3, 4],
    "first_stage": [(1, 0, 2), (2, 2, 4), (3, 4, 7), (4, 7, 11)],
    "second_stage": [(1, 2, 4), (2, 4, 6), (3, 7, 9), (4, 11, 13)],
    "initial_idle": (0, 2),
    "internal_idles": [(6, 7), (9, 11)],
    "makespan": 13,
}


class TestRequest(unittest.TestCase):
    """Проверяет параметры генерации и преобразование аргументов."""

    def test_valid_requests(self):
        """Принимает достижимые запросы и целочисленный seed."""
        for request in VALID_REQUESTS:
            for seed in (None, 0, 7, -3):
                with self.subTest(request=request, seed=seed):
                    self.assertIsNone(validate_inputs(*request, seed=seed))

    def test_non_integer_parameters(self):
        """Называет параметр с неверным типом, в том числе bool."""
        for index, name in enumerate(
            ("job_count", "min_duration", "max_duration", "idle_count", "seed")
        ):
            for value in (1.5, True, "7"):
                with self.subTest(parameter=name, value=value):
                    arguments = [4, 2, 4, 2, None]
                    arguments[index] = value
                    with self.assertRaises(TypeError) as raised:
                        validate_inputs(*arguments[:4], seed=arguments[4])
                    self.assertEqual(
                        str(raised.exception),
                        f"Параметр {name} должен быть целым числом",
                    )

    def test_invalid_values(self):
        """Выдаёт отдельное сообщение о каждом нарушении границ."""
        cases = (
            ((0, 1, 3, 0), "Параметр job_count должен быть не меньше 1"),
            ((2, 0, 3, 0), "Параметр min_duration должен быть положительным"),
            ((2, -1, 3, 0), "Параметр min_duration должен быть положительным"),
            ((3, 5, 3, 0), "Параметр max_duration не может быть меньше min_duration"),
            ((4, 2, 4, -1), "Параметр idle_count не может быть отрицательным"),
        )
        for request, message in cases:
            with self.subTest(request=request):
                with self.assertRaises(ValueError) as raised:
                    validate_inputs(*request)
                self.assertEqual(str(raised.exception), message)

    def test_unreachable_idle_count(self):
        """Показывает запрошенное число простоев и достижимый максимум."""
        cases = (
            ((4, 2, 2, 1), 0),
            ((4, 3, 3, 3), 0),
            ((3, 1, 5, 3), 2),
            ((1, 1, 4, 1), 0),
            ((5, 30, 31, 5), 4),
        )
        for request, maximum in cases:
            with self.subTest(request=request):
                with self.assertRaises(ValueError) as raised:
                    validate_inputs(*request)
                self.assertEqual(
                    str(raised.exception),
                    f"Невозможно получить {request[3]} внутренних простоев. "
                    f"Допустимое число: от 0 до {maximum}",
                )

    def test_validation_order(self):
        """Проверяет типы перед значениями, затем достижимость."""
        with self.assertRaisesRegex(TypeError, "Параметр idle_count"):
            validate_inputs(0, 1, 3, 0.5)
        with self.assertRaisesRegex(ValueError, "Параметр job_count"):
            validate_inputs(-5, 2, 2, 4)

    def test_build_request_converts_values(self):
        """Преобразует четыре числа и необязательный seed."""
        for raw, seed, expected in (
            (("4", "2", "4", "2"), None, (4, 2, 4, 2, None)),
            (("1", "30", "31", "0"), None, (1, 30, 31, 0, None)),
            (("3", "1", "5", "2"), None, (3, 1, 5, 2, None)),
            (("4", "2", "4", "2"), "7", (4, 2, 4, 2, 7)),
        ):
            with self.subTest(raw=raw, seed=seed):
                self.assertEqual(build_request(raw, seed), expected)

    def test_parse_integer_reports_parameter(self):
        """Сообщение при неверном аргументе содержит его имя."""
        for name in ("job_count", "min_duration", "max_duration", "idle_count", "seed"):
            for raw in ("abc", "1.5", ""):
                with self.subTest(parameter=name, raw=raw):
                    with self.assertRaises(TypeError) as raised:
                        parse_integer(name, raw)
                    self.assertEqual(
                        str(raised.exception),
                        f"Параметр {name} должен быть целым числом",
                    )


class TestOutput(unittest.TestCase):
    """Проверяет формат условия и проверочного расписания."""

    def test_table_alignment(self):
        """Сохраняет три строки и выравнивает колонки по длине чисел."""
        self.assertEqual(
            render_table(EXAMPLE_JOBS),
            "Задание      1  2  3  4\nПервый этап  2  2  3  4\nВторой этап  2  2  2  2",
        )
        self.assertEqual(
            render_table([(30, 31)]),
            "Задание       1\nПервый этап  30\nВторой этап  31",
        )
        lines = render_table([(30, 1), (1, 31), (7, 7)]).splitlines()
        self.assertEqual(len(lines), 3)
        self.assertEqual(len({len(line) for line in lines}), 1)

    def test_table_keeps_job_numbers(self):
        """Печатает номера всех заданий, включая двузначные."""
        for count in (1, 2, 9, 12):
            with self.subTest(count=count):
                header = render_table([(1, 2)] * count).splitlines()[0].split()
                self.assertEqual(header, ["Задание", *map(str, range(1, count + 1))])

    def test_schedule_output(self):
        """Печатает оба этапа, стартовое ожидание и внутренние простои."""
        text = render_schedule(EXAMPLE_SCHEDULE)
        for line in (
            "Порядок Джонсона: 1, 2, 3, 4",
            "задание 1: 0–2",
            "задание 4: 11–13",
            "Начальное ожидание: 0–2",
            "Внутренние простои (2): 6–7, 9–11",
            "Завершение: 13",
        ):
            self.assertIn(line, text)

    def test_schedule_without_internal_idles(self):
        """Расписание с одной работой сообщает об отсутствии внутренних простоев."""
        text = render_schedule(build_schedule([(3, 3)]))
        self.assertIn("Внутренних простоев нет", text)
        self.assertIn("Завершение: 6", text)


class TestGeneration(unittest.TestCase):
    """Проверяет свойства условий при совместной работе трёх функций."""

    def assert_condition_matches_request(self, jobs, request):
        """Сверяет диапазон, длительности этапов и интервалы простоя."""
        count, lower, upper, idle_count = request
        self.assertEqual(len(jobs), count)
        for first_duration, second_duration in jobs:
            self.assertTrue(lower <= first_duration <= upper)
            self.assertTrue(lower <= second_duration <= upper)

        schedule = build_schedule(jobs)
        first_stage = schedule["first_stage"]
        second_stage = schedule["second_stage"]
        self.assertCountEqual(schedule["order"], range(1, count + 1))
        self.assertEqual([number for number, _, _ in first_stage], schedule["order"])
        self.assertEqual([number for number, _, _ in second_stage], schedule["order"])
        for worker, intervals in enumerate((first_stage, second_stage)):
            for number, start, end in intervals:
                self.assertGreaterEqual(start, 0)
                self.assertEqual(end - start, jobs[number - 1][worker])
            for previous, current in pairwise(intervals):
                self.assertLessEqual(previous[2], current[1])
        for first, second in zip(first_stage, second_stage, strict=True):
            self.assertLessEqual(first[2], second[1])

        gaps = [
            (previous[2], current[1])
            for previous, current in pairwise(second_stage)
            if previous[2] < current[1]
        ]
        self.assertEqual(schedule["internal_idles"], gaps)
        self.assertEqual(len(gaps), idle_count)
        self.assertEqual(schedule["initial_idle"], (0, second_stage[0][1]))
        self.assertEqual(schedule["makespan"], second_stage[-1][2])

    def test_condition_matches_request(self):
        """Получает заданное число простоев на малых и больших длительностях."""
        requests = (*VALID_REQUESTS, (5, 10**18, 10**18 + 5, 3))
        for request in requests:
            for seed in (None, 0, 7, 2026):
                with self.subTest(request=request, seed=seed):
                    jobs = generate_jobs(*request, seed=seed)
                    self.assert_condition_matches_request(jobs, request)

    def test_fixed_seed_repeats_result(self):
        """Повторный вызов с теми же параметрами и seed даёт тот же список."""
        self.assertEqual(
            generate_jobs(6, 2, 9, 2, seed=7), generate_jobs(6, 2, 9, 2, seed=7)
        )

    def test_generation_after_random_search_budget_is_exhausted(self):
        """Гарантированное построение работает при исчерпанном бюджете поиска."""
        with patch("main.RANDOM_ATTEMPTS", 0):
            for request in ((5, 30, 31, 4), (5, 2, 8, 0), (5, 2, 8, 2)):
                with self.subTest(request=request):
                    self.assert_condition_matches_request(
                        generate_jobs(*request, seed=7), request
                    )


class TestCommandLine(unittest.TestCase):
    """Проверяет запуск программы с настоящим генератором и расписанием."""

    def run_program(self, *arguments):
        """Возвращает код выхода, стандартный вывод и сообщения об ошибках."""
        script = Path(__file__).with_name("main.py")
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(script), *arguments],
            capture_output=True,
            encoding="utf-8",
            check=False,
            timeout=10,
        )

    def test_example_without_arguments(self):
        """Показывает готовое условие и расписание с двумя простоями."""
        result = self.run_program()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Пример:", result.stdout)
        self.assertIn(render_table(EXAMPLE_JOBS), result.stdout)
        self.assertIn("Внутренние простои (2): 6–7, 9–11", result.stdout)

    def test_schedule_flag(self):
        """Добавляет расписание только по флагу и сохраняет таблицу при том же seed."""
        arguments = ("4", "2", "4", "2", "--seed", "7")
        table_only = self.run_program(*arguments)
        with_schedule = self.run_program(*arguments, "--schedule")

        self.assertEqual(table_only.returncode, 0, table_only.stderr)
        self.assertEqual(with_schedule.returncode, 0, with_schedule.stderr)
        self.assertEqual(len(table_only.stdout.splitlines()), 3)
        self.assertTrue(with_schedule.stdout.startswith(table_only.stdout))
        self.assertIn("Порядок Джонсона: ", with_schedule.stdout)
        self.assertIn("Внутренние простои (2): ", with_schedule.stdout)

    def test_invalid_requests_use_stderr(self):
        """Ошибочный запрос завершается с кодом 2 и пояснением."""
        cases = (
            (("4", "2", "2", "1"), "Невозможно получить 1 внутренних простоев"),
            (("x", "1", "3", "0"), "Параметр job_count должен быть целым числом"),
            (("3", "1.5", "3", "0"), "Параметр min_duration должен быть целым числом"),
            (("3", "1", "3", "0", "--seed", "abc"), "Параметр seed"),
            (("0", "1", "3", "0"), "Параметр job_count должен быть не меньше 1"),
            (("3", "5", "3", "0"), "Параметр max_duration не может быть меньше"),
            (("4", "2"), "usage:"),
        )
        for arguments, message in cases:
            with self.subTest(arguments=arguments):
                result = self.run_program(*arguments)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
