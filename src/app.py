import pandas as pd
import plotly.express as px
import streamlit as st

from src import metrics as me
from src.llm import perguntar_openrouter


@st.cache_data
def carregar_dados() -> pd.DataFrame:
    return pd.read_csv("data/sales_etl.csv", decimal=",", sep=";")


def exibir_painel():
    df = carregar_dados()

    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
    ):
        with st.container(gap="xxsmall"):
            st.title(
                ":material/space_dashboard: :violet[DataPilot]",
                anchor=False,
            )
            st.caption("Visão consolidada das vendas por categoria e período")

        st.badge(
            "Painel de vendas",
            icon=":material/space_dashboard:",
            color="violet",
        )

    st.space("small")

    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        wrap=False,
    ):
        with st.container(gap="xxsmall"):
            st.subheader(":material/tune: Controle", anchor=False)
            st.caption("Filtre a visualização por categoria")

        categorias = st.pills(
            "Categorias",
            sorted(df["categoria"].unique()),
            selection_mode="multi",
            wrap=False,
            key="categorias",
        )

    df_filtrado = df[df["categoria"].isin(categorias)] if categorias else df
    dados_mensais = me.receita_por_mes(df_filtrado)

    st.space("small")

    painel_receita, painel_secundario = st.columns([1.65, 1])

    painel_receita.metric(
        ":violet-badge[:material/paid: Receita total]",
        me.formatar_moeda(me.receita_total(df_filtrado)),
        border=True,
        height=200,
        chart_data=dados_mensais["receita"],
        chart_type="area",
        delta_color="violet",
    )

    with painel_secundario:
        st.metric(
            ":blue-badge[:material/receipt_long: Pedidos]",
            me.total_pedidos(df_filtrado),
            border=True,
            height=94,
        )

        st.metric(
            ":green-badge[:material/analytics: Ticket médio]",
            me.formatar_moeda(me.ticket_medio(df_filtrado)),
            border=True,
            height=94,
        )

    col_clientes, col_cancelamento = st.columns(2)
    col_clientes.metric(
        ":orange-badge[:material/group: Clientes únicos]",
        me.clientes_unicos(df_filtrado),
        border=True,
    )
    col_cancelamento.metric(
        ":red-badge[:material/cancel: Taxa de cancelamento]",
        me.formatar_percentual(me.taxa_cancelamento(df_filtrado)),
        border=True,
    )

    dados_grafico = dados_mensais.copy()
    dados_grafico["receita_fmt"] = dados_grafico["receita"].apply(me.formatar_moeda)

    fig = px.line(
        dados_grafico,
        x="mes",
        y="receita",
        markers=True,
        custom_data=["receita_fmt"],
    )

    fig.update_traces(
        line={"color": "#cba6f7", "width": 3},
        marker={"color": "#b4befe", "size": 7},
        fill="tozeroy",
        fillcolor="rgba(203, 166, 247, 0.08)",
        hovertemplate="<b>%{x}</b><br>Receita: %{customdata[0]}<extra></extra>",
    )

    fig.update_layout(
        height=380,
        margin={"l": 20, "r": 20, "t": 20, "b": 16},
        hovermode="x unified",
        xaxis_title=None,
        yaxis_title=None,
        separators=",.",
    )

    fig.update_yaxes(tickprefix="R$ ", tickformat=",.2f")

    with st.container(border=True):
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            st.subheader(":material/show_chart: Receita por mês", anchor=False)
            st.badge("Mensal", color="blue")

        st.plotly_chart(
            fig,
            width="stretch",
            config={
                "displayModeBar": False,
                "scrollZoom": False,
            },
        )


def exibir_chat():
    st.markdown(
        """
        <style>
        [data-testid="stChatMessage"] p { font-size: 1.05rem; line-height: 1.6; }
        [data-testid="stChatInput"] textarea { font-size: 1.05rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
    ):
        with st.container(gap="xxsmall"):
            st.title(":material/forum: :violet[Conversa com os dados]", anchor=False)
            st.caption("Pergunte em português sobre os indicadores calculados em Python.")

        st.badge(
            "Assistente IA",
            icon=":material/robot_2:",
            color="violet",
        )

    mensagens = st.session_state.setdefault("mensagens_chat", [])
    for mensagem in mensagens:
        with st.chat_message(mensagem["role"], avatar=mensagem.get("avatar")):
            st.write(mensagem["content"])

    if pergunta := st.chat_input("Faça uma pergunta sobre as vendas..."):
        mensagens.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.write(pergunta)

        with st.chat_message("assistant", avatar=":material/robot_2:"):
            with st.spinner("Consultando..."):
                resposta = perguntar_openrouter(pergunta, carregar_dados())
            st.write(resposta)

        mensagens.append(
            {
                "role": "assistant",
                "content": resposta,
                "avatar": ":material/robot_2:",
            }
        )


def main():
    st.set_page_config(
        page_title="DataPilot",
        page_icon=":material/analytics:",
        layout="wide",
    )

    paginas = [
        st.Page(exibir_painel, title="Painel", icon=":material/space_dashboard:"),
        st.Page(exibir_chat, title="Conversa com os dados", icon=":material/forum:"),
    ]

    navegacao = st.navigation(paginas)
    navegacao.run()


if __name__ == "__main__":
    main()
