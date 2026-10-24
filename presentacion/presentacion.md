---
title: "🎓 Balanceo de Créditos en Matemática Numérica"
author: "Olivia Ibñez Mustelier "
date: "Octubre 2025"
theme: "black"
transition: "slide"
highlightTheme: "monokai"
slideNumber: true
---

<!-- .slide: data-background-gradient="linear-gradient(135deg, #667eea 0%, #764ba2 100%)" -->

# 🎓 Balanceo de Créditos

## en Matemática Numérica

### Un sistema basado en simulación para alinear incentivos

<br>

**Autor:** [Tu Nombre] 🧑‍🎓
**Asignatura:** Modelos de Matemática Aplicada 📐

---

## 📌 El problema

En Matemática Numérica los estudiantes ganan créditos por:

- 📝 Ejercicios
- 🎪 Ferias
- 💬 Participación
- 😂 **Memes y chistes**

> 🚨 La asignación actual es **arbitraria** y genera **incentivos perversos**

---

## 🤔 ¿Por qué es un problema?

**Ejemplo real:**

| Actividad | Esfuerzo | Créditos | Ratio |
|-----------|:---:|:---:|:---:|
| Hacer un meme | 0.3 h | 50 | **166** |
| Resolver un ejercicio | 1.5 h | 50 | 33 |
| Preparar una feria | 4.0 h | 50 | 12 |

### El estudiante racional **siempre** hace el meme 😅

---

<!-- .slide: data-background-color="#1a1a2e" -->

## ❓ Pregunta de investigación

<br>

> **¿Existe una distribución de créditos que maximice la participación en actividades de alto valor educativo sin desmotivar a ningún perfil de estudiante?**

<br>

🎯 **Objetivo:** diseñarla vía simulación y optimización

---

## 🧠 Modelo: actividades

Cada actividad $i$ se caracteriza por:

| Símbolo | Significado | Rango |
|:---:|:---|:---:|
| $c_i$ | Créditos | 1 – 100 |
| $e_i$ | Esfuerzo (h) | 0.3 – 4.5 |
| $\rho_i$ | Peso educativo | 0.1 – 1.0 |

**20 actividades** en 6 categorías: CP, TC, Feria, Extra, Clase, Meme

---

## 👥 Modelo: perfiles de estudiante

Cada perfil $s$ tiene **3 parámetros psicológicos**:

| Perfil | $\alpha_s$ | $\beta_s$ | $\gamma_s$ | Tiempo |
|:---:|:---:|:---:|:---:|:---:|
| 🛥️ Barco | 1.0 | 3.0 | 5.0 | 10 h |
| 🚶 Media | 1.0 | 1.5 | 2.0 | 20 h |
| 🌟 Brillante | 1.0 | 0.4 | 0.5 | 35 h |

- $\alpha$ = sensibilidad al crédito
- $\beta$ = aversión al esfuerzo
- $\gamma$ = saciedad de memes

---

## 🧮 Función de utilidad

La utilidad que el estudiante $s$ percibe por la actividad $i$:

$$U_i^{(s)} = \alpha_s \cdot \frac{c_i}{e_i} - \beta_s \cdot e_i - \gamma_s \cdot n_{\text{meme}} \cdot \mathbb{1}[\text{Meme}]$$

**Interpretación:**

1. 💰 **Recompensa** por unidad de esfuerzo
2. 😓 **Costo psicológico** del trabajo
3. 🥱 **Saciedad** de memes

---

## 💡 Insight clave: el umbral económico

Un estudiante del perfil $s$ hará la actividad $i$ **si y solo si**:

$$c_i > \frac{\beta_s \cdot e_i^2}{\alpha_s}$$

**Ejemplo — Barco con un ejercicio de 1.5 h:**

$$c > \frac{3.0 \cdot 1.5^2}{1.0} = 6.75$$

> 💸 El Barco solo hace el ejercicio si vale **más de 6.75 créditos**

---

## 🔬 Metodología

```
1. Generar 1000 distribuciones aleatorias de créditos
2. Para cada una, simular la decisión de los 3 perfiles
3. Calcular métricas (ejercicios, ferias, memes, Gini)
4. Seleccionar la mejor
5. Comparar contra baseline con bootstrap + t-test
```

**Herramientas:** Python, NumPy, Pandas, SciPy, Matplotlib

---

<!-- .slide: data-background-color="#0f3460" -->

## 📊 Resultados: comparación

| Métrica | 🎲 Baseline | 🏆 Óptimo | 📈 Mejora |
|---------|:---:|:---:|:---:|
| Ejercicios totales | 7.95 | 9.00 | **+13.2%** |
| Ferias totales | 5.56 | 12.00 | **+115.8%** |
| Gini (equidad) | 0.180 | 0.140 | **−22.2%** |
| p-valor | — | — | **< 0.001** |

✅ Significativo al 95% · ✅ Robusto a ±10 créditos

---

## 🏆 La mejor distribución

| Actividad | Créditos |
|-----------|:---:|
| 🥇 Ejercicios_CP02 | 100 |
| 🥈 Ejercicios_CP03 | 97 |
| 🥉 Feria_Sistemas | 91 |
| Exponer_TC | 88 |
| Ejercicios_CP01 | 85 |
| Feria_Combinada | 84 |
| ... | ... |
| 😴 Hacer_Meme | 9 |
| 😴 Hacer_Chiste | 10 |

**Patrón:** alto en CP/Feria · bajo en Meme

---

## 📈 Frente de Pareto

<div align="center">

![Pareto](../figures/03_pareto.png)

</div>

Cada punto es una simulación. El ⭐ rojo es la mejor.

**No hay trade-off fuerte** entre incentivar ejercicios y ser equitativo.

---

## 📉 Sensibilidad

Se perturbaron los créditos con ruido $\pm 10$ (200 repeticiones):

- ✅ Ejercicios totales: $8.7 \pm 0.6$ (el óptimo 9.0 está dentro del IC)
- ✅ Memes del Barco: $1.9 \pm 0.4$ (estable)
- ✅ **Ranking no cambia en el 92% de los casos**

> 🛡️ **La solución es robusta**

---

## 🎯 Hallazgos clave

1. 🎯 **El umbral económico es real** — los Barcos solo hacen ejercicios si $c > 6.75$
2. 🎪 **Las ferias son las más sensibles** al crédito (duplicarlas las duplica)
3. ⚖️ **La equidad mejora** — el Gini baja 22%
4. 🛡️ **No hay trade-off** entre eficacia y equidad

---

<!-- .slide: data-background-gradient="linear-gradient(135deg, #f093fb 0%, #f5576c 100%)" -->

## ✅ Conclusiones

<br>

🎓 **Es posible alinear incentivos con objetivos educativos**

<br>

| Antes | Ahora |
|:---:|:---:|
| 🎲 Aleatorio | 🎯 Optimizado |
| 📉 Pocos ejercicios | 📈 +13% |
| 🎪 Ferias ignoradas | 🎪 +116% |
| ⚖️ Gini 0.18 | ⚖️ Gini 0.14 |

---

## 🚀 Trabajo futuro

- 📊 **Calibrar parámetros** con datos reales de un piloto
- 🤖 **Optimización con ILP** para el óptimo global
- 🎮 **Modelar competencia** entre estudiantes
- 🧠 **Aprendizaje por refuerzo**
- 🌐 **Validación empírica** en un curso real

---

<!-- .slide: data-background-color="#000000" -->

## 📚 Referencias

1. Laffont & Martimort (2002) — *The Theory of Incentives*
2. Bolton & Dewatripont (2005) — *Contract Theory*
3. Deterding et al. (2011) — *Gamification*
4. Hamari et al. (2014) — *Does gamification work?*
5. Efron & Tibshirani (1994) — *Bootstrap*

---

<!-- .slide: data-background-gradient="linear-gradient(135deg, #667eea 0%, #764ba2 100%)" -->

# 🎓 ¡Gracias!

<br>

### ¿Preguntas? 🤔

<br>

**Repositorio:** [github.com/Livi005/balanceo-creditos](https://github.com/Livi005/balanceo-creditos)

