# heuristics.py
# Heurísticas para escoger la próxima celda a intentar en el Sudoku.

from __future__ import annotations
from typing import Tuple
from grid import Grid, candidates, unassigned_cells

Coord = Tuple[int, int]


def choose_var_mrv(tablero: Grid) -> Coord:
    """
    MRV (Minimum Remaining Values):
    Escoge la celda vacía que tenga MENOS candidatos posibles.
    - Si hay empate, se queda con la primera en orden de lectura (fila por fila).
    - Si no hay celdas vacías, lanza RuntimeError.

    Parámetros:
        tablero: matriz 9x9 de enteros (0 = vacío)

    Retorna:
        (fila, columna) de la celda elegida.
    """
    celdas_vacias = unassigned_cells(tablero)
    if not celdas_vacias:
        raise RuntimeError("No hay celdas vacías")

    mejor_celda: Coord | None = None
    menor_num_candidatos = 10  # más que el máximo posible (9)

    for fila, columna in celdas_vacias:
        num_candidatos = len(candidates(tablero, fila, columna))
        if num_candidatos < menor_num_candidatos:
            menor_num_candidatos = num_candidatos
            mejor_celda = (fila, columna)
            # Atajo: si solo tiene 1 candidato, no hay nada más "MRV" que eso
            if menor_num_candidatos == 1:
                break

    return mejor_celda  # type: ignore


def choose_var_naive(tablero: Grid) -> Coord:
    """
    Heurística básica (sin inteligencia):
    Devuelve simplemente la primera celda vacía en orden de lectura.

    Parámetros:
        tablero: matriz 9x9 de enteros (0 = vacío)

    Retorna:
        (fila, columna) de la primera celda vacía.
    """
    celdas_vacias = unassigned_cells(tablero)
    if not celdas_vacias:
        raise RuntimeError("No hay celdas vacías")
    return celdas_vacias[0]
