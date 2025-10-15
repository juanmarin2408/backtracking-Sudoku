# cli.py
# Flujo:
# 1) Elegir dificultad (predefinidos) y variante
# 2) Elegir si usar heurística MRV
# 3) Resolver y mostrar estadísticas (SIN GIF)
# 4) Preguntar si generar GIF y hacerlo si aceptas

from __future__ import annotations
import argparse
from pathlib import Path
import sys, os

sys.path.append(os.path.dirname(__file__))

from solver import run_once
from puzzles import get_puzzle, PUZZLES

# ---------- Pequeños ayudantes para entradas de usuario ----------

def _normalizar(txt: str) -> str:
    return "".join(txt.strip().lower().split())

def _menu(titulo: str, opciones: dict[str, str], defecto: str | None = None) -> str:
    """
    Muestra opciones del estilo {"1) easy": "easy", ...} y devuelve el valor elegido.
    Acepta número o palabra (por ejemplo "2" o "medium").
    """
    alias = {}
    for etiqueta, valor in opciones.items():
        partes = etiqueta.split(")", 1)
        if len(partes) == 2 and partes[0].strip().isdigit():
            num = partes[0].strip()
            nombre = _normalizar(partes[1])
            alias[_normalizar(num)] = valor
            if nombre:
                alias[nombre] = valor
        else:
            alias[_normalizar(etiqueta)] = valor

    while True:
        print(titulo)
        for et in opciones:
            print(" ", et)
        entrada = input("Opción: ").strip()
        if entrada == "" and defecto is not None:
            return defecto
        key = _normalizar(entrada)
        if key in alias:
            return alias[key]
        # También permitimos escribir directamente el valor
        if key in set(opciones.values()):
            return key
        print("Entrada no válida. Intenta con el número o el nombre.\n")

def pedir_dificultad() -> str:
    return _menu(
        "Elige dificultad del puzzle predefinido:",
        {"1) easy": "easy", "2) medium": "medium", "3) hard": "hard"},
        defecto="easy"
    )

def pedir_variante(max_variantes: int) -> int | None:
    """
    Pide un índice de variante 0..(max-1). ENTER => aleatoria (None).
    """
    prompt = f"Variante (0..{max_variantes-1}) [ENTER=aleatoria]: "
    while True:
        txt = input(prompt).strip()
        if txt == "":
            return None
        if txt.isdigit():
            idx = int(txt)
            if 0 <= idx < max_variantes:
                return idx
        print("Índice inválido.\n")

def pedir_modo_heuristica() -> bool:
    val = _menu(
        "¿Quieres usar heurística (MRV)?",
        {"1) Sí, con heurística (MRV)": "on", "2) No, sin heurística (básico)": "off"},
        defecto="on"
    )
    return val == "on"

def pedir_generar_gif() -> bool:
    val = _menu(
        "¿Generar GIF del proceso?",
        {"1) Sí": "si", "2) No": "no"},
        defecto="no"
    )
    return val == "si"

# --------------------------- CLI ---------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Sudoku (predefinidos con variantes) con estadísticas; GIF opcional después."
    )
    parser.add_argument("--level", choices=["easy","medium","hard"])
    parser.add_argument("--variant", type=int, help="Índice de variante (0..n-1). Si se omite, aleatoria.")
    parser.add_argument("--heuristic", choices=["on","off"], help="on=MRV, off=básico.")
    parser.add_argument("--outdir", type=str, default="outputs")
    parser.add_argument("--fps", type=int, default=8)
    parser.add_argument("--maxframes", type=int, default=900)
    parser.add_argument("--record-every", type=int, default=5)
    parser.add_argument("--nogif", action="store_true", help="No generar GIF incluso si luego dices que sí.")
    args, _ = parser.parse_known_args()

    # 1) Dificultad
    nivel = args.level or pedir_dificultad()

    # 2) Variante
    total_variantes = len(PUZZLES[nivel]) if nivel in PUZZLES else 1
    idx_variante = args.variant if args.variant is not None else pedir_variante(total_variantes)

    # 3) Construir puzzle desde predefinidos
    puzzle = get_puzzle(nivel, variant=idx_variante)

    # 4) Heurística on/off
    usar_mrv = (args.heuristic == "on") if args.heuristic is not None else pedir_modo_heuristica()

    # 5) Carpeta de salida
    carpeta = Path(args.outdir)
    if not carpeta.is_absolute():
        carpeta = Path(__file__).resolve().parent / carpeta
    carpeta.mkdir(parents=True, exist_ok=True)

    # 6) Resolver y mostrar estadísticas (SIN GIF)
    print("\nResolviendo... (sin GIF por ahora)")
    estad = run_once(
        level=nivel,
        puzzle_s=puzzle,
        outputs_dir=carpeta,
        fps=args.fps,
        use_mrv=usar_mrv,
        maxframes=args.maxframes,
        record_every=args.record_every,
        make_gif=False
    )

    modo = "CON heurística (MRV)" if usar_mrv else "SIN heurística (básico)"
    print("\n=== ESTADÍSTICAS ===")
    print(f"Dificultad     : {nivel} | Variante: {('aleatoria' if idx_variante is None else idx_variante)} | Modo: {modo}")
    print(f"Solución       : {'OK' if estad.ok else 'Fallo'}")
    print(f"Tiempo (s)     : {estad.time_sec:.6f}")
    print(f"Nodos          : {estad.nodes}")
    print(f"Asignaciones   : {estad.assignments}")
    print(f"Retrocesos     : {estad.backtracks}")
    print(f"Dead-ends      : {estad.dead_ends}")
    print(f"Decisiones     : {estad.decisions}")
    print(f"Branching prom.: {estad.avg_branching:.3f}")
    print(f"Profundidad max: {estad.max_depth}")
    print(f"Frames capt.   : {estad.frames}")
    print(f"PNG (antes)    : {estad.before_png}")
    print(f"PNG (después)  : {estad.after_png}")

    # 7) Generar GIF si el usuario quiere
    if args.nogif:
        print("\n(No se generará GIF por --nogif)")
        return

    if pedir_generar_gif():
        # Ajuste suave si no hay heurística para que no se ponga eterno
        cada = args.record_every
        tope = args.maxframes
        if not usar_mrv:
            cada = max(cada, 10)
            tope = min(tope, 600)

        print("\nGenerando GIF... (se imprime progreso cada 100 frames)")
        estad2 = run_once(
            level=nivel,
            puzzle_s=puzzle,
            outputs_dir=carpeta,
            fps=args.fps,
            use_mrv=usar_mrv,
            maxframes=tope,
            record_every=cada,
            make_gif=True
        )
        print(f"GIF            : {estad2.gif}")
        print("Listo.")
    else:
        print("\nOmitido: no se generó GIF.")

if __name__ == "__main__":
    main()
