from random import Random

RANDOM_ATTEMPTS = 32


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
