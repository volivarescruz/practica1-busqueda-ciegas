"""
Tests automatizados – Practica 1: Busqueda a Ciegas
Ejecutar con: python -m pytest tests/ -v
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algorithms.search import dfs, bfs
from problems.maze     import generate_maze, solve_maze_dfs, solve_maze_bfs
from problems.jugs     import solve_jugs_dfs, solve_jugs_bfs
from problems.puzzle8  import solve_puzzle_bfs, solve_puzzle_dfs, EASY_STATE, is_solvable


# ── Tests de algoritmos genericos ─────────────────────────────────────────────

def test_bfs_graph_simple():
    """BFS encuentra el camino minimo en un grafo simple."""
    # Grafo: 0-1-2-3-4 (lineal)
    graph = {0:[1], 1:[0,2], 2:[1,3], 3:[2,4], 4:[3]}
    result = bfs(0, lambda s: s == 4, lambda s: graph[s])
    assert result.found
    assert result.path == [0,1,2,3,4]
    assert result.nodes_explored == 5

def test_dfs_graph_simple():
    """DFS encuentra una solucion (no necesariamente optima)."""
    graph = {0:[1], 1:[0,2], 2:[1,3], 3:[2,4], 4:[3]}
    result = dfs(0, lambda s: s == 4, lambda s: graph[s])
    assert result.found
    assert result.path[0] == 0
    assert result.path[-1] == 4

def test_no_solution():
    """Ambos algoritmos reportan correctamente cuando no hay solucion."""
    # Grafo desconectado
    graph = {0:[1], 1:[0], 2:[3], 3:[2]}
    r_bfs = bfs(0, lambda s: s == 3, lambda s: graph[s])
    r_dfs = dfs(0, lambda s: s == 3, lambda s: graph[s])
    assert not r_bfs.found
    assert not r_dfs.found

def test_goal_is_initial():
    """El estado inicial es ya el objetivo."""
    result = bfs(5, lambda s: s == 5, lambda s: [])
    assert result.found
    assert result.path == [5]


# ── Tests de Laberintos ───────────────────────────────────────────────────────

def test_maze_10_dfs():
    maze = generate_maze(10, 10)
    r = solve_maze_dfs(maze)
    assert r.found, "DFS debe encontrar solucion en laberinto 10x10"
    assert r.path[0] != r.path[-1]

def test_maze_10_bfs():
    maze = generate_maze(10, 10)
    r = solve_maze_bfs(maze)
    assert r.found, "BFS debe encontrar solucion en laberinto 10x10"

def test_maze_bfs_optimal():
    """BFS y DFS deben encontrar el mismo camino (unico) en laberinto perfecto."""
    maze = generate_maze(10, 10, seed=99)
    r_dfs = solve_maze_dfs(maze)
    r_bfs = solve_maze_bfs(maze)
    # Laberinto perfecto: camino unico, ambos deben tener la misma longitud
    assert r_dfs.found and r_bfs.found
    assert len(r_dfs.path) == len(r_bfs.path)

def test_maze_20():
    maze = generate_maze(20, 20)
    assert solve_maze_dfs(maze).found
    assert solve_maze_bfs(maze).found

def test_maze_50():
    maze = generate_maze(50, 50)
    assert solve_maze_dfs(maze).found
    assert solve_maze_bfs(maze).found


# ── Tests de Jarras ───────────────────────────────────────────────────────────

def test_jugs_bfs_classic():
    """Problema clasico: jarras 4L y 3L, objetivo 2L."""
    r = solve_jugs_bfs(4, 3, 2)
    assert r.found
    assert 2 in r.path[-1]          # ultimo estado contiene el objetivo

def test_jugs_dfs_classic():
    r = solve_jugs_dfs(4, 3, 2)
    assert r.found
    assert 2 in r.path[-1]

def test_jugs_impossible():
    """Si objetivo es impar y capacidades son pares, no hay solucion."""
    r = solve_jugs_bfs(4, 6, 3)
    assert not r.found

def test_jugs_bfs_vs_dfs_optimal():
    """BFS debe encontrar solucion igual o menor en pasos que DFS."""
    r_bfs = solve_jugs_bfs(5, 3, 4)
    r_dfs = solve_jugs_dfs(5, 3, 4)
    assert r_bfs.found and r_dfs.found
    assert len(r_bfs.path) <= len(r_dfs.path)

def test_jugs_target_equals_cap():
    """Objetivo igual a la capacidad de una jarra: solucion trivial."""
    r = solve_jugs_bfs(5, 3, 5)
    assert r.found
    assert len(r.path) == 2         # estado inicial (0,0) -> llenar jarra 1


# ── Tests de 8-Puzzle ─────────────────────────────────────────────────────────

def test_puzzle_solvability():
    assert is_solvable(EASY_STATE)
    assert not is_solvable((1,2,3,4,5,6,8,7,0))  # configuracion imposible

def test_puzzle_bfs_easy():
    r = solve_puzzle_bfs(EASY_STATE)
    assert r.found
    from problems.puzzle8 import GOAL_STATE
    assert r.path[-1] == GOAL_STATE

def test_puzzle_dfs_easy():
    r = solve_puzzle_dfs(EASY_STATE, max_depth=30)
    assert r.found

def test_puzzle_bfs_path_valid():
    """Cada paso en el path de BFS es un movimiento valido."""
    from problems.puzzle8 import puzzle_neighbors
    r = solve_puzzle_bfs(EASY_STATE)
    assert r.found
    for i in range(1, len(r.path)):
        prev, curr = r.path[i-1], r.path[i]
        assert curr in puzzle_neighbors(prev), \
            f"Movimiento invalido de {prev} a {curr}"

def test_metrics_non_negative():
    """Las metricas de rendimiento deben ser no negativas."""
    r = solve_maze_bfs(generate_maze(10, 10))
    assert r.execution_time >= 0
    assert r.memory_peak    >= 0
    assert r.nodes_explored >  0
