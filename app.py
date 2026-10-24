"""
🎓 Dashboard interactivo: Balanceo de Créditos en Matemática Numérica.

Ejecutar con:
    python -m streamlit run app.py
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Añadir el directorio raíz al path para importar src/
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from src.activities import ACTIVIDADES, ACTIVIDADES_POR_ID
from src.profiles import PERFILES
from src.simulate import resumir_seleccion, simular_estudiante

# ---------------------------------------------------------------------------
# Configuración de la página
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="🎓 Balanceo de Créditos",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Cargar la mejor distribución encontrada (si existe)
# ---------------------------------------------------------------------------

MEJOR_CSV = ROOT / "data" / "mejor_distribucion.csv"


def cargar_mejor_distribucion() -> dict[str, int]:
    if MEJOR_CSV.exists():
        df = pd.read_csv(MEJOR_CSV)
        return dict(zip(df["Actividad"], df["Créditos Asignados"]))
    return {a.id: 50 for a in ACTIVIDADES}


VALORES_INICIALES = cargar_mejor_distribucion()

# ---------------------------------------------------------------------------
# Estado de la sesión
# ---------------------------------------------------------------------------
# Usamos una "version key" que cambia al presionar Reset/Aleatorio.
# Al cambiar la key, los sliders se regeneran con el nuevo valor.

if "version" not in st.session_state:
    st.session_state.version = 0

if "creditos" not in st.session_state:
    st.session_state.creditos = VALORES_INICIALES.copy()


def reset_creditos():
    st.session_state.creditos = VALORES_INICIALES.copy()
    st.session_state.version += 1


def creditos_aleatorios():
    rng = random.Random()
    st.session_state.creditos = {a.id: rng.randint(1, 100) for a in ACTIVIDADES}
    st.session_state.version += 1


# ---------------------------------------------------------------------------
# Sidebar: sliders por categoría
# ---------------------------------------------------------------------------

st.sidebar.title("⚙️ Configuración")
st.sidebar.markdown(
    "Ajusta los créditos de cada actividad y mira cómo cambia el comportamiento "
    "de los estudiantes."
)

col_reset, col_random = st.sidebar.columns(2)
with col_reset:
    if st.button("🔄 Reset", use_container_width=True):
        reset_creditos()
        st.rerun()

with col_random:
    if st.button("🎲 Aleatorio", use_container_width=True):
        creditos_aleatorios()
        st.rerun()

st.sidebar.markdown("---")

# Agrupar sliders por categoría
CATEGORIAS = {
    "📝 Ejercicios CP": "CP",
    "📚 Trabajos de curso": "TC",
    "🎪 Ferias": "Feria",
    "📦 Tareas extra": "Extra",
    "💬 Clase": "Clase",
    "😄 Lúdicas": "Meme",
}

# La version key obliga a Streamlit a recrear los sliders con nuevos defaults
v = st.session_state.version

for nombre, cat in CATEGORIAS.items():
    with st.sidebar.expander(nombre, expanded=(cat == "CP")):
        for act in ACTIVIDADES:
            if act.categoria == cat:
                nuevo_valor = st.slider(
                    act.nombre,
                    min_value=1,
                    max_value=100,
                    value=int(st.session_state.creditos.get(act.id, 50)),
                    step=1,
                    key=f"slider_{act.id}_v{v}",
                )
                st.session_state.creditos[act.id] = nuevo_valor

# ---------------------------------------------------------------------------
# Simulación en vivo
# ---------------------------------------------------------------------------


def simular_todos(creditos: dict[str, int]) -> dict[str, dict]:
    rng = random.Random(42)
    resultados = {}
    for nombre, perfil in PERFILES.items():
        seleccion = simular_estudiante(perfil, creditos, rng, ruido=0.0)
        resultados[nombre] = resumir_seleccion(seleccion, creditos)
        resultados[nombre]["seleccionadas"] = seleccion
    return resultados


resultados = simular_todos(st.session_state.creditos)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.title("🎓 Balanceo de Créditos — Dashboard Interactivo")
st.markdown(
    "Ajusta los créditos en la barra lateral y observa **en tiempo real** "
    "cómo cambian las decisiones de los tres perfiles de estudiante."
)

st.markdown("---")

# ---------------------------------------------------------------------------
# KPIs globales
# ---------------------------------------------------------------------------

ej_total = sum(r["ejercicios"] for r in resultados.values())
fe_total = sum(r["ferias"] for r in resultados.values())
me_total = sum(r["memes"] for r in resultados.values())
cr_total = sum(r["creditos"] for r in resultados.values())

k1, k2, k3, k4 = st.columns(4)
k1.metric("📝 Ejercicios totales", ej_total)
k2.metric("🎪 Ferias totales", fe_total)
k3.metric("😄 Memes totales", me_total)
k4.metric("💰 Créditos totales", cr_total)

st.markdown("---")

# ---------------------------------------------------------------------------
# Tarjetas por perfil
# ---------------------------------------------------------------------------

st.subheader("👥 Comportamiento por perfil")

cols = st.columns(3)
ICONOS = {"Barco": "🛥️", "Media": "🚶", "Brillante": "🌟"}

for col, (nombre, res) in zip(cols, resultados.items()):
    with col:
        st.markdown(f"### {ICONOS[nombre]} {nombre}")
        st.metric("Total actividades", res["total"])
        st.metric("📝 Ejercicios", res["ejercicios"])
        st.metric("🎪 Ferias", res["ferias"])
        st.metric("😄 Memes", res["memes"])
        st.metric("💰 Créditos", res["creditos"])

st.markdown("---")

# ---------------------------------------------------------------------------
# Gráfico comparativo (Plotly)
# ---------------------------------------------------------------------------

st.subheader("📊 Comparación visual")

fig = go.Figure()
categorias = ["Ejercicios", "Ferias", "Memes"]
mapa_keys = ["ejercicios", "ferias", "memes"]

for nombre, res in resultados.items():
    fig.add_trace(
        go.Bar(
            name=f"{ICONOS[nombre]} {nombre}",
            x=categorias,
            y=[res[k] for k in mapa_keys],
            text=[res[k] for k in mapa_keys],
            textposition="outside",
        )
    )

fig.update_layout(
    barmode="group",
    height=450,
    margin=dict(l=20, r=20, t=40, b=20),
    yaxis_title="Cantidad",
    legend_title="Perfil",
    template="plotly_dark",
)

st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------------------
# Detalle de actividades seleccionadas por perfil
# ---------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔍 ¿Qué elige cada perfil?")

for nombre, res in resultados.items():
    with st.expander(
        f"{ICONOS[nombre]} {nombre} — {res['total']} actividades seleccionadas"
    ):
        if not res["seleccionadas"]:
            st.info("Este perfil no eligió ninguna actividad con los créditos actuales.")
        else:
            df_sel = pd.DataFrame(
                [
                    {
                        "Actividad": ACTIVIDADES_POR_ID[a].nombre,
                        "Categoría": ACTIVIDADES_POR_ID[a].categoria,
                        "Esfuerzo (h)": ACTIVIDADES_POR_ID[a].esfuerzo,
                        "Créditos": st.session_state.creditos[a],
                    }
                    for a in res["seleccionadas"]
                ]
            )
            st.dataframe(df_sel, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# Exportar configuración actual
# ---------------------------------------------------------------------------

st.markdown("---")
st.subheader("💾 Exportar la configuración actual")

df_export = pd.DataFrame(
    [
        (a.nombre, a.categoria, a.esfuerzo, st.session_state.creditos[a.id])
        for a in ACTIVIDADES
    ],
    columns=["Actividad", "Categoría", "Esfuerzo (h)", "Créditos"],
)

csv = df_export.to_csv(index=False).encode("utf-8")
st.download_button(
    label="📥 Descargar CSV",
    data=csv,
    file_name="distribucion_personalizada.csv",
    mime="text/csv",
)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.markdown("---")
st.caption(
    "🎓 Proyecto de Modelos de Matemática Aplicada · "
    "Modelo: U = α·(c/e) − β·e − γ·memes · "
    "Perfiles: Barco, Media, Brillante"
)