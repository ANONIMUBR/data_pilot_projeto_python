import json
import os
from collections.abc import Callable
from decimal import Decimal
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from src.metrics import (
    clientes_unicos,
    pedidos_concluidos,
    produtos_vendidos,
    receita_por_mes,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    total_pedidos,
)

MODELO_PADRAO = "openrouter/free"
MAX_RODADAS_FERRAMENTA = 3

FERRAMENTAS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "resumo_vendas",
            "description": (
                "Retorna os principais indicadores consolidados dos pedidos concluídos: "
                "receita total, total de pedidos, produtos vendidos, clientes únicos e ticket médio."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_mensal",
            "description": "Retorna a receita dos pedidos concluídos agrupada por mês.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "taxa_cancelamento",
            "description": "Retorna a taxa de cancelamento dos pedidos, em percentual.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def executar_ferramenta(nome: str, df: pd.DataFrame) -> dict[str, object]:
    """Executa uma ferramenta pelo nome e devolve as métricas calculadas em Python."""
    ferramentas: dict[str, Callable[[], dict[str, object]]] = {
        "resumo_vendas": lambda: {
            "pedidos_concluidos": len(pedidos_concluidos(df)),
            "receita_total": round(receita_total(df), 2),
            "total_pedidos": total_pedidos(df),
            "produtos_vendidos": produtos_vendidos(df),
            "clientes_unicos": clientes_unicos(df),
            "ticket_medio": round(ticket_medio(df), 2),
        },
        "receita_mensal": lambda: {
            "receita_mensal": [
                {"mes": row["mes"], "receita": round(float(row["receita"]), 2)}
                for row in receita_por_mes(df).to_dict(orient="records")
            ]
        },
        "taxa_cancelamento": lambda: {
            "taxa_cancelamento": round(taxa_cancelamento(df), 2)
        },
    }

    ferramenta = ferramentas.get(nome)
    return ferramenta() if ferramenta else {"erro": f"Ferramenta desconhecida: {nome}"}


def executar_agente(cliente: OpenRouter, pergunta: str, df: pd.DataFrame) -> str:
    mensagens: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "Você é um assistente de análise de vendas do DataPilot. "
                "Responda em português do Brasil, de forma clara e objetiva, sem inventar números. "
                "Use as ferramentas disponíveis quando precisar de dados; elas são a única fonte permitida. "
                "Formate valores monetários no padrão brasileiro (exemplo: R$ 29.932,38)."
            ),
        },
        {"role": "user", "content": pergunta},
    ]

    for _ in range(MAX_RODADAS_FERRAMENTA):
        resposta = cliente.chat.send(
            model=os.getenv("OPENROUTER_MODEL", MODELO_PADRAO),
            messages=mensagens,
            tools=FERRAMENTAS,
            tool_choice="auto",
        )
        mensagem = resposta.choices[0].message
        chamadas = mensagem.tool_calls or []

        if not chamadas:
            return (
                mensagem.content
                if isinstance(mensagem.content, str)
                else "O modelo não retornou uma resposta válida."
            )

        mensagens.append(mensagem.model_dump(exclude_none=True))
        for chamada in chamadas:
            try:
                json.loads(chamada.function.arguments or "{}")
            except json.JSONDecodeError:
                resultado: dict[str, object] = {"erro": "Argumentos inválidos para a ferramenta."}
            else:
                resultado = executar_ferramenta(chamada.function.name, df)

            mensagens.append(
                {
                    "role": "tool",
                    "tool_call_id": chamada.id,
                    "content": json.dumps(
                        resultado,
                        ensure_ascii=False,
                        default=_converter_json,
                    ),
                }
            )

    return "Não foi possível concluir a análise no número permitido de consultas."


def perguntar_openrouter(pergunta: str, df: pd.DataFrame) -> str:
    load_dotenv()
    chave_api = os.getenv("OPENROUTER_API_KEY")

    if not chave_api:
        return "Defina OPENROUTER_API_KEY no arquivo .env para conversar com os dados."

    try:
        with OpenRouter(api_key=chave_api) as cliente:
            return executar_agente(cliente, pergunta, df)
    except Exception as erro:
        print(erro)
        return "Não foi possível conectar ao OpenRouter. Tente novamente."


def _converter_json(valor: object):
    if isinstance(valor, Decimal):
        return str(valor)
    raise TypeError(f"Tipo não suportado: {type(valor).__name__}")
