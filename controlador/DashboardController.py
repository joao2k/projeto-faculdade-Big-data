import streamlit as st
from model.DashbordModel import DashbordModel
from viwer.Dashbord import DashbordView

def inicializarDahsboard():
    st.title("📊 Dashboard - Indicadores de Produtos")

    uploaded_file = st.file_uploader("Carregar PRODUTOS_LIMPO.xlsx", type="xlsx")

    if uploaded_file:
        model = DashbordModel(uploaded_file)

        indicadores = model.indicadores_principais()
        df_quantidade = model.tabela_quantidade()
        df_valores = model.tabela_valores()
        df_fornecedores = model.fornecedores_agrupados()

        # VIEW: exibe os resultados
        DashbordView.mostrar_indicadores(indicadores)
        DashbordView.mostrar_tabelas(df_quantidade, df_valores)
        DashbordView.mostrar_grafico_fornecedores(df_fornecedores)
        DashbordView.mostrar_grafico_mes_(model.valores_por_mes())
        DashbordView.mostrar_grafico_valor_pago_fornecedor(model.valores_por_fornecedor())
        DashbordView.mostrar_grafico_meses_sem_comprar(model.meses_desde_ultima_compra())

