# 🧩 Sudoku MRV — Resolución con visualización y estadísticas

Pequeño proyecto de consola para **resolver Sudokus predefinidos** y comparar la resolución **con** y **sin** la heurística **MRV** (*Minimum Remaining Values*).  
Genera **PNG antes/después** y, si lo deseas, un **GIF** del proceso de solución; además reporta **estadísticas detalladas** del backtracking. El flujo completo, los parámetros de ejecución y las preguntas interactivas están definidos en `cli.py`. :contentReference[oaicite:0]{index=0}

---

## ✨ Características

- **Modos de resolución:**  
  - **MRV**: elige la celda con **menos candidatos** para reducir la búsqueda. :contentReference[oaicite:1]{index=1}  
  - **Básico**: toma la **primera celda vacía** en orden de lectura. :contentReference[oaicite:2]{index=2}
- **Visualización:**
  - **PNG “Antes”** resaltando la primera celda que atacará la heurística, y **PNG “Después”** con la solución. :contentReference[oaicite:3]{index=3}
  - **GIF** del proceso con muestreo para evitar archivos enormes (usa `matplotlib` en backend *Agg* e `imageio`). :contentReference[oaicite:4]{index=4}
- **Estadísticas del solver:** tiempo, nodos, asignaciones, retrocesos, *dead-ends*, decisiones, *branching* promedio y profundidad máxima. :contentReference[oaicite:5]{index=5}

---

## 🗂️ Estructura del proyecto
<img width="483" height="194" alt="image" src="https://github.com/user-attachments/assets/16f93af5-35ef-4cf8-a31e-d1c377974fbf" />

- `cli.py`: coordina la ejecución (pregunta nivel/variante, heurística, genera salidas). :contentReference[oaicite:6]{index=6}  
- `grid.py`: representa el tablero y calcula candidatos válidos por celda (fila, columna y caja 3×3). :contentReference[oaicite:7]{index=7}  
- `heuristics.py`: MRV vs básico para seleccionar la próxima celda a resolver. :contentReference[oaicite:8]{index=8}  
- `puzzles.py`: provee Sudokus predefinidos y selector por variante. :contentReference[oaicite:9]{index=9}  
- `solver.py`: backtracking con registro de pasos y métricas, y orquestación de PNG/GIF. :contentReference[oaicite:10]{index=10}  
- `visualize.py`: renderiza el tablero y arma el GIF con `imageio` usando un solo `Figure` reutilizable. :contentReference[oaicite:11]{index=11}

---

## 🔧 Requisitos

- **Python 3.9+**
- Dependencias (archivo `requirements.txt` incluido):
  ```txt
  matplotlib==3.10.7
  imageio==2.37.0

Instalación:

# desde la raíz del proyecto
python -m pip install -r requirements.txt

# 🚀 Cómo ejecutar
# modo interactivo
python cli.py
