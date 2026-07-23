import streamlit as st
import pandas as pd
import plotly.express as px
import os
import io
import openpyxl


# ── Importar funciones del proyecto ──────────────────────────────────────────
from Proyecto_Programacion import (
    procesar_pdf,
    normalizar_autor,
    obtener_autor_anio_referencia,
)

# ── Config ────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Análisis Bibliográfico",
    page_icon="📚",
    layout="wide",
)

st.title("ANÁLISIS BIBLIOGRÁFICO DE TEXTOS (UAQ)")

# ── Helpers ───────────────────────────────────────────────────────────────────

def filtrar_apa7(df):
    """Filtra filas que cumplan mínimo APA7: autor, año y título no vacíos."""
    return df[
        df["Autores"].notna() & (df["Autores"].str.strip() != "") &
        df["Año"].notna()     & (df["Año"].str.strip()     != "") &
        df["Titulo"].notna()  & (df["Titulo"].str.strip()  != "") &
        df["Fuente"].notna()  & (df["Fuente"].str.strip()  != "")
    ].copy()


def hacer_pivot(df, columna):
    """Tabla de frecuencias absolutas: filas = valor, columnas = documento."""
    pivot = (
        df.groupby([columna, "archivo"])
        .size()
        .unstack(fill_value=0)
    )
    pivot["Total"] = pivot.sum(axis=1)
    pivot = pivot.sort_values("Total", ascending=False)
    return pivot


def extraer_editorial(fuente):
    """Intenta extraer el nombre de la editorial/revista de la columna Fuente."""
    if not isinstance(fuente, str) or fuente.strip() == "":
        return None
    # Tomar el primer fragmento antes de coma o punto como nombre de editorial
    parte = fuente.split(",")[0].split(".")[0].strip()
    #parte = fuente.split(".")[0].strip()
    return parte if parte else None


def extraer_anio_limpio(anio_str):
    """De '(2022, April 29)' extrae '2022'."""
    if not isinstance(anio_str, str):
        return None
    import re
    m = re.search(r"\d{4}", anio_str)
    return m.group(0) if m else anio_str.strip("()")


# ── Sidebar: selección de carpeta ─────────────────────────────────────────────
with st.sidebar:
    st.header("Carpeta de PDFs")
    carpeta = st.text_input(
        "Ruta de la carpeta",
        placeholder="C:/Users/tu_usuario/protocolos",
    )
    procesar_btn = st.button("▶ Procesar", type="primary", use_container_width=True)
    st.divider()
    st.caption("Solo se cuentan referencias que cumplan formato APA7 (autor + año + título + fuente).")

# ── Procesamiento ─────────────────────────────────────────────────────────────
if procesar_btn:
    if not carpeta or not os.path.isdir(carpeta):
        st.error("Ruta no válida. Verifica que la carpeta exista.")
        st.stop()

    pdfs = [f for f in os.listdir(carpeta) if f.endswith(".pdf")]
    if not pdfs:
        st.warning("No se encontraron archivos PDF en esa carpeta.")
        st.stop()

    dfs, dfs_huerfanas = [], []
    progress = st.progress(0, text="Procesando archivos...")

    for i, archivo in enumerate(pdfs):
        pdf_path = os.path.join(carpeta, archivo)
        nombre = os.path.splitext(archivo)[0]
        try:
            df_temp, df_h_temp = procesar_pdf(pdf_path)
            df_temp["archivo"]   = nombre
            df_h_temp["archivo"] = nombre
            dfs.append(df_temp)
            dfs_huerfanas.append(df_h_temp)
        except Exception as e:
            st.warning(f"Error en {archivo}: {e}")
        progress.progress((i + 1) / len(pdfs), text=f"Procesando {archivo}…")

    progress.empty()

    if not dfs:
        st.error("Ningún archivo se procesó correctamente.")
        st.stop()

    df_final          = pd.concat(dfs,           ignore_index=True)
    df_huerfanas_final = pd.concat(dfs_huerfanas, ignore_index=True)

    # Guardar en session_state para no reprocesar
    st.session_state["df"]         = df_final
    st.session_state["df_huerfanas"] = df_huerfanas_final
    st.success(f"✓ {len(pdfs)} archivos procesados — {len(df_final)} referencias totales")


# ── Mostrar resultados ─────────────────────────────────────────────────────────
if "df" not in st.session_state:
    st.info("Ingresa la ruta de la carpeta y presiona **Procesar** para comenzar.")
    st.stop()

df_raw       = st.session_state["df"]
df_huerfanas = st.session_state["df_huerfanas"]

# Filtrar APA7
df = filtrar_apa7(df_raw)

# Columnas derivadas
df["Año_num"]    = df["Año"].apply(extraer_anio_limpio)
df["Editorial"]  = df["Fuente"].apply(extraer_editorial)

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Autores",
    "Títulos",
    "Años",
    "Fuentes",
    "Citas sin referencia",
])

# ────────────────────── TAB 1: AUTORES ──────────────────────────────────────
with tab1:
    st.subheader("Frecuencia de autores por documento")

    # Usar primer autor normalizado como clave
    df["Autor_norm"] = df["Autores"].apply(
        lambda x: normalizar_autor(x.split(",")[0]) if isinstance(x, str) else ""
    )
    df_autores = df[df["Autor_norm"] != ""]

    pivot_autores = hacer_pivot(df_autores, "Autor_norm")
    st.dataframe(pivot_autores, use_container_width=True)

    top_n = st.slider("Top N autores para gráfica", 5, 30, 15, key="slider_autores")
    top = pivot_autores.head(top_n).reset_index()
    fig = px.bar(
        top, x="Total", y="Autor_norm",
        orientation="h",
        labels={"Autor_norm": "Autor", "Total": "Frecuencia total"},
        title=f"Top {top_n} autores más citados",
        color="Total",
        color_continuous_scale="Blues",
    )
    fig.update_layout(yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)

# ────────────────────── TAB 2: TÍTULOS ──────────────────────────────────────
with tab2:
    st.subheader("Frecuencia de títulos por documento")

    pivot_titulos = hacer_pivot(df, "Titulo")
    st.dataframe(pivot_titulos, use_container_width=True)

    top_n_t = st.slider("Top N títulos para gráfica", 5, 30, 15, key="slider_titulos")
    top_t = pivot_titulos.head(top_n_t).reset_index()
    # Truncar títulos largos para la gráfica
    top_t["Titulo_corto"] = top_t["Titulo"].str[:50] + "…"
    fig2 = px.bar(
        top_t, x="Total", y="Titulo_corto",
        orientation="h",
        labels={"Titulo_corto": "Título", "Total": "Frecuencia total"},
        title=f"Top {top_n_t} títulos más referenciados",
        color="Total",
        color_continuous_scale="Greens",
    )
    fig2.update_layout(yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig2, use_container_width=True)

# ────────────────────── TAB 3: AÑOS ──────────────────────────────────────────
with tab3:
    st.subheader("Frecuencia de años de publicación por documento")

    df_anios = df[df["Año_num"].notna()]
    pivot_anios = hacer_pivot(df_anios, "Año_num")
    st.dataframe(pivot_anios, use_container_width=True)

    top_anios = pivot_anios.reset_index().sort_values("Año_num")
    fig3 = px.bar(
        top_anios, x="Año_num", y="Total",
        labels={"Año_num": "Año", "Total": "Frecuencia total"},
        title="Distribución de años de publicación",
        color="Total",
        color_continuous_scale="Oranges",
    )
    st.plotly_chart(fig3, use_container_width=True)

# ────────────────────── TAB 4: EDITORIALES ───────────────────────────────────
with tab4:
    st.subheader("Frecuencia de fuentes por documento")

    df_editoriales = df[df["Editorial"].notna() & (df["Editorial"] != "")]
    pivot_editoriales = hacer_pivot(df_editoriales, "Editorial")
    st.dataframe(pivot_editoriales, use_container_width=True)

    top_n_e = st.slider("Top N fuentes para gráfica", 5, 30, 15, key="slider_editoriales")
    top_e = pivot_editoriales.head(top_n_e).reset_index()
    fig4 = px.bar(
        top_e, x="Total", y="Editorial",
        orientation="h",
        labels={"Editorial": "Fuentes", "Total": "Frecuencia total"},
        title=f"Top {top_n_e} fuentes más frecuentes",
        color="Total",
        color_continuous_scale="Purples",
    )
    fig4.update_layout(yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig4, use_container_width=True)

# ────────────────────── TAB 5: CITAS SIN REFERENCIA ─────────────────────────
with tab5:
    st.subheader("Citas en texto sin referencia bibliográfica")
    st.caption("Estas citas aparecen en el cuerpo del documento pero no tienen entrada en la bibliografía.")

    if df_huerfanas.empty:
        st.success("¡No se encontraron citas huérfanas!")
    else:
        # Filtro por archivo
        archivos_disponibles = ["Todos"] + sorted(df_huerfanas["archivo"].unique().tolist())
        filtro = st.selectbox("Filtrar por documento", archivos_disponibles)

        df_mostrar = (
            df_huerfanas if filtro == "Todos"
            else df_huerfanas[df_huerfanas["archivo"] == filtro]
        )

        st.dataframe(df_mostrar, use_container_width=True)
        st.metric("Total citas sin referencia", len(df_mostrar))

# ── Exportar ───────────────────────────────────────────────────────────────────
st.divider()
st.subheader("Exportar resultados")

if st.button("Generar Excel", use_container_width=False):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df_raw.to_excel(writer,           sheet_name="Referencias",           index=False)
        df_huerfanas.to_excel(writer,     sheet_name="Citas_Sin_Referencia",  index=False)
        pivot_autores.to_excel(writer,    sheet_name="Frecuencia_Autores")
        pivot_titulos.to_excel(writer,    sheet_name="Frecuencia_Titulos")
        pivot_anios.to_excel(writer,      sheet_name="Frecuencia_Años")
        pivot_editoriales.to_excel(writer,sheet_name="Frecuencia_Editoriales")

    st.download_button(
        label="⬇Descargar Excel",
        data=buffer.getvalue(),
        file_name="resultados_bibliograficos.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )