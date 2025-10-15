# solver.py
# Resolución por backtracking, con opción de heurística MRV, traza de pasos
# para animación y estadísticas detalladas del proceso.

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict
from pathlib import Path
import time, sys, os

# Permitir importar este módulo ejecutando desde CLI
sys.path.append(os.path.dirname(__file__))

from grid import Grid, grid_copy, candidates, is_complete, str_to_grid
from heuristics import choose_var_mrv, choose_var_naive
from visualize import Step, draw_board_png, save_gif

Coord = Tuple[int, int]

@dataclass
class SolveStats:
    """
    Estructura para devolver estadísticas y rutas de salida.
    """
    ok: bool
    time_sec: float
    nodes: int                # número de llamadas recursivas (nodos del árbol)
    assignments: int          # asignaciones realizadas
    backtracks: int           # retrocesos (deshacer asignaciones)
    dead_ends: int            # veces que una celda no tuvo candidatos
    decisions: int            # veces que se eligió una celda para explorar
    avg_branching: float      # branching factor promedio (candidatos por decisión)
    max_depth: int            # profundidad máxima alcanzada
    first_choice: Optional[Coord]
    frames: int               # frames capturados para el GIF
    before_png: str
    after_png: str
    gif: str
    label: str                # "mrv" o "basic"

def solve_with_trace(
    tablero: Grid,
    usar_mrv: bool = True,
    limite_frames: int = 1500,
    grabar_cada: int = 5,
    warmup_completo: int = 200,
):
    """
    Resuelve el tablero por backtracking y además registra pasos para animación.
    Retorna: ok, lista_de_pasos, contadores, primera_celda_elegida

    Parámetros de control del GIF:
    - warmup_completo: se graban todos los primeros N pasos para que el inicio se vea fluido.
    - grabar_cada: después del warmup, se guarda 1 de cada N pasos.
    - limite_frames: máximo total de frames a conservar.
    """
    pasos: List[Step] = []
    contadores: Dict[str, int | float] = {
        "nodes": 0,
        "assignments": 0,
        "backtracks": 0,
        "dead_ends": 0,
        "decisions": 0,
        "branching_sum": 0,
        "max_depth": 0,
    }
    primera_celda: Optional[Coord] = None

    def debo_grabar() -> bool:
        n = contadores["nodes"]  # type: ignore
        if len(pasos) < warmup_completo:
            return True
        if len(pasos) >= limite_frames:
            return False
        return (int(n) % grabar_cada) == 0

    def grabar(pos: Optional[Coord], val: int, accion: str):
        if debo_grabar():
            pasos.append(Step(grid_copy(tablero), pos, val, accion))

    def backtrack(profundidad: int) -> bool:
        nonlocal primera_celda

        contadores["nodes"] = int(contadores["nodes"]) + 1
        contadores["max_depth"] = max(int(contadores["max_depth"]), profundidad)

        # Caso base: tablero completo
        if is_complete(tablero):
            grabar(None, 0, "assign")
            return True

        # Elegir próxima celda según la heurística
        elegir_celda = choose_var_mrv if usar_mrv else choose_var_naive
        fila, col = elegir_celda(tablero)

        # Guardar la primera celda donde empezó la búsqueda (para PNG "antes")
        if primera_celda is None:
            primera_celda = (fila, col)

        contadores["decisions"] = int(contadores["decisions"]) + 1
        posibles = sorted(list(candidates(tablero, fila, col)))
        contadores["branching_sum"] = int(contadores["branching_sum"]) + len(posibles)

        # Si no hay candidatos, es un callejón sin salida
        if not posibles:
            contadores["dead_ends"] = int(contadores["dead_ends"]) + 1
            grabar((fila, col), 0, "backtrack")
            return False

        # Probar cada valor candidato
        for valor in posibles:
            tablero[fila][col] = valor
            contadores["assignments"] = int(contadores["assignments"]) + 1
            grabar((fila, col), valor, "assign")

            if backtrack(profundidad + 1):
                return True

            # Si no funcionó, deshacer e intentar el siguiente candidato
            tablero[fila][col] = 0
            contadores["backtracks"] = int(contadores["backtracks"]) + 1
            grabar((fila, col), 0, "backtrack")

        return False

    ok = backtrack(1)
    decisiones = max(1, int(contadores["decisions"]))
    contadores["avg_branching"] = float(contadores["branching_sum"]) / decisiones
    return ok, pasos, contadores, primera_celda

def run_once(
    level: str,
    puzzle_s: str,
    outputs_dir: Path,
    fps: int,
    use_mrv: bool,
    maxframes: int = 1500,
    record_every: int = 5,
    make_gif: bool = True,
) -> SolveStats:
    """
    Corre una resolución completa:
    1) PNG "antes" destacando la primera celda elegida por la heurística
    2) Resolver con trazas y recopilar estadísticas
    3) PNG "después"
    4) (Opcional) generar el GIF del proceso
    """
    etiqueta = "mrv" if use_mrv else "basic"
    elegir_celda = choose_var_mrv if use_mrv else choose_var_naive

    tablero_inicial = str_to_grid(puzzle_s)

    # PNG "antes": marcamos la primera decisión de la heurística
    try:
        primera = elegir_celda(grid_copy(tablero_inicial))
    except Exception:
        primera = None
    ruta_before = outputs_dir / f"{level}_{etiqueta}_before.png"
    draw_board_png(tablero_inicial, ruta_before, title=f"{level.upper()} - Antes ({etiqueta})", highlight=primera)

    # Resolver con traza para estadísticas y GIF
    tablero_trabajo = grid_copy(tablero_inicial)
    t0 = time.perf_counter()
    ok, pasos, cont, primera_en_busqueda = solve_with_trace(
        tablero_trabajo,
        usar_mrv=use_mrv,
        limite_frames=maxframes,
        grabar_cada=record_every,
        warmup_completo=200,
    )
    t1 = time.perf_counter()

    # PNG "después" con la solución
    ruta_after = outputs_dir / f"{level}_{etiqueta}_after.png"
    draw_board_png(tablero_trabajo, ruta_after, title=f"{level.upper()} - Después ({etiqueta})")

    # Armar el objeto de estadísticas para el CLI
    stats = SolveStats(
        ok=ok,
        time_sec=t1 - t0,
        nodes=int(cont["nodes"]),
        assignments=int(cont["assignments"]),
        backtracks=int(cont["backtracks"]),
        dead_ends=int(cont["dead_ends"]),
        decisions=int(cont["decisions"]),
        avg_branching=float(cont["avg_branching"]),
        max_depth=int(cont["max_depth"]),
        first_choice=primera_en_busqueda,
        frames=len(pasos),
        before_png=str(ruta_before),
        after_png=str(ruta_after),
        gif=str(outputs_dir / f"{level}_{etiqueta}_steps.gif"),
        label=etiqueta,
    )

    # GIF (opcional y al final)
    if make_gif:
        save_gif(pasos, Path(stats.gif), fps=fps)

    return stats
