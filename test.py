"""Общие проверки алгоритмов поиска минимального остовного дерева."""

import unittest

from main import mst_boruvka, mst_kruskal, mst_prim


class TestMST(unittest.TestCase):
    """Проверяет результат и обработку ошибок для всех трёх алгоритмов."""

    algorithms = (mst_kruskal, mst_prim, mst_boruvka)

    def assert_minimum_tree(self, vertex_count, edges, expected_weight):
        """Сверяет дерево с исходным графом и известным минимальным весом."""
        input_edges = {(min(u, v), max(u, v), weight) for u, v, weight in edges}
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(vertex_count, edges.copy())
                self.assertIsInstance(result, list)
                self.assertEqual(len(result), vertex_count - 1)
                adjacency = [set() for _ in range(vertex_count)]
                total_weight = 0

                for edge in result:
                    self.assertIsInstance(edge, tuple)
                    self.assertEqual(len(edge), 3)
                    u, v, weight = edge
                    self.assertIn((min(u, v), max(u, v), weight), input_edges)
                    adjacency[u].add(v)
                    adjacency[v].add(u)
                    total_weight += weight

                visited = {0}
                pending = [0]
                while pending:
                    vertex = pending.pop()
                    for neighbor in adjacency[vertex] - visited:
                        visited.add(neighbor)
                        pending.append(neighbor)

                self.assertEqual(len(visited), vertex_count)
                self.assertEqual(total_weight, expected_weight)

    def assert_rejects_graph(self, vertex_count, edges, error):
        """Сверяет тип исключения у всех трёх алгоритмов."""
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                with self.assertRaises(error):
                    algorithm(vertex_count, edges)

    def test_one_vertex(self):
        """У графа из одной вершины пустое дерево веса ноль."""
        self.assert_minimum_tree(1, [], 0)

    def test_two_vertices(self):
        """Единственное ребро входит в дерево, даже если его концы переставлены."""
        self.assert_minimum_tree(2, [(1, 0, 5)], 5)

    def test_triangle_ones(self):
        """В треугольнике с одинаковыми весами подходят любые два ребра."""
        self.assert_minimum_tree(3, [(0, 1, 1), (1, 2, 1), (0, 2, 1)], 2)

    def test_triangle_negative(self):
        """В оптимальное дерево могут входить рёбра с отрицательным и нулевым весом."""
        self.assert_minimum_tree(3, [(0, 1, -3), (1, 2, 0), (0, 2, 2)], -3)

    def test_graph_weight_4(self):
        """Две пары вершин соединяются перемычкой, минимальный вес равен четырём."""
        edges = [(0, 1, 1), (2, 3, 1), (1, 2, 2), (0, 2, 3), (0, 3, 4)]
        self.assert_minimum_tree(4, edges, 4)

    def test_disconnected(self):
        """Отклоняет граф с изолированной вершиной и граф из двух отдельных пар."""
        for vertex_count, edges in ((3, [(0, 1, 1)]), (4, [(0, 1, 1), (2, 3, 1)])):
            with self.subTest(vertex_count=vertex_count):
                self.assert_rejects_graph(vertex_count, edges, ValueError)

    def test_zero_vertices(self):
        """Отклоняет граф без вершин."""
        self.assert_rejects_graph(0, [], ValueError)

    def test_invalid_type(self):
        """Отклоняет дробное число вершин."""
        self.assert_rejects_graph(2.5, [], TypeError)

    def test_bool_vertex(self):
        """Отклоняет логическое значение вместо числа вершин."""
        self.assert_rejects_graph(True, [], TypeError)

    def test_invalid_edge_format(self):
        """Отклоняет неверный контейнер, длину ребра и неверные типы его чисел."""
        cases = (
            ((), TypeError),
            ([[0, 1, 0]], TypeError),
            ([(0, 1)], ValueError),
            ([(False, 1, 0)], TypeError),
            ([(0, 1, 0.5)], TypeError),
            ([(0, 1, True)], TypeError),
        )
        for edges, error in cases:
            with self.subTest(edges=edges):
                self.assert_rejects_graph(2, edges, error)

    def test_invalid_edge_endpoints(self):
        """Отклоняет неверные номера вершин, петлю и повторы пары концов."""
        cases = (
            [(-1, 1, 0)],
            [(0, 2, 0)],
            [(0, 0, 0)],
            [(0, 1, 1), (0, 1, 2)],
            [(0, 1, 1), (1, 0, 2)],
        )
        for edges in cases:
            with self.subTest(edges=edges):
                self.assert_rejects_graph(2, edges, ValueError)

    def test_input_not_changed(self):
        """Проверяет, что алгоритм не меняет рёбра и их исходный порядок."""
        expected = [(0, 2, 5), (1, 2, 1), (0, 1, 3)]
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                edges = expected.copy()
                algorithm(3, edges)
                self.assertEqual(edges, expected)


if __name__ == "__main__":
    unittest.main()
