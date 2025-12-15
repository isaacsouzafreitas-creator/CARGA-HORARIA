import streamlit as st
import pandas as pd
from datetime import date

# =============================
# CONFIGURAÇÃO GERAL
# =============================
st.set_page_config(
    page_title="Calculadora de Carga Horária Letiva",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📘 Calculadora de Carga Horária Letiva")
st.caption("App pronto para uso institucional • 4h por dia letivo")

# =============================
# FUNÇÕES
# =============================
def gerar_intervalo(inicio, fim):
    return pd.date_range(inicio, fim, freq="D")


def normalizar_lista(datas):
    """
    Normaliza a saída do st.date_input para uma lista simples de date.
    Trata date único, lista, tupla e lista com tuplas.
    """
    if not datas:
        return []

    if isinstance(datas, tuple):
        datas = list(datas)

    if not isinstance(datas, list):
        datas = [datas]

    normalizado = []
    for d in datas:
        if isinstance(d, tuple):
            d = d[0]
        normalizado.append(d)

    return normalizado


def calcular_dias_letivos(periodo, recessos, sabados_letivos):
    dias_letivos = []
    for d in periodo:
        if d.weekday() < 5 and d not in recessos:
            dias_letivos.append(d)
    for s in sabados_letivos:
        if s.weekday() == 5 and s not in recessos:
            dias_letivos.append(s)
    return sorted(set(dias_letivos))

# =============================
# SIDEBAR – CONFIGURAÇÕES
# =============================
st.sidebar.header("⚙️ Configurações do período")

data_inicio = st.sidebar.date_input("Data inicial")
data_fim = st.sidebar.date_input("Data final")

if data_inicio > data_fim:
    st.sidebar.error("Data inicial maior que a final")
    st.stop()

# =============================
# RECESSOS
# =============================
st.sidebar.header("🚫 Recessos")
recesso_datas = st.sidebar.date_input(
    "Selecione dias ou intervalo de recesso",
    value=[],
    min_value=data_inicio,
    max_value=data_fim
)

recesso_datas = normalizar_lista(recesso_datas)
recessos = set()

if recesso_datas:
    r_ini = pd.to_datetime(min(recesso_datas))
    r_fim = pd.to_datetime(max(recesso_datas))
    recessos = set(gerar_intervalo(r_ini, r_fim))

# =============================
# SÁBADOS LETIVOS
# =============================
st.sidebar.header("📚 Sábados letivos")
sabados_input = st.sidebar.date_input(
    "Selecione os sábados letivos",
    value=[],
    min_value=data_inicio,
    max_value=data_fim
)

sabados_letivos = set(normalizar_lista(sabados_input))

# =============================
# PROCESSAMENTO (SÓ APÓS CLIQUE)
# =============================

if "calcular" not in st.session_state:
    st.session_state.calcular = False

if st.button("🧮 Gerar carga horária"):
    st.session_state.calcular = True

if st.session_state.calcular:
    periodo = gerar_intervalo(data_inicio, data_fim)
    dias_letivos = calcular_dias_letivos(periodo, recessos, sabados_letivos)
    carga_horaria = len(dias_letivos) * 4

    # =============================
    # MÉTRICAS
    # =============================
    col1, col2 = st.columns(2)
    col1.metric("Dias letivos calculados", len(dias_letivos))
    col2.metric("Carga horária total", f"{carga_horaria} h")

    # =============================
    # CALENDÁRIO TABULAR
    # =============================
    st.subheader("🗓️ Calendário do período")

    calendario = pd.DataFrame({"Data": periodo})
    calendario["Dia da semana"] = calendario["Data"].dt.day_name()

    calendario["Tipo"] = "Não letivo"
    calendario.loc[calendario["Data"].dt.weekday < 5, "Tipo"] = "Letivo"
    calendario.loc[calendario["Data"].isin(recessos), "Tipo"] = "Recesso"
    calendario.loc[calendario["Data"].isin(sabados_letivos), "Tipo"] = "Sábado letivo"

    st.dataframe(calendario, use_container_width=True)

    # =============================
    # EXPORTAÇÃO
    # =============================
    st.subheader("⬇️ Exportar")
    csv = calendario.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Baixar calendário (.csv)",
        csv,
        "calendario_letivo.csv",
        "text/csv"
    )
