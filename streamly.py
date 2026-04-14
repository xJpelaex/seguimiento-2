"""
Dashboard Interactivo — Olist E-Commerce Pipeline
Desplegar en: https://streamlit.io/cloud
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ── Configuración de página ────────────────────────────────────────────────
st.set_page_config(
    page_title="Olist E-Commerce Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Estilos personalizados ─────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #1e3a5f, #2d6a9f);
        padding: 20px; border-radius: 12px; color: white;
        text-align: center; margin: 5px;
    }
    .metric-value { font-size: 2rem; font-weight: 800; }
    .metric-label { font-size: 0.85rem; opacity: 0.85; margin-top: 4px; }
    .section-header {
        font-size: 1.2rem; font-weight: 700; color: #1e3a5f;
        border-left: 4px solid #2d6a9f; padding-left: 10px; margin: 20px 0 10px 0;
    }
</style>
""", unsafe_allow_html=True)


# ── Carga de datos ─────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("data/processed/olist_processed.csv", parse_dates=[
            "order_purchase_timestamp", "order_delivered_customer_date"
        ])
    except FileNotFoundError:
        # Datos de demostración si no existe el archivo procesado
        df = pd.read_csv("data/raw/olist_orders.csv", parse_dates=[
            "order_purchase_timestamp", "order_delivered_customer_date"
        ])
        df["delivery_days"] = (
            df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
        ).dt.days
        df["purchase_month"] = df["order_purchase_timestamp"].dt.month
        df["purchase_year"] = df["order_purchase_timestamp"].dt.year
        df["net_value"] = df["payment_value"] - df["freight_value"]
        df["review_label"] = pd.cut(
            df["review_score"], bins=[0, 2, 3, 5],
            labels=["Negativa", "Neutral", "Positiva"]
        )
    return df


df = load_data()
df_delivered = df[df["order_status"] == "delivered"].copy()

# ── SIDEBAR ────────────────────────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/fluency/96/shopping-cart.png", width=64)
st.sidebar.title("🛒 Olist Dashboard")
st.sidebar.markdown("**Pipeline de Datos — E-Commerce Brasil**")
st.sidebar.divider()

# Filtros
categorias = ["Todas"] + sorted(df["product_category"].unique().tolist())
cat_sel = st.sidebar.selectbox("📦 Categoría", categorias)

estados = ["Todos"] + sorted(df["customer_state"].unique().tolist())
estado_sel = st.sidebar.selectbox("🗺️ Estado (cliente)", estados)

status_sel = st.sidebar.multiselect(
    "📋 Estado de orden",
    options=df["order_status"].unique(),
    default=list(df["order_status"].unique())
)

st.sidebar.divider()
st.sidebar.markdown("**Fuente:** [Olist — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)")
st.sidebar.markdown("*Pipeline ETL construido con Python + Pandas*")

# ── Aplicar filtros ────────────────────────────────────────────────────────
df_f = df.copy()
if cat_sel != "Todas":
    df_f = df_f[df_f["product_category"] == cat_sel]
if estado_sel != "Todos":
    df_f = df_f[df_f["customer_state"] == estado_sel]
if status_sel:
    df_f = df_f[df_f["order_status"].isin(status_sel)]

df_f_delivered = df_f[df_f["order_status"] == "delivered"]

# ── HEADER ─────────────────────────────────────────────────────────────────
st.title("🛒 Dashboard de E-Commerce — Olist Brasil")
st.caption("Visualización del Pipeline ETL | Ingesta → Transformación → Carga")
st.divider()

# ── KPIs ───────────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

total_ordenes = len(df_f)
ticket_prom = df_f_delivered["payment_value"].mean() if len(df_f_delivered) > 0 else 0
score_prom = df_f_delivered["review_score"].mean() if len(df_f_delivered) > 0 else 0
dias_prom = df_f_delivered["delivery_days"].mean() if len(df_f_delivered) > 0 else 0
tasa_cancel = (len(df_f[df_f["order_status"] == "cancelled"]) / max(total_ordenes, 1)) * 100

with col1:
    st.metric("📦 Total Órdenes", f"{total_ordenes:,}", help="Órdenes en el período filtrado")
with col2:
    st.metric("💰 Ticket Promedio", f"R$ {ticket_prom:,.2f}", help="Valor promedio por orden entregada")
with col3:
    st.metric("⭐ Score Clientes", f"{score_prom:.2f}/5", help="Promedio de calificaciones")
with col4:
    st.metric("🚚 Días de Entrega", f"{dias_prom:.1f} días", help="Tiempo promedio de entrega")

st.divider()

# ── FILA 1: Gráficos principales ───────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.markdown('<div class="section-header">📊 Ventas por Categoría</div>', unsafe_allow_html=True)
    if len(df_f_delivered) > 0:
        cat_data = df_f_delivered.groupby("product_category").agg(
            ordenes=("order_id", "count"),
            ingresos=("payment_value", "sum")
        ).sort_values("ingresos", ascending=False)

        fig, ax = plt.subplots(figsize=(8, 4))
        bars = ax.barh(cat_data.index, cat_data["ingresos"], color="#2d6a9f", edgecolor="white", linewidth=0.5)
        ax.set_xlabel("Ingresos Totales (R$)")
        ax.set_title("Ingresos por Categoría de Producto")
        ax.invert_yaxis()
        for bar, val in zip(bars, cat_data["ingresos"]):
            ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height()/2,
                    f'R${val:,.0f}', va='center', fontsize=8)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
    else:
        st.info("No hay datos con los filtros seleccionados.")

with col_b:
    st.markdown('<div class="section-header">⭐ Distribución de Reseñas</div>', unsafe_allow_html=True)
    if len(df_f_delivered) > 0:
        review_counts = df_f_delivered["review_score"].value_counts().sort_index()
        colors_map = {1: "#ef4444", 2: "#f97316", 3: "#eab308", 4: "#84cc16", 5: "#22c55e"}
        colors_list = [colors_map.get(i, "#gray") for i in review_counts.index]

        fig, ax = plt.subplots(figsize=(8, 4))
        bars = ax.bar(review_counts.index.astype(str), review_counts.values,
                      color=colors_list, edgecolor="white", linewidth=0.8, width=0.6)
        ax.set_xlabel("Score (1 = Malo, 5 = Excelente)")
        ax.set_ylabel("Número de Órdenes")
        ax.set_title("Calificaciones de Clientes")
        for bar, val in zip(bars, review_counts.values):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    str(val), ha='center', fontsize=10, fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

# ── FILA 2: Tiempo de entrega y mapa de estados ────────────────────────────
col_c, col_d = st.columns(2)

with col_c:
    st.markdown('<div class="section-header">🚚 Tiempo de Entrega</div>', unsafe_allow_html=True)
    if len(df_f_delivered) > 0 and df_f_delivered["delivery_days"].notna().sum() > 0:
        fig, ax = plt.subplots(figsize=(8, 4))
        df_f_delivered["delivery_days"].dropna().hist(
            bins=12, color="#7c3aed", edgecolor="white", ax=ax, alpha=0.85
        )
        mean_days = df_f_delivered["delivery_days"].mean()
        ax.axvline(mean_days, color="#dc2626", linestyle="--", linewidth=2,
                   label=f"Media: {mean_days:.1f} días")
        ax.set_xlabel("Días")
        ax.set_ylabel("Frecuencia")
        ax.set_title("Distribución del Tiempo de Entrega")
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

with col_d:
    st.markdown('<div class="section-header">🗺️ Órdenes por Estado</div>', unsafe_allow_html=True)
    if len(df_f) > 0:
        state_data = df_f.groupby("customer_state").agg(
            ordenes=("order_id", "count"),
            ingresos=("payment_value", "sum")
        ).sort_values("ordenes", ascending=False).head(10)

        fig, ax = plt.subplots(figsize=(8, 4))
        bars = ax.bar(state_data.index, state_data["ordenes"],
                      color="#059669", edgecolor="white", linewidth=0.5)
        ax.set_xlabel("Estado")
        ax.set_ylabel("Número de Órdenes")
        ax.set_title("Top 10 Estados por Volumen de Pedidos")
        for bar, val in zip(bars, state_data["ordenes"]):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    str(val), ha='center', fontsize=9, fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

# ── SECCIÓN: Tabla de datos ────────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-header">🔍 Explorar Datos Procesados</div>', unsafe_allow_html=True)

show_cols = ["order_id", "order_status", "product_category", "payment_value",
             "freight_value", "review_score", "delivery_days", "customer_state"]
available_cols = [c for c in show_cols if c in df_f.columns]

st.dataframe(
    df_f[available_cols].head(20).reset_index(drop=True),
    use_container_width=True,
    hide_index=True
)

st.caption(f"Mostrando 20 de {len(df_f):,} registros. Usa los filtros del panel lateral para explorar.")

# ── SECCIÓN: Evaluación ética ──────────────────────────────────────────────
st.divider()
with st.expander("⚖️ Evaluación Ética del Pipeline"):
    col_e1, col_e2, col_e3 = st.columns(3)
    with col_e1:
        st.markdown("#### 🔍 Riesgos de Sesgo")
        st.markdown("""
- **Sesgo geográfico**: SP concentra >40% de los datos; regiones norte tienen poca representación.
- **Sesgo de selección**: Solo incluye vendedores activos en Olist; no representa todo el e-commerce.
- **Sesgo de reseñas**: Clientes muy satisfechos o insatisfechos tienden a calificar más.
        """)
    with col_e2:
        st.markdown("#### 🔒 Privacidad & Datos")
        st.markdown("""
- IDs de clientes y vendedores están **anonimizados** en el dataset original.
- No se almacenan nombres, emails ni datos personales identificables.
- El dataset cumple con la **LGPD** (Ley General de Protección de Datos de Brasil).
        """)
    with col_e3:
        st.markdown("#### 👁️ Supervisión Humana")
        st.markdown("""
- Todas las métricas requieren **validación por un analista** antes de tomar decisiones.
- El pipeline no toma decisiones automatizadas sobre clientes o vendedores.
- Se recomienda revisión trimestral del modelo de datos para detectar **data drift**.
        """)

st.markdown("---")
st.caption("🛒 Dashboard construido con Streamlit · Dataset: Olist Brazilian E-Commerce (Kaggle) · Proyecto académico de Ingeniería de Datos")