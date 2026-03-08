# Práctica 1 – Búsqueda a Ciegas

**Materia:** Inteligencia Artificial · ESCOM-IPN  
**Fecha de entrega:** 10 de marzo de 2025

[![CI – Busqueda a Ciegas](https://github.com/TU-USUARIO/practica1-busqueda-ciegas/actions/workflows/ci.yml/badge.svg)](https://github.com/TU-USUARIO/practica1-busqueda-ciegas/actions)

---

## Descripción

Implementación de los algoritmos de búsqueda ciega **DFS** (Depth-First Search) y **BFS** (Breadth-First Search) aplicados a tres problemas clásicos de Inteligencia Artificial:

| Problema | Descripción |
|---|---|
| 🌀 Laberintos | Generación procedural y resolución para tamaños 10×10, 20×20 y 50×50 |
| 🫙 Jarras | Medición exacta de agua con dos recipientes de capacidades arbitrarias |
| 🔢 8-Puzzle | Rompecabezas de 3×3 con fichas deslizantes, tres niveles de dificultad |

Para cada combinación se miden: **tiempo de ejecución**, **nodos explorados** y **memoria pico**.

---

## Estructura del proyecto

```
practica1/
├── main.py                    ← Interfaz gráfica (tkinter)
├── algorithms/
│   ├── __init__.py
│   └── search.py              ← DFS y BFS genéricos + métricas
├── problems/
│   ├── __init__.py
│   ├── maze.py                ← Generador de laberintos + solvers
│   ├── jugs.py                ← Problema de las jarras
│   └── puzzle8.py             ← 8-Puzzle
├── tests/
│   ├── __init__.py
│   └── test_algorithms.py     ← 22 tests automatizados
├── Dockerfile
├── docker-compose.yml
└── .github/
    └── workflows/
        └── ci.yml             ← GitHub Actions (tests + lint + docker)
```

---

## Requisitos

- Python **3.11+**
- `tkinter` (incluido en la mayoría de instalaciones de Python)
- No requiere dependencias externas

---

## Ejecución

### Opción 1 – Python directo

```bash
# Clonar el repositorio
git clone https://github.com/TU-USUARIO/practica1-busqueda-ciegas.git
cd practica1-busqueda-ciegas

# Ejecutar la interfaz gráfica
python main.py
```

### Opción 2 – Docker (tests headless)

```bash
# Construir la imagen
docker build -t practica1 .

# Ejecutar los tests
docker run --rm practica1

# Ejecutar con docker-compose
docker-compose up tests
```

### Opción 3 – Docker con GUI (Linux con X11)

```bash
xhost +local:docker
docker-compose up gui
```

---

## Tests

El proyecto incluye **22 tests automatizados** que verifican:

- Correctitud de DFS y BFS en grafos simples
- Detección de casos sin solución
- Resolución correcta de los tres problemas
- Optimalidad de BFS frente a DFS
- Validez de cada paso en los caminos encontrados
- Métricas de rendimiento no negativas

```bash
# Ejecutar localmente
python -m pytest tests/ -v

# Ver resumen
python -m pytest tests/ -v --tb=short
```

---

## Uso de la interfaz gráfica

### Pestaña Laberintos
1. Seleccionar **tamaño** (10, 20 o 50)
2. Elegir **algoritmo** (DFS, BFS o Ambos)
3. Clic en **Generar laberinto**
4. Clic en **Resolver**
5. Usar **+** / **−** o `Ctrl+Rueda` para hacer zoom
6. Scroll con la rueda del mouse para navegar
7. Botón **Ajustar** para que el laberinto quepa en la ventana

**Leyenda de colores:**
- 🟢 Verde = Inicio (S)
- 🔴 Rojo = Fin (E)  
- 🟣 Morado = Camino DFS
- 🟠 Naranja = Camino BFS
- 🟡 Amarillo = Coincidencia ambos

### Pestaña Jarras
1. Configurar capacidades y objetivo
2. Resolver con DFS o BFS
3. Navegar paso a paso con ◀ / ▶
4. La jarra se llena/vacía visualmente

### Pestaña 8-Puzzle
1. Seleccionar dificultad (Fácil / Media / Difícil)
2. Elegir algoritmo
3. Clic en **Resolver**
4. Navegar los movimientos con ◀ / ▶

---

## Integración Continua (GitHub Actions)

El workflow `.github/workflows/ci.yml` se ejecuta automáticamente en cada **push** y **pull request** a `main`/`master` y realiza:

1. **Tests** en Python 3.11 y 3.12
2. **Lint** con flake8
3. **Build** de la imagen Docker y ejecución de tests dentro del contenedor

---

## Resultados de rendimiento

### Laberintos

| Tamaño | Algoritmo | Nodos | Tiempo (ms) | Memoria (KB) | Pasos |
|--------|-----------|-------|-------------|--------------|-------|
| 10×10 | DFS | 201 | 2.01 | 33.02 | 94 |
| 10×10 | BFS | 102 | 0.88 | 17.13 | 94 |
| 20×20 | DFS | 799 | 35.52 | 104.62 | 262 |
| 20×20 | BFS | 447 | 4.46 | 74.04 | 262 |
| 50×50 | DFS | 4,297 | 67.36 | 862.77 | 1,946 |
| 50×50 | BFS | 3,983 | 67.52 | 555.49 | 1,946 |

### Jarras (4L, 3L → objetivo 2L)

| Algoritmo | Nodos | Tiempo (ms) | Pasos |
|-----------|-------|-------------|-------|
| DFS | 14 | 0.19 | 5 |
| BFS | 10 | 0.14 | 4 |

### 8-Puzzle (configuración fácil)

| Algoritmo | Nodos | Tiempo (ms) | Memoria (KB) | Pasos |
|-----------|-------|-------------|--------------|-------|
| DFS | 2,918 | 77.56 | 334.37 | 28 |
| BFS | 7 | 0.25 | 4.21 | 2 |

---

## Licencia

Uso académico – ESCOM-IPN 2025
