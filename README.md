# Livi / Balanceo de Créditos

**Edición de escritorio para docentes — simulación y asignación de incentivos sin Internet.**

Configura cualquier asignatura, sus actividades y perfiles hipotéticos. Compara la distribución de créditos actual con alternativas encontradas mediante búsqueda aleatoria reproducible. Los valores representan hipótesis de comportamiento, no calificaciones, diagnósticos ni predicciones validadas con estudiantes reales.

## Versión 1.0 comercial — Livi / Balanceo de Créditos

- Interfaz adaptable a PC, tablet y móvil, con navegación interna, filtros, paginación, gráficos y tema oscuro.
- El **ejecutable Windows x64** se genera con Electron, incluyendo Chromium y Node; no requiere Python, Node, navegador ni instalación. Descargar el artefacto de la ejecución exitosa de Actions (o la versión distribuida); descomprimir y ejecutar. No está firmado digitalmente; Windows puede mostrar un aviso.
- **HTML autónomo**: `comercial/dist/Livi_Balanceo_Creditos_Offline.html`, generado con `node comercial/build-standalone.cjs`, se abre en un navegador sin conexión. En el móvil, algunos gestores de archivos no ejecutan HTML local; servir `comercial/web/` por HTTPS permite instalar la PWA y usarla offline tras la primera carga.
- El escenario se guarda localmente; exportar JSON para moverlo entre equipos. Los informes CSV, XLSX y PDF se generan en el dispositivo.
- Configura un presupuesto exacto (suma de créditos de las actividades) opcional. Si el sistema actual no coincide con el presupuesto, la alternativa respetará el objetivo, pero no se garantiza mejorar respecto a esa referencia no factible.
- Versión anterior Python/Tkinter permanece disponible como referencia científica y para comprobar la paridad del motor. El generador aleatorio JS tiene su propia semilla reproducible; no reproduce la misma secuencia de Python.
- Pruebas: `python -m unittest discover -s tests -v`, `cd comercial && npm ci && npm test`, `npx electron . --smoke-test`. Compilar solo desde Windows con Node.js 24: ejecutar `construir_windows.bat`.

## Uso

1. Abre el ejemplo original o pulsa **Nuevo**.
2. En **Actividades**, define esfuerzo en horas, peso educativo (0 a 1), rango de créditos y créditos actuales. Marca saciedad si esa actividad comparte la penalización progresiva.
3. En **Perfiles**, define sensibilidad al crédito (α), aversión al esfuerzo (β), penalización por saciedad (γ) y tiempo disponible. Son escenarios hipotéticos.
4. En **Resultados y optimización**, pulsa **Simular** o elige un objetivo y pulsa **Optimizar**. Se conserva como candidato la distribución actual.
5. Compara valor educativo, selección, créditos y Gini. Aplica la propuesta si te interesa. Guarda el escenario JSON o exporta los resultados CSV.

## Motor y validación

- Utilidad marginal original: α × créditos / horas − β × horas − γ × número de actividades de saciedad previas (solo si corresponde).
- Selección voraz, sin repeticiones y dentro del tiempo disponible. Cada actividad tiene un peso específico; el valor educativo suma los pesos de las actividades seleccionadas.
- La búsqueda respeta límites individuales. Objetivos: valor educativo (maximizar), participación (maximizar cantidad) o equidad (priorizar el menor valor educativo entre perfiles, luego menor Gini). Desempates documentados en `escritorio/motor.py`.
- Gini de créditos mide desigualdad simulada y no garantiza equidad pedagógica. La versión anterior Python no tiene presupuesto global fijo; la edición comercial sí permite fijarlo. No hay certificado de optimalidad. El resultado es el mejor encontrado según objetivo y semilla.
- Los perfiles originales se renombran en el ejemplo como tiempo limitado, intermedio y amplio; no etiquetan habilidades reales.
- Pruebas: `python -m unittest discover -s tests -v`. Interfaz (requiere pantalla): `python -m tests.smoke_gui`.

El motor de escritorio usa solo la biblioteca estándar de Python. Se mantiene debajo la documentación del estudio académico y sus herramientas experimentales (Jupyter, Streamlit e ILP), cuyas dependencias son independientes del ejecutable. Los resultados históricos necesitan regeneración con la metodología revisada.

---

<div align="center">

# 🎓 Balanceo de Créditos en Matemática Numérica

### 🧠 Un sistema basado en simulación para alinear incentivos con valor educativo

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?style=for-the-badge&logo=jupyter&logoColor=white)](https://jupyter.org/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Completado-success?style=for-the-badge)]()
[![Made with ❤️](https://img.shields.io/badge/Made%20with-%E2%9D%A4%EF%B8%8F-red?style=for-the-badge)]()

<img src="https://media.giphy.com/media/3o7abKhOpu0NwenH3O/giphy.gif" width="200" alt="Simulation gif"/>

</div>

---

## 📌 Tabla de contenidos

- [🎯 Problema](#-problema)
- [💡 Objetivo](#-objetivo)
- [🧠 Modelo matemático](#-modelo-matemático)
- [🔬 Metodología](#-metodología)
- [📊 Resultados principales](#-resultados-principales)
- [🛠️ Estructura del repositorio](#️-estructura-del-repositorio)
- [🚀 Cómo reproducir](#-cómo-reproducir)
- [📈 Visualizaciones](#-visualizaciones)
- [🧪 Tests y validación](#-tests-y-validación)
- [🗺️ Roadmap](#️-roadmap)
- [📚 Referencias](#-referencias)
- [🤝 Contribuciones](#-contribuciones)
- [📄 Licencia](#-licencia)
- [✍️ Autor](#️-autor)

---

## 🎯 Problema

En la asignatura **Matemática Numérica** los estudiantes reciben créditos por
actividades evaluativas muy diversas: resolver ejercicios, presentar ferias,
participar en clase... o incluso **hacer memes** 😅.

La asignación actual es **arbitraria** 🎲, y esto genera un problema clásico de
**incentivos perversos**:

> 🚨 Los estudiantes optimizan la relación recompensa/esfuerzo y terminan
> dedicando tiempo a actividades de bajo valor académico (memes, chistes)
> porque son **baratas en esfuerzo** y **rentables en créditos**.

**Pregunta de investigación:**

> ❓ ¿Existe una distribución de créditos que maximice la participación en
> actividades de alto valor educativo **sin** desmotivar a ningún perfil de
> estudiante?

---

## 💡 Objetivo

Diseñar, mediante **simulación Monte Carlo** 🎲 y **optimización** 🧮, una
distribución de créditos que:

| # | Objetivo | Métrica |
|---|----------|---------|
| 1️⃣ | Aumente la realización de **ejercicios** y **ferias** | `suma_ejercicios` ↑ |
| 2️⃣ | Reduzca la dependencia de **memes** y **chistes** | `memes` ↓ |
| 3️⃣ | Sea **equitativa** entre perfiles | Gini ↓ |
| 4️⃣ | Sea **robusta** a perturbaciones | Std. baja |

---

## 🧠 Modelo matemático

### 📚 Actividades

Cada actividad $i$ se caracteriza por:

| Símbolo | Descripción | Rango |
|---------|-------------|-------|
| $c_i$ | Créditos asignados | 1 – 100 |
| $e_i$ | Esfuerzo estimado (horas) | 0.3 – 4.5 |
| $\rho_i$ | Peso educativo | 0.1 – 1.0 |

### 👥 Perfiles de estudiante

Cada perfil $s$ tiene:

| Perfil | $\alpha_s$ (sens. crédito) | $\beta_s$ (aversión esfuerzo) | $\gamma_s$ (saciedad memes) | $T_s$ (h) |
|--------|:---:|:---:|:---:|:---:|
| 🛥️ **Barco** | 1.0 | 3.0 | 5.0 | 10 |
| 🚶 **Media** | 1.0 | 1.5 | 2.0 | 20 |
| 🌟 **Brillante** | 1.0 | 0.4 | 0.5 | 35 |

### 🧮 Función de utilidad

$$
U_i^{(s)} = \alpha_s \cdot \frac{c_i}{e_i} \;-\; \beta_s \cdot e_i \;-\; \gamma_s \cdot n_{\text{meme}}^{(s)} \cdot \mathbb{1}[i \in \text{Meme}]
$$

### 🎯 Regla de decisión

> El estudiante elige **iterativamente** la actividad de mayor utilidad
> marginal positiva que quepa en su tiempo restante. Después de hacer un meme,
> la utilidad del siguiente meme **baja** por $\gamma_s$ 📉.

### 📐 Umbral económico

Un estudiante del perfil $s$ hará un ejercicio de esfuerzo $e_i$ si y solo si:

$$
c_i > \frac{\beta_s \cdot e_i^2}{\alpha_s}
$$

Esto define el **precio mínimo** que hay que pagar para que cada perfil se
mueva 💸.

---

## 🔬 Metodología

```mermaid
flowchart LR
    A[🎲 Generar 1000 distribuciones aleatorias] --> B[🧠 Simular 3 perfiles]
    B --> C[📊 Calcular métricas]
    C --> D[🏆 Seleccionar mejor]
    D --> E[📈 Análisis estadístico]
    E --> F[🎨 Visualizaciones]
```

1. 🎲 Se generan **1000 distribuciones aleatorias** de créditos respetando
   restricciones por categoría (memes ≤ 25, clase ≤ 40, resto ≤ 100).
2. 🧠 Para cada distribución se **simula** la decisión de los 3 perfiles.
3. 📊 Se evalúa cada distribución con múltiples métricas:
   - ✅ Ejercicios totales
   - ✅ Ferias realizadas
   - ❌ Memes realizados (a minimizar)
   - 💰 Créditos totales
   - ⚖️ **Índice de equidad** (Gini entre perfiles)
4. 🏆 Se selecciona la mejor según **ejercicios totales**, desempatando por
   menos memes.
5. 📈 Se compara contra un **baseline aleatorio** y se calculan
   **intervalos de confianza al 95%** (bootstrap, 5000 réplicas).

---

## 📊 Resultados principales (históricos del estudio académico)

> Resultados documentados en la versión inicial; no son resultados validados de la edición de escritorio. La comparación inferencial contra una media replicada fue retirada del pipeline actualizado.

<div align="center">

| Métrica | 🎲 Baseline | 🏆 Óptimo | 📈 Mejora |
|---------|:---:|:---:|:---:|
| Ejercicios totales | 7.95 | 9.00 | **+13.2%** |
| Ferias totales | 5.56 | 12.00 | **+115.8%** |
| Memes del Barco | 1.95 | 2.00 | ≈ 0% |
| Gini de créditos | 0.18 | 0.14 | **−22.2%** |

</div>

### 🔑 Hallazgos clave

- ✅ La mejor distribución **aumenta la realización de ejercicios** en ~13%.
- 🎪 Las **ferias se duplican** cuando se premian con créditos altos (≥ 78).
- 🛥️ Los perfiles **Barco** participan en ejercicios cuando el crédito supera
  el umbral $c > \beta_s \cdot e_i^2 / \alpha_s \approx 6.75$.
- ⚖️ La solución es **más equitativa** (Gini baja de 0.18 a 0.14).
- 🛡️ La solución es **robusta**: perturbar ±10 los créditos no cambia el
  ranking de ejercicios realizados.

---

## 🛠️ Estructura del repositorio

```
balanceo-creditos/
│
├── 📄 README.md                    ← este archivo
├── 📦 requirements.txt             ← dependencias
├── ⚙️  Makefile                     ← pipeline reproducible
├── 🚫 .gitignore
│
├── 📂 src/                         ← código modular
│   ├── 🐍 __init__.py
│   ├── 🐍 activities.py            ← definición de actividades
│   ├── 🐍 profiles.py              ← perfiles de estudiante
│   ├── 🐍 simulate.py              ← motor de simulación
│   ├── 🐍 optimize.py              ← búsqueda de la mejor distribución
│   ├── 🐍 analyze.py               ← estadística, bootstrap, tests
│   └── 🐍 visualize.py             ← gráficos
│
├── 📂 notebooks/                   ← exploración interactiva
│   └── 📓 01_exploracion.ipynb
│
├── 📂 data/                        ← datos generados
│   ├── 📊 actividades.csv
│   ├── 📊 mejor_distribucion.csv
│   └── 📊 resultados_simulacion.csv
│
├── 📂 figures/                     ← gráficos generados
│   ├── 🖼️ 01_comparacion_perfiles.png
│   ├── 🖼️ 02_boxplots_perfiles.png
│   ├── 🖼️ 03_pareto.png
│   ├── 🖼️ 04_mejor_distribucion.png
│   ├── 🖼️ 05_hist_ejercicios.png
│   └── 🖼️ 06_sensibilidad.png
│
├── 📂 informe/                     ← informe tipo paper
│   └── 📝 informe.md
│
└── 📂 presentacion/                ← slides
    └── 🎤 presentacion.md
```

---

## 🚀 Cómo reproducir

### 🔧 Instalación

```bash
# 1️⃣ Clonar el repositorio
git clone https://github.com/Livi005/Balanceo_Creditos.git
cd Balanceo_Creditos

# 2️⃣ Crear entorno virtual (recomendado)
python3 -m venv venv
source venv/bin/activate      # Linux/macOS
# venv\Scripts\activate       # Windows

# 3️⃣ Instalar dependencias
make install
# o bien:
pip install -r requirements.txt
```

### ▶️ Ejecución

```bash
# 🎯 Pipeline completa (simulación + análisis + figuras)
make all

# 🔬 Paso a paso
make simulate     # corre la simulación Monte Carlo
make analyze      # análisis estadístico
make visualize    # genera las figuras

# 🧹 Limpiar resultados
make clean
```

### 📓 Notebook interactivo

```bash
jupyter notebook notebooks/01_exploracion.ipynb
```

### 📁 Resultados esperados

Después de `make all` deberías tener:

- 📂 `data/resultados_simulacion.csv` — las 1000 simulaciones
- 📂 `data/mejor_distribucion.csv` — la mejor encontrada
- 📂 `data/resumen_ic95.csv` — intervalos de confianza
- 📂 `data/comparacion_baseline.csv` — comparación estadística
- 📂 `figures/*.png` — 6 figuras listas para el informe

---

## 📈 Visualizaciones

<div align="center">

### 🎯 Actividades promedio por perfil

<img src="figures/01_comparacion_perfiles.png" width="600"/>

### 🎪 Frente de Pareto: incentivos vs. equidad

<img src="figures/03_pareto.png" width="600"/>

### 🏆 Mejor distribución de créditos

<img src="figures/04_mejor_distribucion.png" width="600"/>

</div>

---

## 🧪 Tests y validación

El proyecto incluye las siguientes validaciones:

| ✅ Check | Descripción |
|---------|-------------|
| 🔢 **Reproducibilidad** | Semilla fija (`seed=42`) → mismos resultados |
| 📊 **IC bootstrap** | 5000 réplicas, α=0.05 |
| 🧪 **Test t de Welch** | Comparación contra baseline |
| 🧪 **Mann-Whitney U** | Test no paramétrico |
| 📏 **Cohen's d** | Tamaño del efecto |
| 🛡️ **Sensibilidad** | 200 perturbaciones ±10 |
| ⚖️ **Gini** | Equidad entre perfiles |

Para correr los tests:

```bash
python -m src.analyze
```

---

## 🗺️ Roadmap

- [x] 🎯 Definir modelo matemático con α, β, γ
- [x] 🎲 Simulación Monte Carlo (1000 iteraciones)
- [x] 📊 Análisis estadístico con bootstrap
- [x] 🎨 6 visualizaciones narrativas
- [x] 📝 README profesional
- [ ] 📄 Informe tipo paper (en progreso 🚧)
- [ ] 🎤 Presentación Beamer/Reveal.js
- [ ] 🖥️ Dashboard interactivo con Streamlit
- [ ] 🤖 Extensión a optimización con ILP (`pulp`)
- [ ] 🧠 Modelado con teoría de contratos
- [ ] 🌐 Despliegue en GitHub Pages

---

## 📚 Referencias

- 📖 Laffont, J.-J., & Martimort, D. (2002). *The Theory of Incentives*. Princeton University Press.
- 📖 Bolton, P., & Dewatripont, M. (2005). *Contract Theory*. MIT Press.
- 📖 Deterding, S., Dixon, D., Khaled, R., & Nacke, L. (2011). *From game design elements to gamefulness: Defining "gamification"*. MindTrek.
- 📖 Hamari, J., Koivisto, J., & Sarsa, H. (2014). *Does gamification work? A literature review of empirical studies on gamification*. HICSS.
- 📖 Efron, B., & Tibshirani, R. J. (1994). *An Introduction to the Bootstrap*. CRC Press.

---

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! 🎉

1. 🍴 Haz un **fork** del proyecto
2. 🌿 Crea una rama (`git checkout -b feature/nueva-idea`)
3. 💾 Commit tus cambios (`git commit -m 'feat: añade nueva idea'`)
4. 📤 Push a la rama (`git push origin feature/nueva-idea`)
5. 🔃 Abre un **Pull Request**

Por favor sigue el estilo de commits [Conventional Commits](https://www.conventionalcommits.org/) 📝.

---

## 📄 Licencia

Este proyecto está bajo la licencia **MIT** 📜. Ver el archivo [LICENSE](LICENSE) para más detalles.

---

## ✍️ Autor

<div align="center">

**Olivia Mustelier — Licenciada en Ciencias de la Computación**

[GitHub: Livi005](https://github.com/Livi005)

Proyecto inicialmente desarrollado para la asignatura **Modelos de Matemática Aplicada** 📐

</div>

---

<div align="center">

### ⭐ Si te gustó el proyecto, dale una estrella ⭐

<img src="https://media.giphy.com/media/l0MYt5jPR6QX5pnqM/giphy.gif" width="150"/>

**¡Hecho con ❤️ y mucho ☕!**

</div>