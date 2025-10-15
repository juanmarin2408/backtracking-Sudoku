# visualize.py
# Dibujo de PNGs y generación de GIF con el proceso de solución.

from __future__ import annotations
from pathlib import Path
from typing import Optional, List, Tuple
import matplotlib
matplotlib.use("Agg")  # Backend sin GUI para evitar bloqueos en Windows/VS/OneDrive
import matplotlib.pyplot as plt
from dataclasses import dataclass
from grid import Grid

Coord = Tuple[int, int]

def draw_board_png(grid: Grid, out_path: Path, title: str = "", highlight: Optional[Coord] = None) -> None:
    """
    Dibuja el tablero actual en un PNG.
    - title: texto arriba de la imagen (opcional).
    - highlight: tupla (fila, col) para remarcar una celda (opcional).
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ejes = plt.subplots(figsize=(5, 5))

    if title:
        ejes.set_title(title)

    # Dibujar líneas del tablero (gruesas cada 3)
    for i in range(10):
        grosor = 2 if i % 3 == 0 else 1
        ejes.plot([0, 9], [i, i], linewidth=grosor)
        ejes.plot([i, i], [0, 9], linewidth=grosor)

    # Escribir números en sus celdas
    for fila in range(9):
        for col in range(9):
            val = grid[fila][col]
            if val != 0:
                ejes.text(col + 0.5, 8.5 - fila, str(val), ha="center", va="center")

    # Resaltar celda (si aplica)
    if highlight is not None:
        fila, col = highlight
        x0, y0 = col, 8 - fila
        ejes.plot([x0, x0+1, x0+1, x0, x0], [y0, y0, y0+1, y0+1, y0], linewidth=3)

    ejes.set_xlim(0, 9)
    ejes.set_ylim(0, 9)
    ejes.axis("off")
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

@dataclass
class Step:
    """
    Paso del solver para animación: tablero, posición afectada, valor y acción.
    action: "assign" para asignación, "backtrack" para retroceso.
    """
    grid: Grid
    pos: Optional[Coord]
    val: int
    action: str

def save_gif(pasos: List[Step], ruta_salida: Path, fps: int = 8) -> None:
    """
    Genera un GIF del proceso.
    Optimización: se reutiliza una sola figura/objetos y se vuelca cada frame como PNG en memoria.
    Depende de imageio (más estable que PillowWriter en Windows).
    """
    import io
    import imageio.v2 as imageio

    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    duracion = 1.0 / max(1, fps)

    # Crear una única figura y elementos reutilizables
    fig, ejes = plt.subplots(figsize=(5, 5), dpi=72)
    ejes.set_xlim(0, 9)
    ejes.set_ylim(0, 9)
    ejes.axis("off")

    # Cuadrícula (se dibuja una sola vez)
    for k in range(10):
        grosor = 2 if k % 3 == 0 else 1
        ejes.plot([0, 9], [k, k], linewidth=grosor)
        ejes.plot([k, k], [0, 9], linewidth=grosor)

    # 81 textos reutilizables (uno por celda)
    textos = [[ejes.text(c + 0.5, 8.5 - r, "", ha="center", va="center") for c in range(9)] for r in range(9)]
    # Marco para resaltar celda
    marco, = ejes.plot([], [], linewidth=2)

    def _render_frame(paso: Step, idx: int):
        ejes.set_title(f"Paso {idx+1}: {'Asignar' if paso.action=='assign' else 'Retroceso'}{'' if paso.val==0 else f' {paso.val}'}")

        # Actualizar números
        for r in range(9):
            for c in range(9):
                v = paso.grid[r][c]
                textos[r][c].set_text(str(v) if v != 0 else "")

        # Actualizar resaltado
        if paso.pos is not None:
            r, c = paso.pos
            x0, y0 = c, 8 - r
            marco.set_data([x0, x0+1, x0+1, x0, x0], [y0, y0, y0+1, y0+1, y0])
        else:
            marco.set_data([], [])

        # Volcado rápido a PNG en memoria
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches=None)  # sin 'tight', rinde más
        buf.seek(0)
        return imageio.imread(buf)

    with imageio.get_writer(str(ruta_salida), mode="I", duration=duracion) as writer:
        total = len(pasos)
        for i, st in enumerate(pasos):
            writer.append_data(_render_frame(st, i))
            if (i + 1) % 100 == 0 or i + 1 == total:
                print(f"[GIF] {i+1}/{total} frames")

    plt.close(fig)
