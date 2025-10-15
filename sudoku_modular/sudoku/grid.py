# grid.py
# Utilidades para manejar el tablero de Sudoku.
# 0 significa celda vacía.

from __future__ import annotations
from typing import List, Tuple, Set


Grid = List[List[int]]           # Tablero 9x9 con enteros
Coord = Tuple[int, int]          # Coordenada (fila, columna)


def str_to_grid(texto: str) -> Grid:
    """
    Convierte un string de 81 caracteres (fila por fila) en un tablero 9x9.
    - Acepta '0' o '.' como celdas vacías.
    - Lanza ValueError si la longitud no es 81 o si hay caracteres no válidos.
    """
    plano = texto.strip().replace("\n", "").replace(" ", "")
    if len(plano) != 81:
        raise ValueError("Se esperaban 81 caracteres para el tablero.")
    valores: List[int] = []
    for ch in plano:
        if ch in "0.":
            valores.append(0)
        elif ch.isdigit():
            valores.append(int(ch))
        else:
            raise ValueError(f"Carácter inválido: {ch}")
    # Cortamos la lista plana en 9 filas de 9 columnas
    return [valores[i:i+9] for i in range(0, 81, 9)]


def grid_copy(tablero: Grid) -> Grid:
    """
    Devuelve una copia independiente del tablero (para no modificar el original).
    """
    return [fila[:] for fila in tablero]


def row_vals(tablero: Grid, fila: int) -> Set[int]:
    """
    Conjunto de valores presentes en una FILA (sin contar ceros).
    """
    return set(valor for valor in tablero[fila] if valor != 0)


def col_vals(tablero: Grid, columna: int) -> Set[int]:
    """
    Conjunto de valores presentes en una COLUMNA (sin contar ceros).
    """
    return set(tablero[f][columna] for f in range(9) if tablero[f][columna] != 0)


def box_vals(tablero: Grid, fila: int, columna: int) -> Set[int]:
    """
    Conjunto de valores presentes en la CAJA 3x3 a la que pertenece (fila, columna).
    Nombres explícitos para evitar abreviaturas crípticas.
    """
    # Coordenadas de inicio de la caja 3x3
    fila_inicio_caja = (fila // 3) * 3
    columna_inicio_caja = (columna // 3) * 3
    presentes: Set[int] = set()

    for f in range(fila_inicio_caja, fila_inicio_caja + 3):
        for c in range(columna_inicio_caja, columna_inicio_caja + 3):
            valor = tablero[f][c]
            if valor != 0:
                presentes.add(valor)
    return presentes


def candidates(tablero: Grid, fila: int, columna: int) -> Set[int]:
    """
    Candidatos válidos para la celda (fila, columna) respetando:
    - números ya usados en su fila,
    - en su columna,
    - y en su caja 3x3.
    Si la celda ya está asignada (no es 0), devuelve conjunto vacío.
    """
    if tablero[fila][columna] != 0:
        return set()
    usados = (
        row_vals(tablero, fila)
        | col_vals(tablero, columna)
        | box_vals(tablero, fila, columna)
    )
    return set(range(1, 10)) - usados


def is_complete(tablero: Grid) -> bool:
    """
    True si no hay celdas vacías en todo el tablero (ningún cero).
    """
    return all(all(valor != 0 for valor in fila) for fila in tablero)


def unassigned_cells(tablero: Grid) -> List[Coord]:
    """
    Lista de coordenadas (fila, columna) de todas las celdas vacías (valor 0),
    en orden de lectura (fila por fila).
    """
    return [(f, c) for f in range(9) for c in range(9) if tablero[f][c] == 0]
