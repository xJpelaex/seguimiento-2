# seguimiento-2
🛒 Pipeline ETL — Olist Brazilian E-Commerce
![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)
![GitHub Pages](https://img.shields.io/badge/Docs-GitHub%20Pages-orange)
> Pipeline de Ingeniería de Datos end-to-end sobre el dataset público de e-commerce más completo de Brasil: **Olist**.
---
📋 Tabla de Contenidos
Contexto del Problema
Arquitectura del Pipeline
Proceso ETL
Estructura del Repositorio
Instalación y Uso
Evaluación Ética
---
🎯 Contexto del Problema <a name="contexto"></a>
Olist es una plataforma de marketplaces de Brasil que conecta pequeños negocios con los principales e-commerces del país. El dataset contiene ~100,000 órdenes reales entre 2016 y 2018, incluyendo información de productos, pagos, reseñas y logística.
Problema a resolver: ¿Qué factores impactan la satisfacción del cliente y los tiempos de entrega en el e-commerce brasileño?
---
🏗️ Arquitectura del Pipeline <a name="arquitectura"></a>
```
[Fuente: Kaggle CSV]
       │
       ▼
┌─────────────────┐
│  EXTRACT (E)    │  ← pandas.read_csv() desde /data/raw/
│  Ingesta Raw    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ TRANSFORM (T)   │  ← Limpieza, feature engineering, filtros
│  Procesamiento  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   LOAD (L)      │  ← CSV procesado + Streamlit Dashboard
│   Entrega       │
└─────────────────┘
```
---
🔄 Proceso ETL <a name="proceso-etl"></a>
📥 Fase 1 — EXTRACT (Ingesta)
Parámetro	Detalle
Fuente	Kaggle: `olistbr/brazilian-ecommerce`
Formato	CSV separado por comas
Ruta	`data/raw/olist_orders.csv`
Registros	~100,000 órdenes (demo: 50)
Herramienta	`pandas.read_csv()`
Variables cargadas:
Columna	Tipo	Descripción
`order_id`	string	ID único de la orden
`customer_id`	string	ID anonimizado del cliente
`order_status`	string	Estado: delivered / cancelled
`order_purchase_timestamp`	datetime	Fecha y hora de compra
`order_delivered_customer_date`	datetime	Fecha de entrega real
`product_category`	string	Categoría del producto
`payment_value`	float	Valor total del pago (R$)
`review_score`	int	Calificación 1-5
`seller_state`	string	Estado UF del vendedor
`customer_state`	string	Estado UF del cliente
`freight_value`	float	Valor del flete (R$)
---
🔄 Fase 2 — TRANSFORM (Transformación)
Se aplican 4 transformaciones principales:
T1 — Conversión de tipos:
```python
df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
```
T2 — Feature Engineering (nuevas variables):
```python
df['delivery_days'] = (df['order_delivered_customer_date'] - df['order_purchase_timestamp']).dt.days
df['purchase_month'] = df['order_purchase_timestamp'].dt.month
df['net_value'] = df['payment_value'] - df['freight_value']
df['review_label'] = pd.cut(df['review_score'], bins=[0,2,3,5], labels=['Negativa','Neutral','Positiva'])
```
T3 — Filtrado:
```python
df_delivered = df[df['order_status'] == 'delivered']
```
T4 — Estadísticas descriptivas para validación de calidad.
---
💾 Fase 3 — LOAD (Carga)
Salida	Formato	Ruta
Dataset procesado	CSV	`data/processed/olist_processed.csv`
Visualización estática	PNG	`data/processed/*.png`
Dashboard interactivo	Streamlit Cloud	Ver app →
---
📁 Estructura del Repositorio <a name="estructura"></a>
```
olist-pipeline/
│
├── 📁 data/
│   ├── raw/
│   │   └── olist_orders.csv          # Datos crudos originales
│   └── processed/
│       ├── olist_processed.csv       # Datos transformados
│       └── *.png                     # Gráficos estáticos
│
├── 📁 notebooks/
│   └── pipeline_etl.ipynb            # Notebook Jupyter completo
│
├── 📁 app/
│   └── streamlit_app.py              # Dashboard interactivo
│
├── 📁 docs/                          # GitHub Pages (landing page)
│   └── index.html
│
├── requirements.txt                  # Dependencias Python
└── README.md                         # Este archivo
```
---
🚀 Instalación y Uso <a name="instalacion"></a>
1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/olist-pipeline.git
cd olist-pipeline
```
2. Instalar dependencias
```bash
pip install -r requirements.txt
```
3. Ejecutar el Notebook
```bash
jupyter notebook notebooks/pipeline_etl.ipynb
```
4. Correr el Dashboard localmente
```bash
streamlit run app/streamlit_app.py
```
5. Desplegar en Streamlit Cloud
Sube el repositorio a GitHub
Ve a share.streamlit.io
Conecta tu repo y apunta al archivo: `app/streamlit_app.py`
¡Haz clic en Deploy!
---
⚖️ Evaluación Ética <a name="etica"></a>
🔍 Riesgos de Sesgo
Sesgo geográfico: El estado de São Paulo (SP) representa más del 40% de las transacciones. Los análisis pueden no generalizar a regiones Norte/Nordeste con menor representación.
Sesgo temporal: Los datos son de 2016-2018. El comportamiento del e-commerce post-pandemia puede diferir significativamente.
Sesgo de selección: Solo incluye vendedores registrados en Olist; no representa el universo completo del comercio electrónico brasileño.
Sesgo de respuesta: Los clientes extremadamente satisfechos o insatisfechos tienen más probabilidad de dejar reseña, sesgando el score promedio.
🔒 Privacidad de Datos
Todos los IDs de clientes y vendedores están anonimizados con hash SHA-256 en el dataset original.
No se almacena ninguna información de identificación personal (PII): sin nombres, emails, teléfonos ni direcciones.
El dataset original fue publicado con el consentimiento de Olist y cumple con la LGPD (Lei Geral de Proteção de Dados Pessoais — equivalente brasileño del GDPR).
👁️ Supervisión Humana
El pipeline no toma decisiones automatizadas sobre clientes, vendedores ni precios.
Todas las métricas y hallazgos requieren validación por un analista de negocio antes de informar decisiones estratégicas.
Se recomienda auditoría trimestral del pipeline para detectar data drift o cambios en las distribuciones de los datos.
Los gráficos y KPIs del dashboard son herramientas de apoyo a la decisión, no sistemas de decisión autónoma.
---
📊 Hallazgos Principales
Categoría top en ingresos: `watches_gifts` genera el mayor ticket promedio (R$ ~500)
Satisfacción general: Score promedio de 4.1/5 — mayoría de reseñas positivas
Tiempo de entrega: Media de 14 días; alta varianza indica oportunidades de mejora logística
Tasa de cancelación: ~10% de órdenes son canceladas; concentradas en categorías de alto valor
Concentración geográfica: SP + RJ + MG representan el 70% de las transacciones
---
Proyecto académico de Ingeniería de Datos — Dataset: Olist Brazilian E-Commerce