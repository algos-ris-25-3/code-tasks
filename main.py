"""Построение минимального остовного дерева."""


def validate_graph(vertex_count: int, edges: list[tuple[int, int, int]]) -> None:
    """Проверяет формат входных данных простого неориентированного графа.

    :param vertex_count: положительное число вершин графа
    :param edges: список рёбер в виде (u, v, вес)
    :raises TypeError: если входные данные имеют неверный тип
    :raises ValueError: если вершины или рёбра заданы неверно
    """
    pass


def mst_kruskal(
    vertex_count: int, edges: list[tuple[int, int, int]]
) -> list[tuple[int, int, int]]:
    """Строит минимальное остовное дерево алгоритмом Краскала.

    :param vertex_count: положительное число вершин графа
    :param edges: рёбра простого неориентированного графа в виде (u, v, вес)
    :return: рёбра минимального остовного дерева в произвольном порядке
    :raises TypeError: если входные данные имеют неверный тип
    :raises ValueError: если граф задан неверно или несвязен
    """
    pass


def mst_prim(
    vertex_count: int, edges: list[tuple[int, int, int]]
) -> list[tuple[int, int, int]]:
    """Строит минимальное остовное дерево алгоритмом Прима.

    :param vertex_count: положительное число вершин графа
    :param edges: рёбра простого неориентированного графа в виде (u, v, вес)
    :return: рёбра минимального остовного дерева в произвольном порядке
    :raises TypeError: если входные данные имеют неверный тип
    :raises ValueError: если граф задан неверно или несвязен
    """
    pass


def mst_boruvka(
    vertex_count: int, edges: list[tuple[int, int, int]]
) -> list[tuple[int, int, int]]:
    """Строит минимальное остовное дерево методом Борувки.

    :param vertex_count: положительное число вершин графа
    :param edges: рёбра простого неориентированного графа в виде (u, v, вес)
    :return: рёбра минимального остовного дерева в произвольном порядке
    :raises TypeError: если входные данные имеют неверный тип
    :raises ValueError: если граф задан неверно или несвязен
    """
    pass
