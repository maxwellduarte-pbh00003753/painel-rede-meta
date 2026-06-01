import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import os

st.set_page_config(page_title="Validação Estratégica - Meta 140", layout="wide")
ARQUIVO_DADOS = 'dados_rede.json'

MESES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
META_DEZEMBRO = 362

PADRAO_INICIAL = {
    'Janeiro':   {'off_inicio': 864, 'chamados': 84,  'quedas': 47,  'off_fim': 827, 'ofensor': 'Base Inicial'},
    'Fevereiro': {'off_inicio': 827, 'chamados': 110, 'quedas': 151, 'off_fim': 868, 'ofensor': 'Vandalismo'},
    'Março':     {'off_inicio': 868, 'chamados': 110, 'quedas': 158, 'off_fim': 916, 'ofensor': 'Vandalismo'},
    'Abril':     {'off_inicio': 916, 'chamados': 128, 'quedas': 151, 'off_fim': 939, 'ofensor': 'Vandalismo'}
}
PROJECAO_TEORICA = [None, None, None, 939, 917, 827, 737, 647, 557, 467, 377, 287]

def carregar_dados():
    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, 'r', encoding='utf-8') as f:
            return json.load(f)
    return PADRAO_INICIAL.copy()

def salvar_dados(dados):
    with open(ARQUIVO_DADOS, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)

dados_atuais = carregar_dados()

st.title("Validação Estratégica de Rede - Meta 140 (Seu Controle)")
st.markdown("Acompanhamento de Passivo e Esforço Operacional")

col1, col2, col3 = st.columns(3)
col1.metric("Planta Total", "2.412 APs")
col2.metric("Passivo Crítico (Pico Abril)", "939 Offline")
col3.metric("Meta Dezembro (15%)", f"{META_DEZEMBRO} Offline")
st.markdown("---")

col_form, col_grafico = st.columns([1, 2])

with col_form:
    st.subheader("Lançamento de Fechamento")
    with st.form("form_lancamento"):
        mes_selecionado = st.selectbox("Mês de Referência", MESES, index=4)
        d_atual = dados_atuais.get(mes_selecionado, {})
        
        off_inicio = st.number_input("Offline Início", value=d_atual.get('off_inicio', 0))
        chamados = st.number_input("Chamados Executados", value=d_atual.get('chamados', 0))
        quedas = st.number_input("Novas Quedas Reais", value=d_atual.get('quedas', 0))
        off_fim = st.number_input("Offline Fim (Real)", value=d_atual.get('off_fim', 0))
        
        lista_ofensores = ["Base Inicial", "Vandalismo", "Praças", "BHMAISFELIZ", "PID", "Outros"]
        idx_ofensor = lista_ofensores.index(d_atual.get('ofensor', 'Outros')) if d_atual.get('ofensor') in lista_ofensores else 5
        ofensor = st.selectbox("Principal Ofensor", lista_ofensores, index=idx_ofensor)
        
        submitted = st.form_submit_button("Salvar Dados do Mês")
        if submitted:
            dados_atuais[mes_selecionado] = {
                'off_inicio': off_inicio, 'chamados': chamados, 
                'quedas': quedas, 'off_fim': off_fim, 'ofensor': ofensor
            }
            salvar_dados(dados_atuais)
            st.success(f"Dados salvos!")
            st.rerun()

with col_grafico:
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