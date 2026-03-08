"""
Práctica 1 – Búsqueda a Ciegas
DFS y BFS: Laberintos · Jarras · 8-Puzzle
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from algorithms.search import SearchResult
from problems.maze    import generate_maze, solve_maze_dfs, solve_maze_bfs, get_maze_start_end
from problems.jugs    import solve_jugs_dfs, solve_jugs_bfs, path_to_steps
from problems.puzzle8 import (solve_puzzle_dfs, solve_puzzle_bfs, state_to_grid,
                               EASY_STATE, MEDIUM_STATE, HARD_STATE, is_solvable)

# ── Paleta ────────────────────────────────────────────────────────────────────
BG      = "#1e1e2e"
SURFACE = "#2a2a3e"
ACCENT  = "#7c6af7"
ACCENT2 = "#f7a76c"
TEXT    = "#cdd6f4"
MUTED   = "#6c7086"
SUCCESS = "#a6e3a1"
WARNING = "#f9e2af"
ERROR   = "#f38ba8"
WALL    = "#45475a"
EMPTY_C = "#313244"


def make_label(parent, text, fg=TEXT, font=("Segoe UI", 10), **kw):
    return tk.Label(parent, text=text, bg=BG, fg=fg, font=font, **kw)

def make_btn(parent, text, cmd, color=ACCENT):
    return tk.Button(parent, text=text, command=cmd,
                     bg=color, fg="white", relief="flat",
                     font=("Segoe UI", 10, "bold"),
                     padx=12, pady=5, cursor="hand2",
                     activebackground=ACCENT2, activeforeground="white")

def result_text(res: SearchResult) -> str:
    if not res.found:
        return "Sin solucion"
    return (f"Nodos: {res.nodes_explored}  |  "
            f"Tiempo: {res.execution_time*1000:.2f} ms  |  "
            f"Memoria: {res.memory_peak:.1f} KB  |  "
            f"Pasos: {len(res.path)-1}")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Practica 1 - Busqueda a Ciegas")
        self.configure(bg=BG)
        self.geometry("1200x780")
        self.resizable(True, True)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook",     background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=SURFACE, foreground=TEXT,
                        padding=[16, 7], font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", ACCENT)])
        style.configure("TFrame", background=BG)
        style.configure("Vertical.TScrollbar",   background=SURFACE,
                        troughcolor=BG, arrowcolor=TEXT)
        style.configure("Horizontal.TScrollbar", background=SURFACE,
                        troughcolor=BG, arrowcolor=TEXT)

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=10)
        nb.add(MazeTab(nb),   text="  Laberintos  ")
        nb.add(JugsTab(nb),   text="  Jarras  ")
        nb.add(PuzzleTab(nb), text="  8-Puzzle  ")


# ═══════════════════════════════════════════════════════════════════════════════
#  TAB 1: LABERINTOS  –  Scrollable + Zoomable + Fit automático
# ═══════════════════════════════════════════════════════════════════════════════
class MazeTab(tk.Frame):
    MIN_CELL = 3
    MAX_CELL = 40

    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.maze      = None
        self._cell     = 8
        self._dfs_path = []
        self._bfs_path = []
        self._build()

    def _build(self):
        ctrl = tk.Frame(self, bg=BG)
        ctrl.pack(side="top", fill="x", padx=16, pady=8)

        make_label(ctrl, "Tamano:").pack(side="left")
        self.size_var = tk.StringVar(value="20")
        ttk.Combobox(ctrl, textvariable=self.size_var,
                     values=["10", "20", "50"], width=5,
                     state="readonly").pack(side="left", padx=6)

        make_label(ctrl, "   Algoritmo:").pack(side="left")
        self.algo_var = tk.StringVar(value="Ambos")
        for a in ("DFS", "BFS", "Ambos"):
            tk.Radiobutton(ctrl, text=a, variable=self.algo_var, value=a,
                           bg=BG, fg=TEXT, selectcolor=ACCENT,
                           activebackground=BG, activeforeground=TEXT,
                           font=("Segoe UI", 10)).pack(side="left", padx=4)

        make_btn(ctrl, "Generar",  self._generate, ACCENT ).pack(side="left", padx=10)
        make_btn(ctrl, "Resolver", self._solve,    ACCENT2).pack(side="left", padx=4)

        make_label(ctrl, "   Zoom:").pack(side="left", padx=(20, 0))
        make_btn(ctrl, "-", self._zoom_out, MUTED).pack(side="left", padx=2)
        make_btn(ctrl, "+", self._zoom_in,  MUTED).pack(side="left", padx=2)
        make_btn(ctrl, "Ajustar", self._fit, MUTED).pack(side="left", padx=4)

        # Leyenda
        leg = tk.Frame(self, bg=BG)
        leg.pack(fill="x", padx=16, pady=2)
        for color, label in [(SUCCESS, "Inicio"), (ERROR, "Fin"),
                              (ACCENT, "DFS"), (ACCENT2, "BFS"), (WARNING, "Ambos")]:
            tk.Label(leg, text="■", bg=BG, fg=color,
                     font=("Segoe UI", 12)).pack(side="left")
            tk.Label(leg, text=f" {label}   ", bg=BG, fg=TEXT,
                     font=("Segoe UI", 9)).pack(side="left")

        # Canvas scrollable
        wrapper = tk.Frame(self, bg=SURFACE, bd=0)
        wrapper.pack(fill="both", expand=True, padx=16, pady=6)

        self.vbar = ttk.Scrollbar(wrapper, orient="vertical")
        self.hbar = ttk.Scrollbar(wrapper, orient="horizontal")
        self.canvas = tk.Canvas(wrapper, bg=EMPTY_C, highlightthickness=0,
                                yscrollcommand=self.vbar.set,
                                xscrollcommand=self.hbar.set)
        self.vbar.config(command=self.canvas.yview)
        self.hbar.config(command=self.canvas.xview)
        self.vbar.pack(side="right",  fill="y")
        self.hbar.pack(side="bottom", fill="x")
        self.canvas.pack(fill="both", expand=True)

        # Bindings de scroll y zoom
        self.canvas.bind("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.canvas.bind("<Shift-MouseWheel>",
            lambda e: self.canvas.xview_scroll(int(-1*(e.delta/120)), "units"))
        self.canvas.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-2, "units"))
        self.canvas.bind("<Button-5>", lambda e: self.canvas.yview_scroll( 2, "units"))
        self.canvas.bind("<Control-MouseWheel>",
            lambda e: self._zoom_in() if e.delta > 0 else self._zoom_out())

        # Estadísticas
        bot = tk.Frame(self, bg=BG)
        bot.pack(fill="x", padx=16, pady=4)
        self.info_dfs = tk.StringVar(value="DFS: --")
        self.info_bfs = tk.StringVar(value="BFS: --")
        tk.Label(bot, textvariable=self.info_dfs, bg=BG, fg=ACCENT,
                 font=("Consolas", 9), anchor="w").pack(fill="x")
        tk.Label(bot, textvariable=self.info_bfs, bg=BG, fg=ACCENT2,
                 font=("Consolas", 9), anchor="w").pack(fill="x")

    def _generate(self):
        n = int(self.size_var.get())
        self.maze      = generate_maze(n, n)
        self._dfs_path = []
        self._bfs_path = []
        self.info_dfs.set("DFS: --")
        self.info_bfs.set("BFS: --")
        # Esperar a que el canvas tenga dimensiones reales antes de ajustar
        self.after(50, self._fit)

    def _solve(self):
        if self.maze is None:
            self._generate()
            self.after(100, self._solve)
            return
        algo = self.algo_var.get()
        if algo in ("DFS", "Ambos"):
            r = solve_maze_dfs(self.maze)
            self._dfs_path = r.path if r.found else []
            self.info_dfs.set("DFS  |  " + result_text(r))
        if algo in ("BFS", "Ambos"):
            r = solve_maze_bfs(self.maze)
            self._bfs_path = r.path if r.found else []
            self.info_bfs.set("BFS  |  " + result_text(r))
        self._redraw()

    def _zoom_in(self):
        self._cell = min(self._cell + 1, self.MAX_CELL)
        self._redraw()

    def _zoom_out(self):
        self._cell = max(self._cell - 1, self.MIN_CELL)
        self._redraw()

    def _fit(self):
        """Ajusta el tamaño de celda para que el laberinto quepa exactamente."""
        if self.maze is None:
            return
        self.update_idletasks()
        cw = self.canvas.winfo_width()  or 900
        ch = self.canvas.winfo_height() or 620
        rows = len(self.maze)
        cols = len(self.maze[0])
        cell = max(self.MIN_CELL, min(cw // cols, ch // rows, self.MAX_CELL))
        self._cell = cell
        self._redraw()

    def _redraw(self):
        if self.maze is None:
            return
        c    = self._cell
        maze = self.maze
        rows = len(maze)
        cols = len(maze[0])
        W, H = cols * c, rows * c

        self.canvas.delete("all")
        self.canvas.configure(scrollregion=(0, 0, W, H))

        start, end = get_maze_start_end(maze)
        dfs_set = set(map(tuple, self._dfs_path))
        bfs_set = set(map(tuple, self._bfs_path))

        for r in range(rows):
            for col in range(cols):
                x1, y1 = col * c, r * c
                pos = (r, col)
                if maze[r][col] == 1:
                    color = WALL
                elif pos == start:
                    color = SUCCESS
                elif pos == end:
                    color = ERROR
                elif pos in dfs_set and pos in bfs_set:
                    color = WARNING
                elif pos in dfs_set:
                    color = ACCENT
                elif pos in bfs_set:
                    color = ACCENT2
                else:
                    color = EMPTY_C
                self.canvas.create_rectangle(
                    x1, y1, x1+c, y1+c,
                    fill=color, outline="", width=0)

        # Etiquetas S / E cuando las celdas son suficientemente grandes
        if c >= 10:
            for pos, label in [(start, "S"), (end, "E")]:
                px, py = pos[1]*c + c//2, pos[0]*c + c//2
                self.canvas.create_text(px, py, text=label, fill="black",
                                        font=("Segoe UI", max(7, c-4), "bold"))


# ═══════════════════════════════════════════════════════════════════════════════
#  TAB 2: JARRAS
# ═══════════════════════════════════════════════════════════════════════════════
class JugsTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self._path = []
        self._step_idx = 0
        self._cap1 = self._cap2 = 0
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=20, pady=14)

        def spin(label, default, maxv):
            tk.Label(top, text=label, bg=BG, fg=TEXT,
                     font=("Segoe UI", 10)).pack(side="left")
            v = tk.IntVar(value=default)
            tk.Spinbox(top, from_=1, to=maxv, textvariable=v, width=4,
                       bg=SURFACE, fg=TEXT, buttonbackground=SURFACE,
                       font=("Segoe UI", 10)).pack(side="left", padx=(2, 12))
            return v

        self.cap1   = spin("Cap. Jarra 1 (L):", 4, 50)
        self.cap2   = spin("Cap. Jarra 2 (L):", 3, 50)
        self.target = spin("Objetivo (L):", 2, 50)
        make_btn(top, "Resolver con DFS", lambda: self._solve("DFS"), ACCENT ).pack(side="left", padx=6)
        make_btn(top, "Resolver con BFS", lambda: self._solve("BFS"), ACCENT2).pack(side="left", padx=6)

        mid = tk.Frame(self, bg=BG)
        mid.pack(fill="both", expand=True, padx=20, pady=6)

        viz = tk.Frame(mid, bg=SURFACE, width=280)
        viz.pack(side="left", fill="y", padx=(0, 14))
        viz.pack_propagate(False)
        tk.Label(viz, text="Estado actual", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 9, "italic")).pack(pady=(10, 0))
        self.jug_canvas = tk.Canvas(viz, bg=SURFACE, highlightthickness=0,
                                    width=260, height=320)
        self.jug_canvas.pack(pady=10)
        self._draw_jugs(0, 0, 4, 3)

        right = tk.Frame(mid, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="Pasos de la solucion", bg=BG, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.steps_text = tk.Text(right, bg=SURFACE, fg=TEXT,
                                  font=("Consolas", 10), relief="flat", wrap="none")
        sb = ttk.Scrollbar(right, command=self.steps_text.yview)
        self.steps_text.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.steps_text.pack(fill="both", expand=True)

        self.stats_var = tk.StringVar(value="")
        tk.Label(self, textvariable=self.stats_var, bg=BG, fg=ACCENT,
                 font=("Consolas", 9), anchor="w").pack(fill="x", padx=20, pady=2)

        nav = tk.Frame(self, bg=BG)
        nav.pack(padx=20, pady=6)
        make_btn(nav, "< Anterior", self._prev, MUTED  ).pack(side="left", padx=4)
        make_btn(nav, "Siguiente >", self._next, ACCENT).pack(side="left", padx=4)
        self.step_lbl = tk.Label(nav, text="Paso 0 / 0", bg=BG, fg=TEXT,
                                 font=("Segoe UI", 10))
        self.step_lbl.pack(side="left", padx=10)

    def _solve(self, algo):
        c1, c2, tgt = self.cap1.get(), self.cap2.get(), self.target.get()
        if tgt > max(c1, c2):
            messagebox.showwarning("Imposible", "El objetivo supera la capacidad maxima.")
            return
        res = solve_jugs_dfs(c1, c2, tgt) if algo == "DFS" else solve_jugs_bfs(c1, c2, tgt)
        self.steps_text.delete("1.0", "end")
        if not res.found:
            self.steps_text.insert("end", "No se encontro solucion.\n")
            return
        for s in path_to_steps(res.path, c1, c2):
            self.steps_text.insert("end", s + "\n")
        self.stats_var.set(f"[{algo}]  " + result_text(res))
        self._path, self._step_idx = res.path, 0
        self._cap1, self._cap2 = c1, c2
        self._update_jug()

    def _update_jug(self):
        if not self._path: return
        a, b = self._path[self._step_idx]
        self._draw_jugs(a, b, self._cap1, self._cap2)
        self.step_lbl.config(text=f"Paso {self._step_idx} / {len(self._path)-1}")

    def _next(self):
        if self._step_idx < len(self._path)-1:
            self._step_idx += 1; self._update_jug()

    def _prev(self):
        if self._step_idx > 0:
            self._step_idx -= 1; self._update_jug()

    def _draw_jugs(self, a, b, c1, c2):
        cv = self.jug_canvas; cv.delete("all")
        self._jug(cv,  20, 20, 90, 270, a, c1, "Jarra 1", ACCENT)
        self._jug(cv, 140, 20, 90, 270, b, c2, "Jarra 2", ACCENT2)

    def _jug(self, cv, x, y, w, h, lvl, cap, lbl, color):
        cv.create_rectangle(x, y, x+w, y+h, outline=TEXT, width=2, fill=SURFACE)
        if cap > 0 and lvl > 0:
            fh = int((lvl/cap)*h)
            cv.create_rectangle(x+2, y+h-fh, x+w-2, y+h-2, fill=color, outline="")
        cv.create_text(x+w//2, y+h//2, text=f"{lvl}/{cap}L",
                       fill="white", font=("Segoe UI", 12, "bold"))
        cv.create_text(x+w//2, y+h+16, text=lbl, fill=TEXT, font=("Segoe UI", 9))


# ═══════════════════════════════════════════════════════════════════════════════
#  TAB 3: 8-PUZZLE
# ═══════════════════════════════════════════════════════════════════════════════
class PuzzleTab(tk.Frame):
    CELL = 94

    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self._path, self._step_idx = [], 0
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=20, pady=12)

        make_label(top, "Dificultad:").pack(side="left")
        self.diff_var = tk.StringVar(value="Facil")
        for d in ("Facil", "Media", "Dificil"):
            tk.Radiobutton(top, text=d, variable=self.diff_var, value=d,
                           bg=BG, fg=TEXT, selectcolor=ACCENT,
                           activebackground=BG, font=("Segoe UI", 10)).pack(side="left", padx=4)

        make_label(top, "   Algoritmo:").pack(side="left")
        self.algo_var = tk.StringVar(value="BFS")
        for a in ("DFS", "BFS"):
            tk.Radiobutton(top, text=a, variable=self.algo_var, value=a,
                           bg=BG, fg=TEXT, selectcolor=ACCENT,
                           activebackground=BG, font=("Segoe UI", 10)).pack(side="left", padx=4)

        make_btn(top, "Resolver", self._solve, ACCENT).pack(side="left", padx=14)

        mid = tk.Frame(self, bg=BG)
        mid.pack(fill="both", expand=True, padx=20, pady=6)

        bw = self.CELL*3 + 12
        left = tk.Frame(mid, bg=BG, width=bw+20)
        left.pack(side="left", fill="y"); left.pack_propagate(False)
        tk.Label(left, text="Estado actual", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9, "italic")).pack()
        self.board = tk.Canvas(left, bg=SURFACE, width=bw, height=bw,
                               highlightthickness=0)
        self.board.pack(pady=6)

        right = tk.Frame(mid, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(14, 0))
        tk.Label(right, text="Historial de movimientos", bg=BG, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.moves_txt = tk.Text(right, bg=SURFACE, fg=TEXT,
                                 font=("Consolas", 9), relief="flat")
        sb = ttk.Scrollbar(right, command=self.moves_txt.yview)
        self.moves_txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.moves_txt.pack(fill="both", expand=True)

        self.stats_var = tk.StringVar(value="")
        tk.Label(self, textvariable=self.stats_var, bg=BG, fg=ACCENT,
                 font=("Consolas", 9), anchor="w").pack(fill="x", padx=20)

        nav = tk.Frame(self, bg=BG)
        nav.pack(padx=20, pady=6)
        make_btn(nav, "< Anterior", self._prev, MUTED  ).pack(side="left", padx=4)
        make_btn(nav, "Siguiente >", self._next, ACCENT).pack(side="left", padx=4)
        self.step_lbl = tk.Label(nav, text="Paso 0 / 0", bg=BG, fg=TEXT,
                                 font=("Segoe UI", 10))
        self.step_lbl.pack(side="left", padx=10)
        self._draw_board(EASY_STATE)

    def _solve(self):
        initial = {"Facil": EASY_STATE, "Media": MEDIUM_STATE,
                   "Dificil": HARD_STATE}[self.diff_var.get()]
        if not is_solvable(initial):
            messagebox.showwarning("No resoluble", "Esta configuracion no tiene solucion.")
            return
        self.stats_var.set("Resolviendo..."); self.update()
        def run():
            res = (solve_puzzle_dfs(initial) if self.algo_var.get() == "DFS"
                   else solve_puzzle_bfs(initial))
            self.after(0, lambda: self._show(res, self.algo_var.get()))
        threading.Thread(target=run, daemon=True).start()

    def _show(self, res, algo):
        self.moves_txt.delete("1.0", "end")
        if not res.found:
            self.stats_var.set("Sin solucion dentro del limite de profundidad")
            return
        self._path, self._step_idx = res.path, 0
        for i, s in enumerate(res.path):
            g = state_to_grid(s)
            row_str = "  ".join(" ".join(str(x) if x else "_" for x in r) for r in g)
            self.moves_txt.insert("end", f"Paso {i:>3}: {row_str}\n")
        self.stats_var.set(f"[{algo}]  " + result_text(res))
        self._draw_board(self._path[0])
        self.step_lbl.config(text=f"Paso 0 / {len(self._path)-1}")

    def _draw_board(self, state):
        cv = self.board; cv.delete("all")
        c  = self.CELL
        for r, row in enumerate(state_to_grid(state)):
            for col, val in enumerate(row):
                x1, y1 = col*c+4, r*c+4
                x2, y2 = x1+c-8, y1+c-8
                if val == 0:
                    cv.create_rectangle(x1, y1, x2, y2, fill=SURFACE, outline=MUTED)
                else:
                    cv.create_rectangle(x1, y1, x2, y2, fill=ACCENT, outline="")
                    cv.create_text((x1+x2)//2, (y1+y2)//2, text=str(val),
                                   fill="white", font=("Segoe UI", 28, "bold"))

    def _next(self):
        if self._step_idx < len(self._path)-1:
            self._step_idx += 1
            self._draw_board(self._path[self._step_idx])
            self.step_lbl.config(text=f"Paso {self._step_idx} / {len(self._path)-1}")

    def _prev(self):
        if self._step_idx > 0:
            self._step_idx -= 1
            self._draw_board(self._path[self._step_idx])
            self.step_lbl.config(text=f"Paso {self._step_idx} / {len(self._path)-1}")


if __name__ == "__main__":
    app = App()
    app.mainloop()
