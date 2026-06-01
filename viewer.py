import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import os

st.set_page_config(page_title="Validação Estratégica - Visualização", layout="wide")
ARQUIVO_DADOS = 'dados_rede.json'

MESES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
META_DEZEMBRO = 362
PROJECAO_TEORICA = [None, None, None, 939, 917, 827, 737, 647, 557, 467, 377, 287]

def carregar_dados():
    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

dados_atuais = carregar_dados()

st.title("Validação Estratégica de Rede - Meta 140")
st.markdown("**(Modo Leitura)** Acompanhamento de Passivo e Esforço Operacional")

col1, col2, col3 = st.columns(3)
col1.metric("Planta Total", "2.412 APs")
col2.metric("Passivo Crítico (Pico Abril)", "939 Offline")
col3.metric("Meta Dezembro (15%)", f"{META_DEZEMBRO} Offline")
st.markdown("---")

st.subheader("Curva de Tendência: Evolução do Passivo")
curva_real = [dados_atuais.get(m, {}).get('off_fim', None) for m in MESES]

fig = go.Figure()
fig.add_trace(go.Scatter(x=MESES, y=curva_real, mode='lines+markers', name='Real Executado', line=dict(color='red', width=3)))
fig.add_trace(go.Scatter(x=MESES, y=PROJECAO_TEORICA, mode='lines', name='Projeção (Meta 140)', line=dict(color='blue', width=2, dash='dash')))
fig.add_trace(go.Scatter(x=MESES, y=[META_DEZEMBRO]*12, mode='lines', name='Meta (15%)', line=dict(color='green', width=2)))

fig.update_layout(yaxis_range=[200, 1000], margin=dict(l=0, r=0, t=30, b=0), legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.subheader("Painel Analítico Consolidado (Jan-Dez)")
linhas = []
for i, mes in enumerate(MESES):
    d = dados_atuais.get(mes, {})
    linhas.append({
        "Mês": str(mes), "Offline Início": str(d.get('off_inicio', '-')),
        "Chamados (Real)": str(d.get('chamados', '-')), "Novas Quedas": str(d.get('quedas', '-')),
        "Offline Fim (Real)": str(d.get('off_fim', '-')),
        "Offline Projetado": str(PROJECAO_TEORICA[i]) if PROJECAO_TEORICA[i] else '-', "Ofensor": str(d.get('ofensor', '-'))
    })
df = pd.DataFrame(linhas)
st.dataframe(df, use_container_width=True, hide_index=True)