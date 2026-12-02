from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path
import re

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter
from sklearn.model_selection import StratifiedGroupKFold


RAIZ = Path(__file__).resolve().parents[1]
ARQUIVO = "quora_duplicate_questions_translated.csv"
VERSAO = "37cf776bec8df6248f21926d60c630e64eefd2ef"
FONTE = f"hf://datasets/luiseduardobrito/ptbr-quora-translated@{VERSAO}/{ARQUIVO}"
FONTE_HTTPS = f"https://huggingface.co/datasets/luiseduardobrito/ptbr-quora-translated/resolve/{VERSAO}/{ARQUIVO}"
COLUNAS = ["id", "qid1", "qid2", "question1", "question2", "is_duplicate"]
PERGUNTAS = ["question1", "question2"]
CHAVES = ["pergunta1_normalizada", "pergunta2_normalizada"]
ALVO = "is_duplicate"
SEMENTE = 42
TAMANHO_AMOSTRA = 5_000
NOMES_CLASSES = {0: "Sentidos diferentes", 1: "Sentidos equivalentes"}
CORES = {0: "#225B98", 1: "#B55620"}


def ler_base(entrada: str | None) -> pd.DataFrame:
    caminho_local = RAIZ / "dados" / "brutos" / ARQUIVO
    origem = entrada or (str(caminho_local) if caminho_local.is_file() else FONTE)
    try:
        return pd.read_csv(origem, usecols=COLUNAS)
    except ImportError:
        if origem != FONTE:
            raise
        return pd.read_csv(FONTE_HTTPS, usecols=COLUNAS)


def limpar_base(dados: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    resumo = {
        "linhas_brutas": len(dados),
        "tipos": {coluna: str(dados[coluna].dtype) for coluna in COLUNAS},
        "ausentes": dados[COLUNAS].isna().sum().to_dict(),
        "rotulos_brutos": dados[ALVO].value_counts().sort_index().to_dict(),
    }
    validos = dados.dropna(subset=COLUNAS).loc[lambda tabela: tabela[ALVO].isin([0, 1])].copy()
    for pergunta, chave in zip(PERGUNTAS, CHAVES):
        validos[chave] = (
            validos[pergunta].str.normalize("NFKC").str.casefold()
            .str.replace(r"\s+", " ", regex=True).str.strip()
        )
    validos = validos.loc[validos[CHAVES].ne("").all(axis=1)].copy()
    resumo["linhas_invalidas_ou_vazias"] = len(dados) - len(validos)
    if not validos["id"].is_unique:
        raise ValueError("O identificador do par precisa ser único para reproduzir a divisão.")

    primeira, segunda = validos[CHAVES[0]], validos[CHAVES[1]]
    mesma_pergunta_classe_zero = primeira.eq(segunda) & validos[ALVO].eq(0)
    resumo["pares_identicos_rotulados_como_diferentes"] = int(mesma_pergunta_classe_zero.sum())
    ordem_direta = primeira.le(segunda)
    validos["par_a"] = primeira.where(ordem_direta, segunda)
    validos["par_b"] = segunda.where(ordem_direta, primeira)
    colunas_par = ["par_a", "par_b"]
    rotulos_por_par = validos.groupby(colunas_par, sort=False)[ALVO].transform("nunique")
    conflitos = rotulos_por_par.gt(1)
    resumo["linhas_em_pares_com_rotulos_conflitantes"] = int(conflitos.sum())
    validos = validos.loc[~(mesma_pergunta_classe_zero | conflitos)]
    resumo["linhas_excluidas_por_inconsistencia"] = len(rotulos_por_par) - len(validos)
    unicos = validos.sort_values("id").drop_duplicates(subset=colunas_par)
    resumo["pares_repetidos_removidos"] = len(validos) - len(unicos)
    resumo["linhas_elegiveis"] = len(unicos)
    return unicos.drop(columns=colunas_par), resumo


def componentes(perguntas: pd.DataFrame) -> list[int]:
    """Conecta pares que compartilham ID ou texto normalizado de uma pergunta."""
    pais = list(range(len(perguntas)))
    primeiro_indice = {}

    def raiz(indice: int) -> int:
        while pais[indice] != indice:
            pais[indice] = pais[pais[indice]]
            indice = pais[indice]
        return indice

    colunas = ["qid1", "qid2", *CHAVES]
    for indice, (qid1, qid2, texto1, texto2) in enumerate(perguntas[colunas].itertuples(index=False, name=None)):
        for chave in (("id", qid1), ("id", qid2), ("texto", texto1), ("texto", texto2)):
            anterior = primeiro_indice.setdefault(chave, indice)
            pais[raiz(indice)] = raiz(anterior)
    return [raiz(indice) for indice in range(len(perguntas))]


def separar_amostra(pares: pd.DataFrame) -> tuple[dict[str, pd.DataFrame], pd.Series]:
    if len(pares) < TAMANHO_AMOSTRA:
        raise ValueError(f"São necessários {TAMANHO_AMOSTRA} pares elegíveis para este recorte.")
    amostra = pares.sample(n=TAMANHO_AMOSTRA, random_state=SEMENTE).reset_index(drop=True)
    grupos = pd.Series(componentes(amostra), index=amostra.index)
    divisor = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEMENTE)
    folds = [indices for _, indices in divisor.split(amostra, amostra[ALVO], grupos)]
    particoes = {
        "treino": amostra.iloc[np.concatenate(folds[2:])].sort_values("id"),
        "validacao": amostra.iloc[folds[1]].sort_values("id"),
        "teste": amostra.iloc[folds[0]].sort_values("id"),
    }
    for nome, tabela in particoes.items():
        if set(tabela[ALVO]) != {0, 1}:
            raise ValueError(f"A partição {nome} precisa conter as duas classes.")
    for esquerda, direita in combinations(particoes.values(), 2):
        ids_esquerda = set(esquerda["qid1"]) | set(esquerda["qid2"])
        ids_direita = set(direita["qid1"]) | set(direita["qid2"])
        textos_esquerda = set(esquerda[CHAVES[0]]) | set(esquerda[CHAVES[1]])
        textos_direita = set(direita[CHAVES[0]]) | set(direita[CHAVES[1]])
        if ids_esquerda & ids_direita or textos_esquerda & textos_direita:
            raise RuntimeError("Uma mesma pergunta apareceu em divisões diferentes.")
    return particoes, grupos


def jaccard(esquerda: str, direita: str) -> float:
    tokens_esquerda = set(re.findall(r"\w+", esquerda))
    tokens_direita = set(re.findall(r"\w+", direita))
    uniao = tokens_esquerda | tokens_direita
    return len(tokens_esquerda & tokens_direita) / len(uniao) if uniao else 0.0


def explorar_treino(treino: pd.DataFrame, figuras: Path) -> dict:
    figuras.mkdir(parents=True, exist_ok=True)
    treino = treino.copy()
    treino["sobreposicao"] = [
        jaccard(esquerda, direita)
        for esquerda, direita in treino[CHAVES].itertuples(index=False, name=None)
    ]
    contagens = treino[ALVO].value_counts().sort_index()
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

    fig, eixo = plt.subplots(figsize=(8.3, 4.1), layout="constrained")
    barras = eixo.barh(list(NOMES_CLASSES.values()), contagens, color=list(CORES.values()), height=0.54)
    etiquetas = [
        f"{n:,}".replace(",", ".") + f" ({n / len(treino) * 100:.1f}%)".replace(".", ",")
        for n in contagens
    ]
    eixo.bar_label(barras, labels=etiquetas, padding=7)
    eixo.set_xlim(0, contagens.max() * 1.27)
    eixo.invert_yaxis()
    eixo.set_xlabel("Número de pares")
    eixo.set_title("Distribuição dos rótulos no conjunto de treino", loc="left", weight="bold", pad=12)
    eixo.grid(axis="x", alpha=0.2)
    eixo.set_axisbelow(True)
    fig.savefig(figuras / "distribuicao_rotulos.png", dpi=180)
    plt.close(fig)

    fig, eixo = plt.subplots(figsize=(8.3, 4.5), layout="constrained")
    limites = np.linspace(0, 1, 11)
    for classe, nome in NOMES_CLASSES.items():
        valores = treino.loc[treino[ALVO].eq(classe), "sobreposicao"]
        eixo.hist(valores, bins=limites, weights=np.ones(len(valores)) / len(valores),
                  histtype="step", linewidth=2.4, color=CORES[classe], label=nome)
    eixo.set_xticks(limites, labels=[f"{p:.1f}".replace(".", ",") for p in limites])
    eixo.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    eixo.set(xlabel="Similaridade de Jaccard entre as palavras", ylabel="Proporção dentro da classe")
    eixo.set_title("Sobreposição de palavras por classe", loc="left", weight="bold", pad=12)
    eixo.legend(frameon=False)
    eixo.grid(axis="y", alpha=0.2)
    eixo.set_axisbelow(True)
    fig.savefig(figuras / "sobreposicao_lexical.png", dpi=180)
    plt.close(fig)

    comprimentos = pd.concat([treino[coluna].str.findall(r"\w+").str.len() for coluna in PERGUNTAS])
    return {
        "mediana_jaccard_por_classe": treino.groupby(ALVO)["sobreposicao"].median().to_dict(),
        "correlacao_jaccard_rotulo": float(treino["sobreposicao"].corr(treino[ALVO])),
        "comprimento_em_palavras": {chave: float(valor) for chave, valor in comprimentos.describe().items()},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepara a base Quora em português e gera a análise inicial.")
    parser.add_argument("--entrada", help="CSV local ou URL. O padrão procura o CSV local e depois usa a fonte publicada.")
    parser.add_argument("--saida", type=Path, default=RAIZ, help="Pasta na qual os resultados serão gravados.")
    argumentos = parser.parse_args()
    pares, resumo = limpar_base(ler_base(argumentos.entrada))
    particoes, grupos = separar_amostra(pares)

    processados = argumentos.saida / "dados" / "processados"
    processados.mkdir(parents=True, exist_ok=True)
    manifesto = []
    resumo["semente"] = SEMENTE
    resumo["grupos_na_amostra"] = grupos.nunique()
    resumo["maior_grupo_pares"] = int(grupos.value_counts().max())
    resumo["particoes"] = {}
    for nome, tabela in particoes.items():
        tabela[COLUNAS].to_csv(processados / f"{nome}.csv", index=False)
        manifesto.append(tabela[["id"]].assign(particao=nome))
        resumo["particoes"][nome] = {
            "pares": len(tabela),
            "rotulos": tabela[ALVO].value_counts().sort_index().to_dict(),
        }
    pd.concat(manifesto).sort_values("id").to_csv(processados / "particoes_ids.csv", index=False)

    resultados = argumentos.saida / "resultados"
    resumo["exploracao_treino"] = explorar_treino(particoes["treino"], resultados / "figuras")
    resumo_json = json.dumps(resumo, ensure_ascii=False, indent=2)
    (resultados / "resumo_exploratorio.json").write_text(resumo_json + "\n", encoding="utf-8")
    print(resumo_json)


if __name__ == "__main__":
    main()
