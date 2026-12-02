import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="Análisis del mercado del arte y bienes culturales de Ucrania",
    layout="wide",
)


@st.cache_data
def load_sample_market_data() -> pd.DataFrame:
    """
    Conjunto de datos de ejemplo/didáctico basado en referencias públicas de lotes
    y segmentos del mercado. El usuario puede ampliarlo o sustituirlo por su propio CSV.
    """
    rows = [
        {
            "Objeto / Segmento": "Pintura contemporánea (marca consolidada)",
            "Categoría": "Pintura",
            "Año_creación": 2021,
            "Precio_referencia_USD": 8500.0,
            "Demanda_indice_1_10": 8.2,
            "Liquidez_1_10": 6.8,
            "Crecimiento_anual_base_pct": 9.0,
            "Fuente_referencia": "Informes de mercado / catálogos de galerías",
            "Comentario_analista": "Alta notoriedad del autor; sensible a exposiciones y proyección internacional.",
        },
        {
            "Objeto / Segmento": "Escultura contemporánea / objeto (serie de autor)",
            "Categoría": "Escultura",
            "Año_creación": 2023,
            "Precio_referencia_USD": 14000.0,
            "Demanda_indice_1_10": 7.9,
            "Liquidez_1_10": 5.5,
            "Crecimiento_anual_base_pct": 10.5,
            "Fuente_referencia": "Referencias de subastas y galerías",
            "Comentario_analista": "Obra física con lenguaje formal definido; ciclo de venta más largo, pero sólido interés especializado.",
        },
        {
            "Objeto / Segmento": "Subasta online: pintura/gráfica de segmento medio",
            "Categoría": "Pintura / Gráfica",
            "Año_creación": 2022,
            "Precio_referencia_USD": 950.0,
            "Demanda_indice_1_10": 7.4,
            "Liquidez_1_10": 7.6,
            "Crecimiento_anual_base_pct": 7.5,
            "Fuente_referencia": "Subastas online (por ejemplo, Mercury Auction)",
            "Comentario_analista": "Menor barrera de entrada y base de compradores más amplia, con mayor variabilidad de precios.",
        },
        {
            "Objeto / Segmento": "Gráfica coleccionable y cerámica",
            "Categoría": "Gráfica / Cerámica",
            "Año_creación": 2020,
            "Precio_referencia_USD": 1600.0,
            "Demanda_indice_1_10": 6.9,
            "Liquidez_1_10": 6.4,
            "Crecimiento_anual_base_pct": 6.5,
            "Fuente_referencia": "Subastas especializadas (por ejemplo, Goldens)",
            "Comentario_analista": "Subastas temáticas periódicas; conviene verificar tirada, estado de conservación y procedencia.",
        },
        {
            "Objeto / Segmento": "Pintura de galería de gran formato (obras recientes)",
            "Categoría": "Pintura",
            "Año_creación": 2024,
            "Precio_referencia_EUR_eq_USD": 6200.0,
            "Demanda_indice_1_10": 7.1,
            "Liquidez_1_10": 5.8,
            "Crecimiento_anual_base_pct": 8.0,
            "Fuente_referencia": "Catálogos de galerías (por ejemplo, KyivGallery)",
            "Comentario_analista": "Depende de logística, dimensiones y demanda de coleccionistas en mercados clave.",
        },
    ]
    df = pd.DataFrame(rows)
    if "Precio_referencia_EUR_eq_USD" in df.columns:
        df["Precio_referencia_USD"] = df["Precio_referencia_USD"].fillna(
            df["Precio_referencia_EUR_eq_USD"]
        )
        df = df.drop(columns=["Precio_referencia_EUR_eq_USD"])
    return df


def calculate_scenario_projection(
    initial_price: float,
    annual_growth_pct: float,
    years: int,
    transaction_cost_pct: float,
    scenario_name: str,
) -> pd.DataFrame:
    """
    Calcula una trayectoria de escenarios transparente sin 'fórmulas mágicas':
    - Valor bruto = P0 * (1 + g)^t
    - Ingreso neto tras comisiones/costes de salida = Valor bruto * (1 - c)
    - Beneficio neto = Ingreso neto - P0
    """
    g = annual_growth_pct / 100.0
    c = transaction_cost_pct / 100.0

    records = []
    for t in range(0, years + 1):
        gross_val = initial_price * ((1.0 + g) ** t)
        net_proceeds = gross_val * (1.0 - c)
        net_profit = net_proceeds - initial_price
        net_roi_pct = (net_profit / initial_price) * 100.0 if initial_price > 0 else 0.0
        records.append(
            {
                "Escenario": scenario_name,
                "Tasa_anual_pct": round(annual_growth_pct, 2),
                "Año": t,
                "Valor_bruto_USD": round(gross_val, 2),
                "Salida_neta_tras_comisiones_USD": round(net_proceeds, 2),
                "Beneficio_neto_USD": round(net_profit, 2),
                "Rentabilidad_neta_ROI_pct": round(net_roi_pct, 2),
            }
        )
    return pd.DataFrame(records)


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Convierte un DataFrame a bytes CSV con codificación UTF-8 BOM para Excel en Windows."""
    return df.to_csv(index=False).encode("utf-8-sig")


def main() -> None:
    st.title("Análisis de atractivo de inversión en bienes culturales y arte de Ucrania")
    st.caption(
        "Herramienta de análisis de demanda, segmentos y proyección por escenarios (sin 'fórmulas mágicas': "
        "todos los supuestos se definen de forma explícita e incorporan comisiones y liquidez)."
    )

    with st.expander("Nota explicativa y metodología de profesionales del mercado", expanded=True):
        st.markdown(
            """
            **1. Por qué evitamos las «fórmulas mágicas»:** El mercado del arte y los bienes culturales es poco líquido,
            y el precio depende de la procedencia (*provenance*), el historial expositivo, el estado de conservación,
            la demanda del periodo o medio y los costes de transacción. En lugar de una «predicción exacta»,
            construimos un **análisis por escenarios** (conservador, base y optimista) con evaluación explícita de riesgos.

            **2. Fuentes y herramientas de análisis:**
            * Informes y estudios analíticos del mercado (por ejemplo, análisis de *Molfar × Spilne Art*).
            * Datos de subastas y galerías (*Mercury Auction*, *Goldens*, *KyivGallery*, casas de subastas internacionales).
            * Verificación de procedencia, patrimonio cultural y requisitos legales de circulación o exportación.
            """
        )

    df = load_sample_market_data()

    # Barra lateral de controles
    st.sidebar.header("Parámetros de análisis y proyección")
    uploaded_file = st.sidebar.file_uploader("Subir archivo CSV propio (opcional)", type=["csv"])
    if uploaded_file is not None:
        try:
            custom_df = pd.read_csv(uploaded_file)
            required_cols = {
                "Objeto / Segmento",
                "Categoría",
                "Precio_referencia_USD",
                "Demanda_indice_1_10",
                "Liquidez_1_10",
                "Crecimiento_anual_base_pct",
            }
            if required_cols.issubset(set(custom_df.columns)):
                df = custom_df
                st.sidebar.success("Conjunto de datos CSV cargado correctamente.")
            else:
                st.sidebar.warning(
                    "El CSV no incluye todas las columnas requeridas; se utiliza el conjunto de ejemplo."
                )
        except Exception as exc:
            st.sidebar.error(f"Error al leer el archivo CSV: {exc}")

    categories = ["Todas"] + sorted(df["Categoría"].dropna().unique().tolist())
    selected_cat = st.sidebar.selectbox("Filtrar por categoría", categories)
    if selected_cat != "Todas":
        filtered_df = df[df["Categoría"] == selected_cat].copy()
    else:
        filtered_df = df.copy()

    if filtered_df.empty:
        st.warning("No hay registros disponibles para el filtro seleccionado.")
        return

    # Puntuación compuesta transparente (suma ponderada normalizada de métricas escaladas)
    st.sidebar.subheader("Ponderaciones de la puntuación compuesta (normalización automática)")
    w_demand = st.sidebar.slider("Peso de la demanda", 0.0, 1.0, 0.45, 0.05)
    w_liq = st.sidebar.slider("Peso de la liquidez", 0.0, 1.0, 0.30, 0.05)
    w_growth = st.sidebar.slider("Peso del crecimiento esperado", 0.0, 1.0, 0.25, 0.05)

    w_sum = w_demand + w_liq + w_growth
    if w_sum == 0:
        w_demand, w_liq, w_growth, w_sum = 0.45, 0.30, 0.25, 1.0

    max_growth = filtered_df["Crecimiento_anual_base_pct"].max()
    if max_growth and max_growth > 0:
        growth_norm = (filtered_df["Crecimiento_anual_base_pct"] / max_growth).clip(0, 1) * 10.0
    else:
        growth_norm = pd.Series(5.0, index=filtered_df.index)

    filtered_df["Puntuacion_compuesta_1_10"] = (
        (
            w_demand * filtered_df["Demanda_indice_1_10"]
            + w_liq * filtered_df["Liquidez_1_10"]
            + w_growth * growth_norm
        )
        / w_sum
    ).round(2)

    filtered_df = filtered_df.sort_values(by="Puntuacion_compuesta_1_10", ascending=False)

    # Bloque 1: Tabla de segmentos y visualización de demanda vs liquidez
    st.subheader("1. Comparativa de segmentos: demanda, liquidez y atractivo de inversión")
    st.dataframe(filtered_df, use_container_width=True)

    st.download_button(
        label="Descargar tabla de comparativa (CSV)",
        data=dataframe_to_csv_bytes(filtered_df),
        file_name="comparativa_segmentos_arte_ucrania.csv",
        mime="text/csv",
    )

    col1, col2 = st.columns(2)
    with col1:
        fig_bar = px.bar(
            filtered_df,
            x="Objeto / Segmento",
            y="Puntuacion_compuesta_1_10",
            color="Categoría",
            title="Puntuación compuesta de atractivo por segmento (0–10)",
            text="Puntuacion_compuesta_1_10",
        )
        fig_bar.update_layout(xaxis_tickangle=-25, height=420)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col2:
        fig_scatter = px.scatter(
            filtered_df,
            x="Liquidez_1_10",
            y="Demanda_indice_1_10",
            size="Precio_referencia_USD",
            color="Categoría",
            hover_name="Objeto / Segmento",
            title="Matriz «Liquidez vs. Demanda» (tamaño = precio de referencia)",
        )
        fig_scatter.update_layout(height=420)
        st.plotly_chart(fig_scatter, use_container_width=True)

    # Bloque 2: Proyección de beneficio por escenarios
    st.subheader("2. Proyección de rentabilidad por escenarios para el objeto o segmento elegido")

    selected_item = st.selectbox(
        "Seleccione un objeto o segmento para proyectar",
        filtered_df["Objeto / Segmento"].tolist(),
    )
    row_sel = filtered_df[filtered_df["Objeto / Segmento"] == selected_item].iloc[0]

    p_col1, p_col2, p_col3, p_col4 = st.columns(4)
    initial_price = p_col1.number_input(
        "Inversión inicial (USD)",
        min_value=100.0,
        value=float(row_sel["Precio_referencia_USD"]),
        step=100.0,
    )
    horizon_years = p_col2.slider("Horizonte de proyección (años)", 1, 10, 5)
    tx_cost_pct = p_col3.slider(
        "Comisiones y costes de salida (%)",
        0.0,
        35.0,
        15.0,
        1.0,
        help="Comisión de subasta o galería, transporte, seguro y gestión.",
    )
    base_g = float(row_sel["Crecimiento_anual_base_pct"])
    g_spread = p_col4.slider("Desviación entre escenarios (± pp/año)", 1.0, 10.0, 4.0, 0.5)

    g_cons = max(-15.0, base_g - g_spread)
    g_base = base_g
    g_opt = base_g + g_spread

    df_cons = calculate_scenario_projection(
        initial_price, g_cons, horizon_years, tx_cost_pct, "Conservador"
    )
    df_base = calculate_scenario_projection(
        initial_price, g_base, horizon_years, tx_cost_pct, "Base"
    )
    df_opt = calculate_scenario_projection(
        initial_price, g_opt, horizon_years, tx_cost_pct, "Optimista"
    )

    projection_export_df = pd.concat([df_cons, df_base, df_opt], ignore_index=True)
    projection_export_df.insert(0, "Objeto / Segmento", selected_item)
    projection_export_df.insert(1, "Inversion_inicial_USD", round(initial_price, 2))
    projection_export_df.insert(2, "Comisiones_salida_pct", round(tx_cost_pct, 2))

    fig_proj = go.Figure()
    fig_proj.add_trace(
        go.Scatter(
            x=df_cons["Año"],
            y=df_cons["Salida_neta_tras_comisiones_USD"],
            mode="lines+markers",
            name=f"Conservador ({g_cons:.1f}%/año)",
        )
    )
    fig_proj.add_trace(
        go.Scatter(
            x=df_base["Año"],
            y=df_base["Salida_neta_tras_comisiones_USD"],
            mode="lines+markers",
            name=f"Base ({g_base:.1f}%/año)",
        )
    )
    fig_proj.add_trace(
        go.Scatter(
            x=df_opt["Año"],
            y=df_opt["Salida_neta_tras_comisiones_USD"],
            mode="lines+markers",
            name=f"Optimista ({g_opt:.1f}%/año)",
        )
    )
    fig_proj.add_hline(
        y=initial_price,
        line_dash="dash",
        annotation_text="Umbral de equilibrio (inversión inicial)",
    )
    fig_proj.update_layout(
        title=f"Proyección de salida neta tras comisiones ({tx_cost_pct:.0f}%): {selected_item}",
        xaxis_title="Años",
        yaxis_title="Importe (USD)",
        height=430,
    )
    st.plotly_chart(fig_proj, use_container_width=True)

    # Métricas resumidas al final del horizonte
    end_cons = df_cons.iloc[-1]
    end_base = df_base.iloc[-1]
    end_opt = df_opt.iloc[-1]

    m1, m2, m3 = st.columns(3)
    m1.metric(
        f"Conservador ({horizon_years} a.)",
        f"${end_cons['Salida_neta_tras_comisiones_USD']:,.2f}",
        f"Beneficio neto: ${end_cons['Beneficio_neto_USD']:,.2f} ({end_cons['Rentabilidad_neta_ROI_pct']}%)",
    )
    m2.metric(
        f"Base ({horizon_years} a.)",
        f"${end_base['Salida_neta_tras_comisiones_USD']:,.2f}",
        f"Beneficio neto: ${end_base['Beneficio_neto_USD']:,.2f} ({end_base['Rentabilidad_neta_ROI_pct']}%)",
    )
    m3.metric(
        f"Optimista ({horizon_years} a.)",
        f"${end_opt['Salida_neta_tras_comisiones_USD']:,.2f}",
        f"Beneficio neto: ${end_opt['Beneficio_neto_USD']:,.2f} ({end_opt['Rentabilidad_neta_ROI_pct']}%)",
    )

    st.download_button(
        label="Descargar proyección por escenarios (CSV)",
        data=dataframe_to_csv_bytes(projection_export_df),
        file_name="proyeccion_escenarios_arte_ucrania.csv",
        mime="text/csv",
    )

    st.subheader("3. Recomendaciones prácticas para el análisis y la toma de decisiones")
    st.markdown(
        """
        * **Verifique procedencia y patrimonio cultural:** en cada obra o bien, compruebe su origen,
          documentación de autoría o titularidad y normativa aplicable sobre transmisión o traslado.
        * **Evalúe la liquidez además del precio:** una valoración alta no garantiza una venta rápida;
          considere la frecuencia de mercado, los plazos de colocación y las comisiones de intermediación.
        * **Presente rangos por escenarios:** muestre resultados conservadores, base y optimistas junto con
          los supuestos utilizados para mantener la transparencia analítica.
        """
    )


if __name__ == "__main__":
    main()