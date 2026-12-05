"""Построение минимального остовного дерева."""

from heapq import heapify, heappop, heappush


class DisjointSet:
    """Хранит компоненты вершин с номерами от 0 до vertex_count - 1."""

    def __init__(self, vertex_count: int) -> None:
        """Помещает каждую вершину в отдельную компоненту."""
        self._parents = list(range(vertex_count))
        self._sizes = [1] * vertex_count

    def find(self, vertex: int) -> int:
        """Возвращает представителя компоненты вершины и сжимает путь к нему."""
        while vertex != self._parents[vertex]:
            parent = self._parents[vertex]
            self._parents[vertex] = self._parents[parent]
            vertex = self._parents[vertex]
        return vertex

    def union(self, u: int, v: int) -> bool:
        """Объединяет компоненты вершин и возвращает True, если они были разными."""
        root_u = self.find(u)
        root_v = self.find(v)
        if root_u == root_v:
            return False

        if self._sizes[root_u] < self._sizes[root_v]:
            root_u, root_v = root_v, root_u
        self._parents[root_v] = root_u
        self._sizes[root_u] += self._sizes[root_v]
        return True


def _validate_edge(edge: object, vertex_count: int) -> tuple[int, int]:
    """Проверяет ребро и возвращает пару его концов в порядке возрастания.

    :param edge: ребро в виде кортежа (u, v, вес)
    :param vertex_count: число вершин графа
    :return: упорядоченная пара номеров вершин
    :raises TypeError: если ребро, номера вершин или вес имеют неверный тип
    :raises ValueError: если длина кортежа неверна, вершины вне диапазона или есть петля
    """
    if not isinstance(edge, tuple):
        raise TypeError("Ребро должно быть кортежем из трёх элементов")
    if len(edge) != 3:
        raise ValueError("Ребро должно состоять из трёх элементов")
    u, v, weight = edge
    if isinstance(u, bool) or not isinstance(u, int):
        raise TypeError("Номер вершины должен быть целым числом")
    if isinstance(v, bool) or not isinstance(v, int):
        raise TypeError("Номер вершины должен быть целым числом")
    if isinstance(weight, bool) or not isinstance(weight, int):
        raise TypeError("Вес ребра должен быть целым числом")
    if not (0 <= u < vertex_count and 0 <= v < vertex_count):
        raise ValueError("Номер вершины выходит за пределы диапазона")
    if u == v:
        raise ValueError("Петля недопустима")
    return (u, v) if u < v else (v, u)


def validate_graph(vertex_count: int, edges: list[tuple[int, int, int]]) -> None:
    """Проверяет формат входных данных простого неориентированного графа.

    :param vertex_count: положительное число вершин графа
    :param edges: список рёбер в виде (u, v, вес)
    :raises TypeError: если входные данные имеют неверный тип
    :raises ValueError: если вершины или рёбра заданы неверно
    """
    if isinstance(vertex_count, bool) or not isinstance(vertex_count, int):
        raise TypeError("Число вершин должно быть целым числом")
    if vertex_count < 1:
        raise ValueError("Число вершин должно быть положительным")
    if not isinstance(edges, list):
        raise TypeError("Рёбра должны быть переданы списком")
    used_pairs: set[tuple[int, int]] = set()
    for edge in edges:
        pair = _validate_edge(edge, vertex_count)
        if pair in used_pairs:
            raise ValueError("Пара вершин повторяется")
        used_pairs.add(pair)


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
    validate_graph(vertex_count, edges)
    components = DisjointSet(vertex_count)
    tree_edges: list[tuple[int, int, int]] = []
    for u, v, weight in sorted(edges, key=lambda edge: edge[2]):
        if components.union(u, v):
            tree_edges.append((u, v, weight))
            if len(tree_edges) == vertex_count - 1:
                break
    if len(tree_edges) != vertex_count - 1:
        raise ValueError("Граф несвязен: остовное дерево построить нельзя.")
    return tree_edges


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
    validate_graph(vertex_count, edges)
    if vertex_count == 1:
        return []

    adjacency: list[list[tuple[int, int]]] = [[] for _ in range(vertex_count)]
    for u, v, weight in edges:
        adjacency[u].append((weight, v))
        adjacency[v].append((weight, u))

    visited = [False] * vertex_count
    visited[0] = True
    candidates = [(weight, 0, neighbor) for weight, neighbor in adjacency[0]]
    heapify(candidates)
    tree_edges: list[tuple[int, int, int]] = []
    target_edge_count = vertex_count - 1

    while candidates and len(tree_edges) < target_edge_count:
        weight, u, v = heappop(candidates)
        if visited[v]:
            continue

        visited[v] = True
        tree_edges.append((u, v, weight))
        for next_weight, neighbor in adjacency[v]:
            if not visited[neighbor]:
                heappush(candidates, (next_weight, v, neighbor))

    if len(tree_edges) != target_edge_count:
        raise ValueError("Граф несвязен: остовное дерево построить нельзя.")
    return tree_edges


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
    validate_graph(vertex_count, edges)
    components = DisjointSet(vertex_count)
    tree_edges: list[tuple[int, int, int]] = []
    target_edge_count = vertex_count - 1

    while len(tree_edges) < target_edge_count:
        cheapest_edges: dict[int, tuple[int, int, int]] = {}
        for edge in edges:
            u, v, weight = edge
            root_u = components.find(u)
            root_v = components.find(v)
            if root_u == root_v:
                continue

            for root in (root_u, root_v):
                current_edge = cheapest_edges.get(root)
                if current_edge is None or weight < current_edge[2]:
                    cheapest_edges[root] = edge

        edge_count_before_round = len(tree_edges)
        for edge in cheapest_edges.values():
            u, v, _ = edge
            if components.union(u, v):
                tree_edges.append(edge)

        if len(tree_edges) == edge_count_before_round:
            raise ValueError("Граф несвязный: остовное дерево не существует.")

    return tree_edges


def main() -> None:
    """Показывает работу трёх алгоритмов на одном графе."""
    vertex_count = 4
    edges = [(0, 1, 1), (2, 3, 1), (1, 2, 2), (0, 2, 3), (0, 3, 4)]
    algorithms = (
        ("Краскал", mst_kruskal),
        ("Прим", mst_prim),
        ("Борувка", mst_boruvka),
    )

    print(f"Число вершин: {vertex_count}")
    print(f"Рёбра графа (начало, конец, вес): {edges}")

    for name, algorithm in algorithms:
        tree_edges = algorithm(vertex_count, edges)
        if tree_edges is None:
            print(f"{name}: алгоритм ещё не реализован.")
            continue

        total_weight = sum(weight for _, _, weight in tree_edges)
        print(f"{name}: рёбра {tree_edges}; суммарный вес {total_weight}.")


if __name__ == "__main__":
    main()
