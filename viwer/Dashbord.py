import streamlit as st
import plotly.express as px

class DashbordView:
    @staticmethod
    def mostrar_indicadores(indicadores):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Produtos Cadastrados", indicadores["total_produtos"])
        with col2:
            st.metric("Quantidade Total", indicadores["total_quantidade"])
        with col3:
            st.metric("Fornecedores", indicadores["fornecedores_unicos"])

        col4, col5, col6 = st.columns(3)
        with col4:
            st.metric("Valor Médio (R$)", f"R${indicadores['valor_medio']:.2f}")
        with col5:
            st.metric("Maior Valor (R$)", f"R${indicadores['valor_max']:.2f}")
        with col6:
            st.metric("Menor Valor (R$)", f"R${indicadores['valor_min']:.2f}")

        st.metric("Última Compra Registrada", indicadores["ultima_data"].strftime("%d/%m/%Y"))

    @staticmethod
    def mostrar_tabelas(df_quantidade, df_valores):
        st.subheader("📦 Quantidade por Produto")
        st.dataframe(df_quantidade)

        st.subheader("💰 Valores por Produto")
        st.dataframe(df_valores)

    @staticmethod
    def mostrar_grafico_fornecedores(df_fornecedores):
        st.subheader("🥧 Participação dos Fornecedores")

        fig = px.pie(
            df_fornecedores,
            values="VALOR",
            names="FORNECEDOR",
            title="Distribuição de Fornecedor",
            hole=0.3,
            hover_data={"VALOR_FORMATADO": True},
        )

        fig.update_traces(
            textinfo="percent+label",
            hovertemplate="<b>%{label}</b><br>Total = %{customdata[0]}<extra></extra>"
        )

        st.plotly_chart(fig, use_container_width=True)

        #st.subheader("🥧 Participação dos Fornecedores nas Compras")
        #st.dataframe(df_fornecedores.sort_values("VALOR", ascending=False)[["FORNECEDOR", "VALOR_FORMATADO"]])

    def mostrar_grafico_valor_pago_fornecedor(df):
        st.subheader("💰 Valor Pago por Fornecedor")

        # --- FILTROS ---
        anos_disponiveis = sorted(df["ANO"].dropna().unique().tolist())
        meses_disponiveis = sorted(df["MES"].dropna().unique().tolist())

        # Adicionar opção "Todos"
        anos_opcoes = ["Todos"] + anos_disponiveis
        meses_opcoes = ["Todos"] + meses_disponiveis

        ano = st.selectbox("Selecione o ano", anos_opcoes)
        mes = st.selectbox("Selecione o mês", meses_opcoes)

        # --- APLICAÇÃO DOS FILTROS ---
        df_filtrado = df.copy()

        if ano != "Todos":
            df_filtrado = df_filtrado[df_filtrado["ANO"] == ano]

        if mes != "Todos":
            df_filtrado = df_filtrado[df_filtrado["MES"] == mes]

        # --- AGRUPAR PARA O GRÁFICO ---
        df_group = df_filtrado.groupby("FORNECEDOR", as_index=False)["VALOR"].sum()

        # --- GRÁFICO ---
        titulo = "Valor Pago por Fornecedor"
        if ano != "Todos" and mes != "Todos":
            titulo += f" - {ano}/{mes:02d}"
        elif ano != "Todos":
            titulo += f" - Ano {ano}"
        elif mes != "Todos":
            titulo += f" - Mês {mes:02d}"

        fig = px.bar(
            df_group,
            x="FORNECEDOR",
            y="VALOR",
            title=titulo,
            text="VALOR",
        )

        fig.update_traces(texttemplate="R$ %{text:,.2f}", textposition="outside")
        fig.update_layout(xaxis_title="Fornecedor", yaxis_title="Valor Pago (R$)")

        st.plotly_chart(fig, use_container_width=True)

    def mostrar_grafico_mes_(df):
        st.subheader("📈 Evolução Mensal de Gastos por Fornecedor")

        # Criar filtro
        fornecedores =  sorted(df["FORNECEDOR"].unique())
        fornecedor_sel = st.selectbox("Filtrar por fornecedor", fornecedores)

        # Filtrar apenas na VIEW
        if fornecedor_sel != "Todos":
            df_plot = df[df["FORNECEDOR"] == fornecedor_sel]
        else:
            df_plot = df

        # Gerar gráfico
        fig = px.line(
            df_plot,
            x="MES",
            y="VALOR",
            color="FORNECEDOR",
            markers=True,
            title=f"Evolução Mensal de Gastos ({fornecedor_sel})"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Mostrar tabela formatada
        st.dataframe(
            df_plot[["FORNECEDOR", "MES", "VALOR_FORMATADO"]]
            .rename(columns={"VALOR_FORMATADO": "Gasto" ,"MES" : "Mes/Ano" }),
            use_container_width=True
        )

    def mostrar_grafico_meses_sem_comprar(df):
        st.subheader("📊 Tempo (em meses) desde a última compra de cada fornecedor")

        fig = px.bar(
            df,
            x="FORNECEDOR",
            y="MESES_DESDE_ULTIMA",
            title="Meses desde a Última Compra",
            text="MESES_DESDE_ULTIMA"
        )

        fig.update_traces(textposition="outside")
        fig.update_layout(xaxis_title="Fornecedor", yaxis_title="Meses Desde a Última Compra")

        st.plotly_chart(fig, use_container_width=True)