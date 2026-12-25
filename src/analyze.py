"""Análisis estadístico de los resultados de simulación."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.activities import ACTIVIDADES_POR_ID, IDS_ACTIVIDADES
from src.profiles import PERFILES


# ---------------------------------------------------------------------------
# Bootstrap e intervalos de confianza
# ---------------------------------------------------------------------------

def bootstrap_ci(
    muestra: np.ndarray,
    estadistico=np.mean,
    n_boot: int = 5000,
    alpha: float = 0.05,
    seed: int = 42,
) -> tuple[float, float, float]:
    """Devuelve (estimador, límite inferior, límite superior) al 95%."""
    rng = np.random.default_rng(seed)
    n = len(muestra)
    estimador = float(estadistico(muestra))
    replicas = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        replicas[i] = estadistico(muestra[idx])
    lo = float(np.quantile(replicas, alpha / 2))
    hi = float(np.quantile(replicas, 1 - alpha / 2))
    return estimador, lo, hi


def resumen_por_metrica(df: pd.DataFrame, metricas: list[str]) -> pd.DataFrame:
    """Tabla con media, IC 95%, desv. estándar y cuantiles por métrica."""
    filas = []
    for m in metricas:
        if m not in df.columns:
            continue
        x = df[m].to_numpy(dtype=float)
        est, lo, hi = bootstrap_ci(x)
        filas.append({
            "metrica": m,
            "media": est,
            "ic95_lo": lo,
            "ic95_hi": hi,
            "std": float(np.std(x, ddof=1)),
            "p25": float(np.quantile(x, 0.25)),
            "p50": float(np.quantile(x, 0.50)),
            "p75": float(np.quantile(x, 0.75)),
            "min": float(np.min(x)),
            "max": float(np.max(x)),
        })
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Comparación contra baseline aleatorio
# ---------------------------------------------------------------------------

def comparar_con_baseline(
    df_sim: pd.DataFrame,
    df_baseline: pd.DataFrame,
    metricas: list[str],
) -> pd.DataFrame:
    """Test t de Welch + Mann-Whitney para cada métrica."""
    filas = []
    for m in metricas:
        if m not in df_sim.columns or m not in df_baseline.columns:
            continue
        a = df_sim[m].to_numpy(dtype=float)
        b = df_baseline[m].to_numpy(dtype=float)
        t, p_t = stats.ttest_ind(a, b, equal_var=False)
        u, p_u = stats.mannwhitneyu(a, b, alternative="two-sided")
        # Tamaño del efecto (Cohen's d)
        s_pool = np.sqrt((np.var(a, ddof=1) + np.var(b, ddof=1)) / 2)
        d = (np.mean(a) - np.mean(b)) / s_pool if s_pool > 0 else 0.0
        filas.append({
            "metrica": m,
            "media_sim": float(np.mean(a)),
            "media_base": float(np.mean(b)),
            "delta": float(np.mean(a) - np.mean(b)),
            "pct_mejora": 100 * (np.mean(a) - np.mean(b)) / np.mean(b) if np.mean(b) else 0.0,
            "t_stat": float(t),
            "p_valor_t": float(p_t),
            "u_stat": float(u),
            "p_valor_u": float(p_u),
            "cohen_d": float(d),
        })
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Análisis de sensibilidad
# ---------------------------------------------------------------------------

def analisis_sensibilidad(
    mejor: dict[str, float],
    simular_fn,
    n_perturbaciones: int = 200,
    delta: float = 10.0,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Perturba cada crédito ±delta (uniforme) y evalúa el impacto sobre
    las métricas clave.
    """
    rng = np.random.default_rng(seed)
    filas = []
    for _ in range(n_perturbaciones):
        perturbado = {
            k: float(np.clip(v + rng.uniform(-delta, delta), 1, 100))
            for k, v in mejor.items()
        }
        fila = simular_fn(perturbado)
        filas.append({
            "suma_ejercicios": fila.get("suma_ejercicios", np.nan),
            "Barco_ejercicios": fila.get("Barco_ejercicios", np.nan),
            "Media_ejercicios": fila.get("Media_ejercicios", np.nan),
            "Brillante_ejercicios": fila.get("Brillante_ejercicios", np.nan),
            "Barco_memes": fila.get("Barco_memes", np.nan),
            "Barco_ferias": fila.get("Barco_ferias", np.nan),
        })
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Equidad: índice de Gini entre perfiles
# ---------------------------------------------------------------------------

def gini(x: np.ndarray) -> float:
    """Coeficiente de Gini (0 = perfecta igualdad, 1 = máxima desigualdad)."""
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return 0.0
    cum = np.cumsum(x)
    return float((n + 1 - 2 * np.sum(cum) / cum[-1]) / n)


def calcular_equidad(df: pd.DataFrame, metrica: str = "creditos") -> pd.Series:
    """Gini de créditos obtenidos entre los 3 perfiles, por simulación."""
    cols = [f"{p}_{metrica}" for p in PERFILES]
    cols = [c for c in cols if c in df.columns]
    return df[cols].apply(lambda row: gini(row.to_numpy()), axis=1)


# ---------------------------------------------------------------------------
# Valor educativo total
# ---------------------------------------------------------------------------

def valor_educativo_total(df: pd.DataFrame) -> pd.Series:
    """
    Suma ponderada de actividades realizadas por su peso educativo.
    Cada perfil contribuye igual.
    """
    if "valor_educativo" in df.columns:
        return df["valor_educativo"]
    # Resultados históricos: aproximación incompleta por categoría.
    pesos = {a.categoria: a.peso_educativo for a in ACTIVIDADES_POR_ID.values()}
    # Reconstruimos el valor a partir de los conteos por categoría
    # (CP, TC, Feria, Extra, Clase, Meme)
    mapa = {
        "ejercicios": pesos["CP"],
        "tc": pesos["TC"],
        "ferias": pesos["Feria"],
        "memes": pesos["Meme"],
    }
    total = pd.Series(0.0, index=df.index)
    for perfil in PERFILES:
        for sufijo, peso in mapa.items():
            col = f"{perfil}_{sufijo}"
            if col in df.columns:
                total += df[col] * peso
    return total

if __name__ == "__main__":
    import pathlib

    data_dir = pathlib.Path("data")
    df = pd.read_csv(data_dir / "resultados_simulacion.csv")

    # --- 1. Resumen con IC bootstrap ---
    metricas = [c for c in df.columns if c != "creditos" and df[c].dtype != object]
    resumen = resumen_por_metrica(df, metricas)
    resumen.to_csv(data_dir / "resumen_ic95.csv", index=False)
    print("\n=== Resumen con IC 95% ===")
    print(resumen.to_string(index=False))

    # --- 2. Equidad (Gini) ---
    equidad = calcular_equidad(df, "creditos")
    print(f"\nGini medio de créditos entre perfiles: {equidad.mean():.4f}")
    print(f"  IC95: [{bootstrap_ci(equidad.to_numpy())[1]:.4f}, "
          f"{bootstrap_ci(equidad.to_numpy())[2]:.4f}]")

    # --- 3. Valor educativo total ---
    vet = valor_educativo_total(df)
    print(f"\nValor educativo total medio: {vet.mean():.3f}")

    # Comparación descriptiva: mejor distribución frente al promedio de búsqueda.
    # No es una prueba inferencial independiente.
    mejor = df.iloc[0]
    comparacion = pd.DataFrame([
        {"metrica": m, "mejor": mejor[m], "media_busqueda": df[m].mean(),
         "delta": mejor[m] - df[m].mean()} for m in metricas
    ])
    comparacion.to_csv(data_dir / "comparacion_baseline.csv", index=False)
    print("\n=== Comparación descriptiva contra búsqueda aleatoria ===")
    print(comparacion.to_string(index=False))
