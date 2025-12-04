import pandas as pd
from dateutil.relativedelta import relativedelta
from datetime import datetime

class DashbordModel:
    def __init__(self, file):
        self.df = pd.read_excel(file)
        self.df["VALOR"] = pd.to_numeric(self.df["VALOR"], errors="coerce")
        self.df["QUANTIDADE"] = pd.to_numeric(self.df["QUANTIDADE"], errors="coerce")
        self.df["DATA_ULTIMA_COMPRA"] = pd.to_datetime(self.df["DATA_ULTIMA_COMPRA"], errors="coerce")

    def indicadores_principais(self):
        df = self.df
        return {
            "total_produtos": df["PRODUTO"].nunique(),
            "total_quantidade": df["QUANTIDADE"].sum(),
            "valor_medio": df["VALOR"].mean(),
            "valor_max": df["VALOR"].max(),
            "valor_min": df["VALOR"].min(),
            "fornecedores_unicos": df["FORNECEDOR"].nunique(),
            "ultima_data": df["DATA_ULTIMA_COMPRA"].max(),
        }

    def tabela_quantidade(self):
        return self.df[["PRODUTO", "QUANTIDADE"]].sort_values("QUANTIDADE", ascending=False)

    def tabela_valores(self):
        df = self.df.sort_values("VALOR", ascending=True).copy()
        df["VALOR"] = df["VALOR"].apply(lambda x: f"R${x:,.2f}")
        return df[["PRODUTO", "VALOR", "FORNECEDOR"]]

    def fornecedores_agrupados(self):
        df = self.df.groupby("FORNECEDOR", as_index=False)["VALOR"].sum()
        df["VALOR_FORMATADO"] = df["VALOR"].apply(lambda x: f"R${x:,.2f}")
        return df

    def valores_por_mes(self):
        df = self.df.copy()

        # Garantir que DATA_ULTIMA_COMPRA é datetime
        df["DATA_ULTIMA_COMPRA"] = pd.to_datetime(df["DATA_ULTIMA_COMPRA"], errors="coerce")

        # Criar coluna do mês (YYYY/MM)
        df["MES"] = (
            df["DATA_ULTIMA_COMPRA"]
            .dt.to_period("M")
            .astype(str)
            .str.replace("-", "/")
        )

        # Agrupar por fornecedor + mês
        df_mes = df.groupby(["FORNECEDOR", "MES"], as_index=False)["VALOR"].sum()

        # Ordenar por fornecedor e mês
        df_mes = df_mes.sort_values(["FORNECEDOR", "MES"])

        # Criar coluna formatada
        df_mes["VALOR_FORMATADO"] = df_mes["VALOR"].apply(
            lambda v: f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        )

        return df_mes

    def valores_por_fornecedor(self):
        df = self.df.copy()

        # Garantir que DATA_ULTIMA_COMPRA é datetime
        df["DATA_ULTIMA_COMPRA"] = pd.to_datetime(df["DATA_ULTIMA_COMPRA"], errors="coerce")

        # Criar colunas de MÊS e ANO
        df["MES"] = df["DATA_ULTIMA_COMPRA"].dt.month
        df["ANO"] = df["DATA_ULTIMA_COMPRA"].dt.year

        return df

    def meses_desde_ultima_compra(self):
        df = self.df.copy()

        # agrupa para pegar a última compra de cada fornecedor
        df_last = df.groupby("FORNECEDOR", as_index=False)["DATA_ULTIMA_COMPRA"].max()

        # calcula diferença em meses
        hoje = datetime.today()
        df_last["MESES_DESDE_ULTIMA"] = df_last["DATA_ULTIMA_COMPRA"].apply(
            lambda d: relativedelta(hoje, pd.to_datetime(d)).months +
                      relativedelta(hoje, pd.to_datetime(d)).years * 12
        )

        return df_last[["FORNECEDOR", "DATA_ULTIMA_COMPRA", "MESES_DESDE_ULTIMA"]]