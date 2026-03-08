"""
Problema C: 8-Puzzle
Estado: tupla de 9 elementos (0 = espacio vacío), indexado fila×3+col.
"""

from algorithms.search import dfs, bfs, SearchResult

GOAL_STATE = (1, 2, 3, 4, 5, 6, 7, 8, 0)

# Movimientos válidos por posición del espacio vacío
MOVES = {
    0: [1, 3],       1: [0, 2, 4],    2: [1, 5],
    3: [0, 4, 6],    4: [1, 3, 5, 7], 5: [2, 4, 8],
    6: [3, 7],       7: [4, 6, 8],    8: [5, 7],
}


def puzzle_neighbors(state: tuple) -> list[tuple]:
    blank = state.index(0)
    neighbors = []
    for target in MOVES[blank]:
        lst = list(state)
        lst[blank], lst[target] = lst[target], lst[blank]
        neighbors.append(tuple(lst))
    return neighbors


def is_solvable(state: tuple) -> bool:
    """Un 8-puzzle es resoluble si el número de inversiones es par."""
    tiles = [x for x in state if x != 0]
    inversions = sum(
        1 for i in range(len(tiles))
        for j in range(i + 1, len(tiles))
        if tiles[i] > tiles[j]
    )
    return inversions % 2 == 0


def solve_puzzle_dfs(initial: tuple, max_depth: int = 30) -> SearchResult:
    return dfs(
        initial_state=initial,
        goal_test=lambda s: s == GOAL_STATE,
        get_neighbors=puzzle_neighbors,
        max_depth=max_depth,
    )


def solve_puzzle_bfs(initial: tuple) -> SearchResult:
    return bfs(
        initial_state=initial,
        goal_test=lambda s: s == GOAL_STATE,
        get_neighbors=puzzle_neighbors,
    )


def state_to_grid(state: tuple) -> list[list[int]]:
    return [list(state[i*3:(i+1)*3]) for i in range(3)]


def state_to_str(state: tuple) -> str:
    grid = state_to_grid(state)
    lines = []
    for row in grid:
        lines.append(" ".join(str(x) if x != 0 else "_" for x in row))
    return "\n".join(lines)


# Configuraciones iniciales de ejemplo por dificultad
EASY_STATE   = (1, 2, 3, 4, 5, 6, 0, 7, 8)
MEDIUM_STATE = (1, 2, 3, 4, 0, 5, 7, 8, 6)
HARD_STATE   = (2, 8, 3, 1, 6, 4, 7, 0, 5)
