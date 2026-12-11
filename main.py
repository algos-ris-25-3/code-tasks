"""Генератор условий конвейерной задачи по алгоритму Джонсона.

Длительности двух этапов выбираются из включительного диапазона.
Начальное ожидание второго исполнителя не входит в число внутренних простоев.

Без аргументов программа показывает готовый пример. Запуск с параметрами:
python main.py JOB_COUNT MIN_DURATION MAX_DURATION IDLE_COUNT [--seed N]
Флаг --schedule дополнительно выводит проверочное расписание.
"""

import argparse
import sys
from random import Random

from schedule import build_schedule

RANDOM_ATTEMPTS = 32
INTEGER_PARAMETERS = ("job_count", "min_duration", "max_duration", "idle_count")
INTEGER_MESSAGE = "Параметр {name} должен быть целым числом"
UNREACHABLE_MESSAGE = (
    "Невозможно получить {requested} внутренних простоев. "
    "Допустимое число: от 0 до {allowed}"
)
NUMBER_LABEL = "Задание"
STAGE_LABELS = ("Первый этап", "Второй этап")
COLUMN_GAP = "  "

EXAMPLE_JOBS = ((2, 2), (2, 2), (3, 2), (4, 2))
EXAMPLE_CAPTION = "Пример: 4 задания, длительности от 2 до 4, два внутренних простоя."


def _require_integer(name, value):
    """Выбрасывает TypeError для нецелого значения, включая bool."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(INTEGER_MESSAGE.format(name=name))


def parse_integer(name, raw):
    """Переводит значение из командной строки в int.

    Args:
        name: имя параметра для сообщения об ошибке.
        raw: строка из командной строки.

    Returns:
        Целое число.

    Raises:
        TypeError: значение не переводится в целое число.
    """
    try:
        return int(raw)
    except (TypeError, ValueError):
        raise TypeError(INTEGER_MESSAGE.format(name=name)) from None


def validate_inputs(job_count, min_duration, max_duration, idle_count, *, seed=None):
    """Проверяет типы, границы и достижимость числа простоев.

    Args:
        job_count: число заданий n, целое, не меньше 1.
        min_duration: нижняя граница длительности L, целая, не меньше 1.
        max_duration: верхняя граница длительности U, целая, не меньше L.
        idle_count: требуемое число внутренних простоев k, целое, не меньше 0.
        seed: необязательное целое число для воспроизводимости, по умолчанию None.

    Returns:
        None, если запрос корректен.

    Raises:
        TypeError: параметр не является целым числом или является bool.
        ValueError: нарушено правило ввода или запрошенное число простоев недостижимо.
    """
    values = (job_count, min_duration, max_duration, idle_count)
    for name, value in zip(INTEGER_PARAMETERS, values):
        _require_integer(name, value)
    if seed is not None:
        _require_integer("seed", seed)

    if job_count < 1:
        raise ValueError("Параметр job_count должен быть не меньше 1")
    if min_duration < 1:
        raise ValueError("Параметр min_duration должен быть положительным")
    if max_duration < min_duration:
        raise ValueError("Параметр max_duration не может быть меньше min_duration")
    if idle_count < 0:
        raise ValueError("Параметр idle_count не может быть отрицательным")

    allowed_idles = 0 if min_duration == max_duration else job_count - 1
    if idle_count > allowed_idles:
        raise ValueError(
            UNREACHABLE_MESSAGE.format(requested=idle_count, allowed=allowed_idles)
        )


def generate_jobs(
    job_count: int,
    min_duration: int,
    max_duration: int,
    idle_count: int,
    *,
    seed: int | None = None,
) -> list[tuple[int, int]]:
    """Подбирает задания с заданным числом внутренних простоев.

    :param job_count: положительное число заданий
    :param min_duration: нижняя включительная граница длительности
    :param max_duration: верхняя включительная граница длительности
    :param idle_count: число пауз второго исполнителя после начала его работы
    :param seed: начальное значение для воспроизводимой генерации
    :raises TypeError: если тип одного из аргументов неверен
    :raises ValueError: если нарушены границы или число простоев недостижимо
    :raises RuntimeError: если расписание не подтверждает построенный результат
    :return: пары длительностей первого и второго этапов каждого задания
    """
    validate_inputs(job_count, min_duration, max_duration, idle_count, seed=seed)
    rng = Random(seed)

    if min_duration < max_duration:
        for _ in range(RANDOM_ATTEMPTS):
            jobs = [
                (
                    rng.randint(min_duration, max_duration),
                    rng.randint(min_duration, max_duration),
                )
                for _ in range(job_count)
            ]
            if len(build_schedule(jobs)["internal_idles"]) == idle_count:
                return jobs

    if idle_count == 0:
        duration = rng.randint(min_duration, max_duration)
        jobs = [(duration, duration)] * job_count
    else:
        duration = rng.randint(min_duration, max_duration - 1)
        jobs = [(duration, duration)] * (job_count - idle_count)
        jobs.extend(
            (rng.randint(duration + 1, max_duration), duration)
            for _ in range(idle_count)
        )

    rng.shuffle(jobs)
    if len(build_schedule(jobs)["internal_idles"]) != idle_count:
        raise RuntimeError("В построенном расписании неверное число простоев.")
    return jobs


def _column_widths(jobs):
    """Возвращает ширину каждой колонки таблицы по номерам заданий и длительностям."""
    numbers = [str(index) for index in range(1, len(jobs) + 1)]
    first = [str(a) for a, _ in jobs]
    second = [str(b) for _, b in jobs]
    return [max(len(n), len(f), len(s)) for n, f, s in zip(numbers, first, second)]


def _row(label, label_width, values, widths):
    """Собирает строку таблицы из подписи и значений, выровненных по правому краю."""
    cells = (value.rjust(width) for value, width in zip(values, widths))
    return label.ljust(label_width) + COLUMN_GAP + COLUMN_GAP.join(cells)


def render_table(jobs):
    """Возвращает таблицу условия для ручного решения.

    Args:
        jobs: список пар (длительность первого этапа, длительность второго).

    Returns:
        Текст из трёх строк: номера заданий от 1 до n и две строки длительностей.
    """
    label_width = max(len(NUMBER_LABEL), *(len(label) for label in STAGE_LABELS))
    widths = _column_widths(jobs)
    numbers = [str(index) for index in range(1, len(jobs) + 1)]
    first = [str(a) for a, _ in jobs]
    second = [str(b) for _, b in jobs]
    return "\n".join(
        (
            _row(NUMBER_LABEL, label_width, numbers, widths),
            _row(STAGE_LABELS[0], label_width, first, widths),
            _row(STAGE_LABELS[1], label_width, second, widths),
        )
    )


def _render_intervals(title, intervals):
    """Возвращает строки с интервалами одного исполнителя."""
    lines = [title]
    lines += [f"  задание {number}: {start}–{end}" for number, start, end in intervals]
    return lines


def render_schedule(schedule):
    """Возвращает проверочное расписание по результату расчёта.

    Args:
        schedule: словарь с полями order, first_stage, second_stage, initial_idle,
            internal_idles, makespan.

    Returns:
        Текст с порядком Джонсона, интервалами обоих этапов, начальным ожиданием,
        внутренними простоями и временем завершения.
    """
    lines = [
        "Порядок Джонсона: " + ", ".join(str(number) for number in schedule["order"])
    ]
    lines += _render_intervals("Первый исполнитель", schedule["first_stage"])
    lines += _render_intervals("Второй исполнитель", schedule["second_stage"])

    initial_start, initial_end = schedule["initial_idle"]
    lines.append(f"Начальное ожидание: {initial_start}–{initial_end}")
    idles = schedule["internal_idles"]
    if idles:
        lines.append(
            f"Внутренние простои ({len(idles)}): "
            + ", ".join(f"{start}–{end}" for start, end in idles)
        )
    else:
        lines.append("Внутренних простоев нет")
    lines.append(f"Завершение: {schedule['makespan']}")
    return "\n".join(lines)


def build_request(raw_values, raw_seed):
    """Преобразует аргументы командной строки в параметры генератора.

    Args:
        raw_values: число заданий, две границы и число простоев в виде строк.
        raw_seed: строка с seed или None.

    Returns:
        Кортеж (job_count, min_duration, max_duration, idle_count, seed).

    Raises:
        TypeError: значение не переводится в целое число.
    """
    values = [
        parse_integer(name, raw) for name, raw in zip(INTEGER_PARAMETERS, raw_values)
    ]
    seed = None if raw_seed is None else parse_integer("seed", raw_seed)
    return (*values, seed)


def render_example():
    """Возвращает подпись, таблицу и расписание готового примера.

    Returns:
        Текст примера для четырёх заданий с двумя внутренними простоями.
    """
    return "\n".join(
        (
            EXAMPLE_CAPTION,
            render_table(EXAMPLE_JOBS),
            "",
            render_schedule(build_schedule(list(EXAMPLE_JOBS))),
        )
    )


def _build_parser():
    """Возвращает разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="main", description="Генератор условий конвейерной задачи."
    )
    parser.add_argument("job_count", help="число заданий, не меньше 1")
    parser.add_argument("min_duration", help="нижняя граница длительности этапа")
    parser.add_argument("max_duration", help="верхняя граница длительности этапа")
    parser.add_argument(
        "idle_count", help="требуемое число внутренних простоев второго исполнителя"
    )
    parser.add_argument(
        "--seed", default=None, help="seed для воспроизводимости примера"
    )
    parser.add_argument(
        "--schedule", action="store_true", help="показать проверочное расписание"
    )
    return parser


def main(argv=None):
    """Печатает условие по запросу или готовый пример, если аргументов нет.

    Args:
        argv: аргументы командной строки без имени программы или None.

    Returns:
        0, если условие построено или показан пример, 2, если запрос отклонён.
    """
    arguments = sys.argv[1:] if argv is None else list(argv)
    if not arguments:
        print(render_example())
        return 0

    parsed = _build_parser().parse_args(arguments)
    raw_values = (
        parsed.job_count,
        parsed.min_duration,
        parsed.max_duration,
        parsed.idle_count,
    )

    try:
        job_count, min_duration, max_duration, idle_count, seed = build_request(
            raw_values, parsed.seed
        )
        jobs = generate_jobs(
            job_count, min_duration, max_duration, idle_count, seed=seed
        )
    except (TypeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    print(render_table(jobs))
    if parsed.schedule:
        print()
        print(render_schedule(build_schedule(jobs)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
