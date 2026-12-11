def build_schedule(jobs: list[tuple[int, int]]):
    """Строит расписание для двух исполнителей по алгоритму Джонсона.

    :param jobs: непустой список пар положительных длительностей двух этапов
    :raises ValueError: если список заданий пуст
    :return: словарь с порядком заданий, интервалами этапов, начальным
        ожиданием, внутренними простоями и временем окончания расписания

    order содержит номера заданий, начиная с 1. В first_stage и second_stage
    хранятся тройки (номер задания, начало, конец) в порядке Джонсона.
    initial_idle и элементы internal_idles задаются парой (начало, конец).
    makespan равен моменту окончания последнего второго этапа.
    """
    if not jobs:
        raise ValueError("Список заданий не может быть пустым.")

    first_group = []
    second_group = []
    for job_number, (first_duration, second_duration) in enumerate(jobs, start=1):
        job = (job_number, first_duration, second_duration)
        if first_duration <= second_duration:
            first_group.append(job)
        else:
            second_group.append(job)

    first_group.sort(key=lambda job: job[1])
    second_group.sort(key=lambda job: job[2], reverse=True)
    ordered_jobs = first_group + second_group

    first_stage = []
    second_stage = []
    internal_idles = []
    first_end = second_end = 0

    for job_number, first_duration, second_duration in ordered_jobs:
        first_start = first_end
        first_end = first_start + first_duration
        second_start = max(first_end, second_end)
        if second_stage and second_start > second_end:
            internal_idles.append((second_end, second_start))
        second_end = second_start + second_duration

        first_stage.append((job_number, first_start, first_end))
        second_stage.append((job_number, second_start, second_end))

    return {
        "order": [job_number for job_number, _, _ in ordered_jobs],
        "first_stage": first_stage,
        "second_stage": second_stage,
        "initial_idle": (0, second_stage[0][1]),
        "internal_idles": internal_idles,
        "makespan": second_end,
    }
