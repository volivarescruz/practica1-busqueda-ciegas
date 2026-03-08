"""
Problema A: Laberintos
Generación aleatoria y resolución con DFS/BFS.
"""

import random
from algorithms.search import dfs, bfs, SearchResult


# ─── Generación del laberinto (Recursive Backtracker) ───────────────────────

def generate_maze(rows: int, cols: int, seed: int = 42) -> list[list[int]]:
    """
    Genera un laberinto usando Recursive Backtracker (iterativo).
    El laberinto tiene dimensiones (2*rows+1) x (2*cols+1) internamente,
    luego se recorta a rows x cols para la visualización.
    0 = camino libre, 1 = pared.
    Entrada: (0,0), Salida: (rows-1, cols-1).
    """
    rng = random.Random(seed)

    # Trabajamos en grid 2N+1 para poder tener paredes entre celdas
    H = 2 * rows + 1
    W = 2 * cols + 1
    maze = [[1] * W for _ in range(H)]

    # Convierte coordenadas de celda a coordenadas en el grid grande
    def cell(r, c):
        return 2*r + 1, 2*c + 1

    # Iterative DFS backtracker
    stack = [(0, 0)]
    visited = [[False] * cols for _ in range(rows)]
    visited[0][0] = True
    r0, c0 = cell(0, 0)
    maze[r0][c0] = 0

    while stack:
        r, c = stack[-1]
        neighbors = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc]:
                neighbors.append((nr, nc, dr, dc))

        if not neighbors:
            stack.pop()
        else:
            nr, nc, dr, dc = rng.choice(neighbors)
            visited[nr][nc] = True
            # Abrir pared entre (r,c) y (nr,nc)
            wr, wc = cell(r, c)
            maze[wr + dr][wc + dc] = 0
            nr2, nc2 = cell(nr, nc)
            maze[nr2][nc2] = 0
            stack.append((nr, nc))

    # Recortar al tamaño pedido (tomar solo las celdas impares y escalar)
    # Simplemente usamos el grid grande como resultado, escalado
    # Para GUI: devolvemos el grid 2N+1 x 2M+1
    maze[1][0] = 0          # entrada (arriba-izquierda)
    maze[H-2][W-1] = 0      # salida  (abajo-derecha)
    return maze


def get_maze_start_end(maze):
    H, W = len(maze), len(maze[0])
    return (1, 0), (H-2, W-1)


def maze_neighbors(maze: list[list[int]], state: tuple[int, int]) -> list[tuple[int, int]]:
    r, c = state
    rows, cols = len(maze), len(maze[0])
    result = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and maze[nr][nc] == 0:
            result.append((nr, nc))
    return result


def solve_maze_dfs(maze: list[list[int]]) -> SearchResult:
    start, goal = get_maze_start_end(maze)
    return dfs(
        initial_state=start,
        goal_test=lambda s: s == goal,
        get_neighbors=lambda s: maze_neighbors(maze, s),
    )


def solve_maze_bfs(maze: list[list[int]]) -> SearchResult:
    start, goal = get_maze_start_end(maze)
    return bfs(
        initial_state=start,
        goal_test=lambda s: s == goal,
        get_neighbors=lambda s: maze_neighbors(maze, s),
    )


def maze_to_str(maze, path=None) -> str:
    path_set = set(path) if path else set()
    lines = []
    for r, row in enumerate(maze):
        line = ""
        for c, cell in enumerate(row):
            if (r, c) == (0, 0):
                line += "S "
            elif (r, c) == (len(maze)-1, len(maze[0])-1):
                line += "E "
            elif (r, c) in path_set:
                line += "· "
            elif cell == 1:
                line += "█ "
            else:
                line += "  "
        lines.append(line)
    return "\n".join(lines)
