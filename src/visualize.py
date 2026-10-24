"""Gráficos del informe."""

from __future__ import annotations

import pathlib

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.profiles import PERFILES

FIG = pathlib.Path("figures")
FIG.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid", context="talk")


# ---------------------------------------------------------------------------
# 1. Comparación de perfiles (barras agrupadas)
# ---------------------------------------------------------------------------

def grafico_comparacion_perfiles(df: pd.DataFrame) -> None:
    resumen = {}
    for p in PERFILES:
        resumen[p] = [
            df[f"{p}_ejercicios"].mean(),
            df[f"{p}_ferias"].mean(),
            df[f"{p}_memes"].mean(),
        ]
    df_plot = pd.DataFrame(resumen, index=["Ejercicios", "Ferias", "Memes"])
    ax = df_plot.plot(kind="bar", figsize=(10, 6), width=0.75)
    ax.set_title("Actividades promedio por perfil")
    ax.set_ylabel("Cantidad promedio")
    ax.set_xlabel("")
    ax.legend(title="Perfil")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(FIG / "01_comparacion_perfiles.png", dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# 2. Boxplots por perfil
# ---------------------------------------------------------------------------

def grafico_boxplots(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    for ax, p in zip(axes, PERFILES):
        sns.boxplot(
            data=df[[f"{p}_ejercicios", f"{p}_ferias", f"{p}_memes"]],
            ax=ax,
        )
        ax.set_title(f"Perfil: {p}")
        ax.set_ylabel("Cantidad")
    plt.tight_layout()
    plt.savefig(FIG / "02_boxplots_perfiles.png", dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# 3. Pareto: ejercicios vs equidad
# ---------------------------------------------------------------------------

def grafico_pareto(df: pd.DataFrame) -> None:
    from src.analyze import calcular_equidad
    df = df.copy()
    df["gini"] = calcular_equidad(df, "creditos")
    fig, ax = plt.subplots(figsize=(10, 7))
    sc = ax.scatter(
        df["suma_ejercicios"],
        df["gini"],
        c=df["Barco_memes"],
        cmap="viridis",
        alpha=0.6,
        edgecolor="k",
        linewidth=0.3,
    )
    plt.colorbar(sc, label="Memes del perfil Barco")
    ax.set_xlabel("Ejercicios totales (3 perfiles)")
    ax.set_ylabel("Gini de créditos (menor = más equitativo)")
    ax.set_title("Frente de Pareto: incentivos vs. equidad")
    mejor = df.sort_values(
        by=["suma_ejercicios", "Barco_memes"], ascending=[False, True]
    ).iloc[0]
    ax.scatter(
        mejor["suma_ejercicios"], mejor["gini"],
        s=200, marker="*", color="red", zorder=10, label="Mejor",
    )
    ax.legend()
    plt.tight_layout()
    plt.savefig(FIG / "03_pareto.png", dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# 4. Heatmap de la mejor distribución
# ---------------------------------------------------------------------------

def grafico_heatmap_mejor(mejor: dict[str, float]) -> None:
    from src.activities import ACTIVIDADES_POR_ID
    df = pd.DataFrame(
        [(k, v, ACTIVIDADES_POR_ID[k].categoria) for k, v in mejor.items()],
        columns=["Actividad", "Créditos", "Categoría"],
    ).sort_values("Créditos", ascending=False)
    plt.figure(figsize=(10, 8))
    sns.barplot(
        data=df, y="Actividad", x="Créditos", hue="Categoría",
        dodge=False, palette="Set2",
    )
    plt.title("Mejor distribución de créditos")
    plt.tight_layout()
    plt.savefig(FIG / "04_mejor_distribucion.png", dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# 5. Distribución del total de ejercicios (histograma)
# ---------------------------------------------------------------------------

def grafico_hist_ejercicios(df: pd.DataFrame) -> None:
    plt.figure(figsize=(10, 6))
    sns.histplot(df["suma_ejercicios"], bins=15, kde=True)
    plt.axvline(
        df["suma_ejercicios"].max(), color="red", linestyle="--",
        label=f"Máximo = {df['suma_ejercicios'].max()}",
    )
    plt.xlabel("Ejercicios totales (3 perfiles)")
    plt.ylabel("Frecuencia")
    plt.title("Distribución del total de ejercicios en 1000 simulaciones")
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG / "05_hist_ejercicios.png", dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# 6. Sensibilidad
# ---------------------------------------------------------------------------

def grafico_sensibilidad(df_sens: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.histplot(df_sens["suma_ejercicios"], bins=20, kde=True, ax=axes[0])
    axes[0].set_title("Sensibilidad: ejercicios totales (±10 créditos)")
    axes[0].set_xlabel("Ejercicios totales")
    sns.histplot(df_sens["Barco_memes"], bins=15, kde=True, ax=axes[1], color="orange")
    axes[1].set_title("Sensibilidad: memes del Barco")
    axes[1].set_xlabel("Memes")
    plt.tight_layout()
    plt.savefig(FIG / "06_sensibilidad.png", dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# 7. Comparación greedy vs. ILP
# ---------------------------------------------------------------------------

def grafico_greedy_vs_ilp(df_comp: pd.DataFrame) -> None:
    """Barras agrupadas: media greedy vs. media ILP por métrica."""
    df = df_comp.copy()  # incluir todas las métricas

    x = np.arange(len(df))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(x - width / 2, df["greedy_media"], width, label="Greedy", color="#f39c12")
    ax.bar(x + width / 2, df["ilp_media"], width, label="ILP", color="#27ae60")

    ax.set_xticks(x)
    ax.set_xticklabels(df["metrica"])
    ax.set_ylabel("Media (3 perfiles)")
    ax.set_title("Greedy vs. ILP: comparación de métodos de decisión")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIG / "07_greedy_vs_ilp.png", dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    df = pd.read_csv("data/resultados_simulacion.csv")
    grafico_comparacion_perfiles(df)
    grafico_boxplots(df)
    grafico_pareto(df)
    grafico_hist_ejercicios(df)

    # Comparación greedy vs ILP (si existe el CSV)
    comp_path = pathlib.Path("data/comparacion_greedy_ilp.csv")
    if comp_path.exists():
        df_comp = pd.read_csv(comp_path)
        grafico_greedy_vs_ilp(df_comp)

    print("✅ Figuras generadas en figures/")