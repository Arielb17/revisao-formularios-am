"""Construção da representação numérica de pares de perguntas.

O vetorizar é ajustado somente com as perguntas do treino. Para um par, a
representação usa diferença absoluta e produto elemento a elemento; ambas são
simétricas, portanto a ordem das perguntas não muda o vetor produzido.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer


COLUNAS = ["id", "qid1", "qid2", "question1", "question2", "is_duplicate"]
PERGUNTAS = ("question1", "question2")


@dataclass
class RepresentadorPares:
    """Vetoriza perguntas e transforma pares em atributos para os modelos."""

    vectorizer: TfidfVectorizer

    @classmethod
    def ajustar_no_treino(cls, treino: pd.DataFrame) -> "RepresentadorPares":
        """Ajusta o vocabulário somente nas duas colunas do treino."""
        validar_tabela(treino, "treino")
        vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            min_df=2,
            sublinear_tf=True,
            strip_accents=None,
        )
        textos = pd.concat([treino[PERGUNTAS[0]], treino[PERGUNTAS[1]]], ignore_index=True)
        vectorizer.fit(textos.astype(str))
        return cls(vectorizer)

    def transformar(self, pares: pd.DataFrame) -> sparse.csr_matrix:
        """Transforma pares em uma matriz esparsa, sem reajustar o vetorizar."""
        validar_perguntas(pares, "pares")
        esquerda = self.vectorizer.transform(pares[PERGUNTAS[0]].astype(str))
        direita = self.vectorizer.transform(pares[PERGUNTAS[1]].astype(str))
        diferenca = abs(esquerda - direita)
        produto = esquerda.multiply(direita)
        numericas = _atributos_numericos(pares, esquerda, direita)
        return sparse.hstack([diferenca, produto, sparse.csr_matrix(numericas)], format="csr")

    def metadados(self) -> dict:
        """Retorna parâmetros úteis para registrar a representação no relatório."""
        return {
            "tipo": "tfidf_par_simetrico",
            "ngram_range": list(self.vectorizer.ngram_range),
            "min_df": self.vectorizer.min_df,
            "sublinear_tf": self.vectorizer.sublinear_tf,
            "vocabulario": len(self.vectorizer.vocabulary_),
            "atributos": "|v1-v2|, v1*v2, min_palavras, max_palavras, diferença de palavras, jaccard, cosseno",
        }


def validar_tabela(tabela: pd.DataFrame, nome: str) -> None:
    """Verifica uma partição supervisionada, incluindo o rótulo."""
    faltantes = [coluna for coluna in COLUNAS if coluna not in tabela.columns]
    if faltantes:
        raise ValueError(f"{nome}: colunas ausentes: {', '.join(faltantes)}")
    if tabela[list(PERGUNTAS) + ["is_duplicate"]].isna().any().any():
        raise ValueError(f"{nome}: há valores ausentes nas perguntas ou no rótulo.")
    if not set(tabela["is_duplicate"].astype(int).unique()).issubset({0, 1}):
        raise ValueError(f"{nome}: is_duplicate deve conter apenas 0 e 1.")


def validar_perguntas(tabela: pd.DataFrame, nome: str) -> None:
    """Valida uma tabela de inferência que contém apenas as duas perguntas."""
    faltantes = [coluna for coluna in PERGUNTAS if coluna not in tabela.columns]
    if faltantes:
        raise ValueError(f"{nome}: colunas de perguntas ausentes: {', '.join(faltantes)}")
    if tabela[list(PERGUNTAS)].isna().any().any():
        raise ValueError(f"{nome}: há valores ausentes nas perguntas.")


def _tokens(texto: str) -> set[str]:
    return set(re.findall(r"\w+", str(texto).casefold(), flags=re.UNICODE))


def _atributos_numericos(
    pares: pd.DataFrame,
    esquerda: sparse.spmatrix,
    direita: sparse.spmatrix,
) -> np.ndarray:
    """Calcula atributos simples que complementam o TF-IDF."""
    linhas: list[list[float]] = []
    # O vetorizar usa normalização L2. O produto linha a linha, dividido pelas
    # normas (caso a configuração seja alterada no futuro), é o cosseno sem
    # materializar uma matriz N x N.
    produto_linhas = np.asarray(esquerda.multiply(direita).sum(axis=1)).ravel()
    norma_esquerda = np.sqrt(np.asarray(esquerda.multiply(esquerda).sum(axis=1)).ravel())
    norma_direita = np.sqrt(np.asarray(direita.multiply(direita).sum(axis=1)).ravel())
    denominador = norma_esquerda * norma_direita
    similaridade = np.divide(produto_linhas, denominador, out=np.zeros_like(produto_linhas), where=denominador != 0)
    for indice, (texto_a, texto_b) in enumerate(pares[list(PERGUNTAS)].itertuples(index=False, name=None)):
        tokens_a, tokens_b = _tokens(texto_a), _tokens(texto_b)
        uniao = tokens_a | tokens_b
        jaccard = len(tokens_a & tokens_b) / len(uniao) if uniao else 0.0
        palavras_a, palavras_b = len(tokens_a), len(tokens_b)
        linhas.append([
            float(min(palavras_a, palavras_b)),
            float(max(palavras_a, palavras_b)),
            float(abs(palavras_a - palavras_b)),
            float(jaccard),
            float(similaridade[indice]),
        ])
    return np.asarray(linhas, dtype=np.float32)
