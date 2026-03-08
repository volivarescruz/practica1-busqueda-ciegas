"""
Problema B: Problema de las Jarras
Estado: (cantidad_jarra1, cantidad_jarra2)
Acciones: llenar, vaciar, verter de una a otra.
"""

from algorithms.search import dfs, bfs, SearchResult


def jug_neighbors(cap1: int, cap2: int, state: tuple[int, int]) -> list[tuple[int, int]]:
    """Genera todos los estados posibles desde el estado actual."""
    a, b = state
    moves = []

    # Llenar jarra 1
    if a < cap1:
        moves.append((cap1, b))
    # Llenar jarra 2
    if b < cap2:
        moves.append((a, cap2))
    # Vaciar jarra 1
    if a > 0:
        moves.append((0, b))
    # Vaciar jarra 2
    if b > 0:
        moves.append((a, 0))
    # Verter jarra 1 → jarra 2
    if a > 0 and b < cap2:
        pour = min(a, cap2 - b)
        moves.append((a - pour, b + pour))
    # Verter jarra 2 → jarra 1
    if b > 0 and a < cap1:
        pour = min(b, cap1 - a)
        moves.append((a + pour, b - pour))

    return moves


def solve_jugs_dfs(cap1: int, cap2: int, target: int) -> SearchResult:
    return dfs(
        initial_state=(0, 0),
        goal_test=lambda s: target in s,
        get_neighbors=lambda s: jug_neighbors(cap1, cap2, s),
    )


def solve_jugs_bfs(cap1: int, cap2: int, target: int) -> SearchResult:
    return bfs(
        initial_state=(0, 0),
        goal_test=lambda s: target in s,
        get_neighbors=lambda s: jug_neighbors(cap1, cap2, s),
    )


def describe_step(prev: tuple, curr: tuple, cap1: int, cap2: int) -> str:
    """Describe en texto qué acción ocurrió entre dos estados."""
    a0, b0 = prev
    a1, b1 = curr

    if a1 == cap1 and b1 == b0:
        return f"Llenar Jarra 1 ({cap1}L)"
    if b1 == cap2 and a1 == a0:
        return f"Llenar Jarra 2 ({cap2}L)"
    if a1 == 0 and b1 == b0:
        return "Vaciar Jarra 1"
    if b1 == 0 and a1 == a0:
        return "Vaciar Jarra 2"
    if a1 < a0:
        return f"Verter Jarra 1 → Jarra 2  ({a0-a1}L)"
    if b1 < b0:
        return f"Verter Jarra 2 → Jarra 1  ({b0-b1}L)"
    return "Acción desconocida"


def path_to_steps(path: list, cap1: int, cap2: int) -> list[str]:
    steps = []
    for i in range(1, len(path)):
        action = describe_step(path[i-1], path[i], cap1, cap2)
        steps.append(f"Paso {i}: {action}  →  Jarra1={path[i][0]}L  Jarra2={path[i][1]}L")
    return steps
