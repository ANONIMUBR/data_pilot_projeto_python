import pandas as pd


def formatar_moeda(valor: float) -> str:
    """Formata um número no padrão monetário brasileiro (ex: R$ 29.932,38)."""
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def formatar_percentual(valor: float) -> str:
    """Formata um percentual no padrão brasileiro (ex: 12,34%)."""
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{texto}%"


def pedidos_concluidos(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "concluido"].copy()


def receita_total(df: pd.DataFrame) -> float:
    validos = pedidos_concluidos(df)
    return float(validos["receita"].sum())


def total_pedidos(df: pd.DataFrame) -> int:
    return int(pedidos_concluidos(df)["pedido_id"].nunique())


def produtos_vendidos(df: pd.DataFrame) -> int:
    return int(pedidos_concluidos(df)["quantidade"].sum())


def clientes_unicos(df: pd.DataFrame) -> int:
    return int(pedidos_concluidos(df)["cliente_id"].nunique())


def ticket_medio(df: pd.DataFrame) -> float:
    pedidos = total_pedidos(df)
    if pedidos == 0:
        return 0.0
    return receita_total(df) / pedidos


def taxa_cancelamento(df: pd.DataFrame) -> float:
    total = df["pedido_id"].nunique()
    cancelados = df[df["status"] == "cancelado"]["pedido_id"].nunique()
    return (cancelados / total * 100) if total else 0.0


def receita_por_mes(df: pd.DataFrame) -> pd.DataFrame:
    validos = pedidos_concluidos(df)
    return (
        validos.groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
    )
