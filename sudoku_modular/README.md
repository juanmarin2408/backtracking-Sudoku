
# Sudoku Modular (simple, con buenas prácticas)

Este proyecto separa el código en módulos claros (grid, heuristics, solver, visualize, puzzles, cli) e incluye:
- **PNG antes y después** de resolver (la imagen "antes" resalta la primera celda elegida por la heurística).
- **GIF del proceso** (asignaciones y retrocesos).
- **Comparación** con MRV y sin MRV mediante `--compare`.

## Estructura
```
sudoku_modular/
├── sudoku_mod/
│   ├── __init__.py
│   ├── puzzles.py
│   ├── grid.py
│   ├── heuristics.py
│   ├── solver.py
│   └── cli.py
├── outputs/
└── README.md
```

## Uso
```bash
python -m sudoku_mod.cli --level medium             # MRV
python -m sudoku_mod.cli --level medium --compare   # MRV vs básico
```

Los archivos se guardan en `outputs/`.
