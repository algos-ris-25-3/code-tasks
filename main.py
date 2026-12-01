import random
from fractions import Fraction

ROOTS_PER_SIGN = 5


def validate_bounds(low: int, high: int) -> None:
    for bound in (low, high):
        if not isinstance(bound, int) or isinstance(bound, bool):
            raise Exception("Границы диапазона должны быть целыми числами.")
    if low > high:
        raise Exception("Нижняя граница должна быть не больше верхней.")
    if low == high == 0:
        raise Exception("В диапазоне должен быть хотя бы один ненулевой корень.")


def candidate_roots(low: int, high: int) -> list[int]:
    if high < 0:
        low = max(low, high - ROOTS_PER_SIGN + 1)
    elif low > 0:
        high = min(high, low + ROOTS_PER_SIGN - 1)
    else:
        low = max(low, -ROOTS_PER_SIGN)
        high = min(high, ROOTS_PER_SIGN)

    return [root for root in range(low, high + 1) if root != 0]


def choose_roots(roots: list[int]) -> tuple[int, int]:
    index = random.randrange(len(roots))
    first_root = roots[index]
    nearby_roots = roots[max(0, index - 1) : index + 2]
    second_root = random.choice(nearby_roots)
    return min(first_root, second_root), max(first_root, second_root)


def matrix_parameters(first_root: int, second_root: int) -> dict[str, int]:
    product = first_root * second_root
    upper_diagonal = min(abs(first_root), abs(second_root))
    return {
        "a": first_root + second_root,
        "b": upper_diagonal,
        "c": product // upper_diagonal,
    }


def solution_parameters(first_root: int, second_root: int) -> dict:
    if first_root == second_root:
        return {
            "multiplicity": 2,
            "A": Fraction(1),
            "B": Fraction(1),
        }

    root_difference = first_root - second_root
    first_coefficient = Fraction(first_root, root_difference)
    second_coefficient = Fraction(-second_root, root_difference)
    return {
        "multiplicity": 1,
        "A1": first_coefficient,
        "A2": second_coefficient,
    }


def generate_task(low: int, high: int) -> dict:
    validate_bounds(low, high)
    candidates = candidate_roots(low, high)
    first_root, second_root = choose_roots(candidates)
    matrix = matrix_parameters(first_root, second_root)
    solution = solution_parameters(first_root, second_root)
    return {**matrix, "roots": (first_root, second_root), **solution}


def main() -> None:
    low, high = 10, 30
    task = generate_task(low, high)
    print(f"Диапазон корней [{low}, {high}]")
    first_root, second_root = task["roots"]
    print(f"Диагонали матрицы a = {task['a']}, b = {task['b']}, c = {task['c']}")
    if task["multiplicity"] == 2:
        print(f"Корень {first_root} кратности 2")
        print(f"A = {task['A']}, B = {task['B']}")
    else:
        print(f"Корни: lambda1 = {first_root}, lambda2 = {second_root}")
        print(f"A1 = {task['A1']}, A2 = {task['A2']}")


if __name__ == "__main__":
    main()
