import pandas as pd


def processar_dados():
    df = pd.read_csv("data/sales.csv")
    print(df.head())
    print(df.shape)

    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["mes"] = df["data"].dt.to_period("M").astype(str)
    df["status"] = df["status"].str.strip().str.lower()
    df = df.drop_duplicates()

    df["receita"] = df["quantidade"] * df["preco_unitario"]

    df.to_csv("data/sales_etl.csv", index=False, decimal=",", sep=";")


if __name__ == "__main__":
    processar_dados()
