"""Complemento da análise exploratória usando exclusivamente o treino.

O script descreve atributos numéricos derivados dos dois enunciados. Ele não
consulta validação ou teste e não ajusta qualquer modelo; seu objetivo é
documentar distribuições, valores extremos e relações observadas no treino.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


RAIZ = Path(__file__).resolve().parents[1]
TREINO = RAIZ / "dados" / "processados" / "treino.csv"
FIGURA_DISTRIBUICOES = RAIZ / "resultados" / "figuras" / "distribuicoes_atributos_treino.png"
FIGURA_CORRELACAO = RAIZ / "resultados" / "figuras" / "correlacao_atributos_treino.png"
RESUMO = RAIZ / "resultados" / "resumo_atributos_treino.json"
COLUNAS = ["question1", "question2", "is_duplicate"]


def tokens(texto: str) -> set[str]:
    return set(re.findall(r"\w+", str(texto).casefold(), flags=re.UNICODE))


def atributos(treino: pd.DataFrame) -> pd.DataFrame:
    """Calcula atributos descritivos por par sem usar informação externa."""
    linhas: list[dict[str, float | int]] = []
    for pergunta_a, pergunta_b, rotulo in treino[COLUNAS].itertuples(index=False, name=None):
        tokens_a, tokens_b = tokens(pergunta_a), tokens(pergunta_b)
        uniao = tokens_a | tokens_b
        linhas.append(
            {
                "palavras_question1": len(tokens_a),
                "palavras_question2": len(tokens_b),
                "diferenca_absoluta_palavras": abs(len(tokens_a) - len(tokens_b)),
                "intersecao_palavras": len(tokens_a & tokens_b),
                "uniao_palavras": len(uniao),
                "jaccard": len(tokens_a & tokens_b) / len(uniao) if uniao else 0.0,
                "is_duplicate": int(rotulo),
            }
        )
    return pd.DataFrame(linhas)


def resumo_estatistico(dados: pd.DataFrame) -> dict:
    atributos_numericos = [
        "palavras_question1",
        "palavras_question2",
        "diferenca_absoluta_palavras",
        "intersecao_palavras",
        "uniao_palavras",
        "jaccard",
    ]
    estatisticas = dados[atributos_numericos].describe().round(6).to_dict()
    correlacoes = dados[atributos_numericos + ["is_duplicate"]].corr(method="spearman").round(6)
    return {
        "fonte": "dados/processados/treino.csv",
        "particao": "treino",
        "linhas": int(len(dados)),
        "atributos": atributos_numericos,
        "estatisticas_descritivas": estatisticas,
        "correlacao_spearman": correlacoes.to_dict(),
        "interpretacao": {
            "escopo": "As correlações descrevem associações monotônicas no treino; não demonstram causalidade nem validade clínica.",
            "outliers": "Valores extremos foram mantidos. O relatório do treino deve considerar o contexto dos enunciados antes de qualquer remoção.",
        },
    }


def gerar_figuras(dados: pd.DataFrame, caminho_distribuicoes: Path, caminho_correlacao: Path) -> None:
    nomes = [
        "palavras_question1",
        "palavras_question2",
        "diferenca_absoluta_palavras",
        "intersecao_palavras",
        "uniao_palavras",
        "jaccard",
    ]
    rotulos = ["Q1", "Q2", "Diferença", "Interseção", "União", "Jaccard"]
    figura, eixos = plt.subplots(3, 2, figsize=(7.2, 8.2), layout="constrained")
    for eixo, nome, rotulo in zip(eixos.flat, nomes, rotulos):
        eixo.hist(dados[nome], bins=20, color="#225B98", alpha=0.82, edgecolor="white")
        eixo.set_title(rotulo, fontsize=12, weight="bold")
        eixo.set_ylabel("Frequência")
        eixo.set_xlabel("Valor")
        eixo.grid(axis="y", alpha=0.2)
    figura.suptitle("Distribuição dos atributos derivados no treino", fontsize=15, weight="bold")
    caminho_distribuicoes.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(caminho_distribuicoes, dpi=220)
    plt.close(figura)

    figura, eixo_cor = plt.subplots(figsize=(7.2, 5.8), layout="constrained")
    matriz = dados[nomes].corr(method="spearman").to_numpy()
    imagem = eixo_cor.imshow(matriz, vmin=-1, vmax=1, cmap="RdBu_r")
    eixo_cor.set_xticks(range(len(rotulos)), rotulos, rotation=35, ha="right", fontsize=10)
    eixo_cor.set_yticks(range(len(rotulos)), rotulos, fontsize=10)
    eixo_cor.set_title("Correlação de Spearman no treino", fontsize=14, weight="bold", pad=12)
    for linha in range(len(rotulos)):
        for coluna in range(len(rotulos)):
            eixo_cor.text(coluna, linha, f"{matriz[linha, coluna]:.2f}", ha="center", va="center", fontsize=9)
    figura.colorbar(imagem, ax=eixo_cor, fraction=0.046, pad=0.04)
    caminho_correlacao.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(caminho_correlacao, dpi=220)
    plt.close(figura)


def main() -> None:
    parser = argparse.ArgumentParser(description="Analisa atributos derivados somente do treino.")
    parser.add_argument("--sobrescrever", action="store_true", help="Permite substituir os dois resultados.")
    args = parser.parse_args()
    if not TREINO.is_file():
        raise FileNotFoundError(f"Arquivo do treino não encontrado: {TREINO}")
    if (RESUMO.exists() or FIGURA_DISTRIBUICOES.exists() or FIGURA_CORRELACAO.exists()) and not args.sobrescrever:
        raise FileExistsError("Resultados já existem; use --sobrescrever para regenerá-los.")

    tabela = pd.read_csv(TREINO, usecols=COLUNAS)
    if tabela[COLUNAS].isna().any().any():
        raise ValueError("O treino contém ausentes nas colunas analisadas.")
    dados = atributos(tabela)
    saida = resumo_estatistico(dados)
    saida["sha256_treino"] = hashlib.sha256(TREINO.read_bytes()).hexdigest()
    RESUMO.parent.mkdir(parents=True, exist_ok=True)
    RESUMO.write_text(json.dumps(saida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    gerar_figuras(dados, FIGURA_DISTRIBUICOES, FIGURA_CORRELACAO)
    print(json.dumps(saida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
