"""
Algoritmos de Búsqueda Ciega: DFS y BFS
Práctica 1 - Inteligencia Artificial
"""

import time
import tracemalloc
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable, Optional


@dataclass
class SearchResult:
    """Resultado de una búsqueda."""
    path: list
    nodes_explored: int
    execution_time: float   # segundos
    memory_peak: float      # KB
    found: bool

    def __str__(self):
        status = "ENCONTRADA" if self.found else "NO ENCONTRADA"
        return (
            f"Solución: {status}\n"
            f"  Nodos explorados : {self.nodes_explored}\n"
            f"  Tiempo           : {self.execution_time*1000:.3f} ms\n"
            f"  Memoria pico     : {self.memory_peak:.2f} KB\n"
            f"  Longitud del path: {len(self.path)}"
        )


def _start_tracking():
    tracemalloc.start()
    return time.perf_counter()


def _stop_tracking(t0):
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return elapsed, peak / 1024   # bytes → KB


# ─────────────────────────────────────────────
#  DFS  (iterativo con pila explícita)
# ─────────────────────────────────────────────
def dfs(initial_state: Any,
        goal_test: Callable[[Any], bool],
        get_neighbors: Callable[[Any], list],
        max_depth: int = 10_000) -> SearchResult:
    """
    Búsqueda en Profundidad (Depth-First Search).
    Devuelve el primer camino encontrado hacia el estado objetivo.
    """
    t0 = _start_tracking()

    stack = [(initial_state, [initial_state])]
    visited = set()
    visited.add(str(initial_state))
    nodes_explored = 0

    while stack:
        state, path = stack.pop()
        nodes_explored += 1

        if goal_test(state):
            elapsed, peak = _stop_tracking(t0)
            return SearchResult(path, nodes_explored, elapsed, peak, True)

        if len(path) >= max_depth:
            continue

        for neighbor in reversed(get_neighbors(state)):
            key = str(neighbor)
            if key not in visited:
                visited.add(key)
                stack.append((neighbor, path + [neighbor]))

    elapsed, peak = _stop_tracking(t0)
    return SearchResult([], nodes_explored, elapsed, peak, False)


# ─────────────────────────────────────────────
#  BFS  (cola FIFO)
# ─────────────────────────────────────────────
def bfs(initial_state: Any,
        goal_test: Callable[[Any], bool],
        get_neighbors: Callable[[Any], list]) -> SearchResult:
    """
    Búsqueda en Amplitud (Breadth-First Search).
    Garantiza el camino más corto (número de pasos).
    """
    t0 = _start_tracking()

    queue = deque()
    queue.append((initial_state, [initial_state]))
    visited = set()
    visited.add(str(initial_state))
    nodes_explored = 0

    while queue:
        state, path = queue.popleft()
        nodes_explored += 1

        if goal_test(state):
            elapsed, peak = _stop_tracking(t0)
            return SearchResult(path, nodes_explored, elapsed, peak, True)

        for neighbor in get_neighbors(state):
            key = str(neighbor)
            if key not in visited:
                visited.add(key)
                queue.append((neighbor, path + [neighbor]))

    elapsed, peak = _stop_tracking(t0)
    return SearchResult([], nodes_explored, elapsed, peak, False)
