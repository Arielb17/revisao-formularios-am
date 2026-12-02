"""Gera uma análise reproduzível de erros na validação e de comprimentos extremos.

Esta etapa é descritiva: carrega o modelo persistido, não faz ``fit`` e lê
somente treino.csv e validacao.csv. O conjunto reservado para avaliação final
não participa desta análise.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import shlex
import sys
from pathlib import Path
import re

import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

try:
    from representacao_pares import validar_tabela
except ImportError:
    from src.representacao_pares import validar_tabela


RAIZ = Path(__file__).resolve().parents[1]
PADRAO_DADOS = RAIZ / "dados" / "processados"
PADRAO_ARTEFATO = RAIZ / "resultados" / "modelos" / "pipeline_vencedor_validacao.joblib"
PADRAO_SAIDA = RAIZ / "resultados" / "analise_erros_validacao.md"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def contar_palavras(series: pd.Series) -> pd.Series:
    return series.map(lambda value: len(re.findall(r"\w+", str(value), flags=re.UNICODE)))


def fmt_int(value: int) -> str:
    """Formata inteiros no padrão brasileiro, sem arredondamento."""
    return f"{int(value):,}".replace(",", ".")


def fmt_float(value: float, casas: int = 4) -> str:
    """Formata decimais no padrão brasileiro."""
    return f"{float(value):.{casas}f}".replace(".", ",")


def exemplo_proximo(
    tabela: pd.DataFrame,
    rotulos: np.ndarray,
    previsoes: np.ndarray,
    margens: np.ndarray,
    rotulo: int,
    previsto: int,
    perguntas: tuple[str, str],
) -> tuple[str, str, float]:
    """Retorna o par documentado, confirmando seu rótulo e sua previsão."""
    alvo = (rotulos == rotulo) & (previsoes == previsto)
    for esquerda, direita in (perguntas, perguntas[::-1]):
        achados = np.flatnonzero(alvo & tabela["question1"].eq(esquerda).to_numpy() & tabela["question2"].eq(direita).to_numpy())
        if len(achados):
            i = int(achados[0])
            return str(tabela.iloc[i]["question1"]), str(tabela.iloc[i]["question2"]), float(margens[i])
    raise ValueError(
        "O par qualitativo esperado não foi encontrado na validação com "
        f"rótulo={rotulo} e previsão={previsto}; relatório interrompido para "
        "não associar uma interpretação a outro exemplo."
    )


def gerar(dados: Path, artefato: Path, saida: Path, sobrescrever: bool = False) -> str:
    if saida.exists() and not sobrescrever:
        raise FileExistsError(f"O relatório já existe: {saida}. Use --sobrescrever somente para regenerá-lo de forma explícita.")
    treino_path, validacao_path = dados / "treino.csv", dados / "validacao.csv"
    if not treino_path.is_file() or not validacao_path.is_file():
        raise FileNotFoundError("treino.csv e validacao.csv são necessários para esta análise.")
    if not artefato.is_file():
        raise FileNotFoundError(f"Artefato não encontrado: {artefato}")

    treino_bytes = treino_path.read_bytes()
    validacao_bytes = validacao_path.read_bytes()
    treino = pd.read_csv(io.BytesIO(treino_bytes))
    validacao = pd.read_csv(io.BytesIO(validacao_bytes))
    validar_tabela(treino, "treino")
    validar_tabela(validacao, "validacao")

    pacote = joblib.load(artefato)
    representador, modelo = pacote["representador"], pacote["modelo"]
    atributos = representador.transformar(validacao)
    y = validacao["is_duplicate"].to_numpy()
    previsoes = modelo.predict(atributos)
    margens = np.asarray(modelo.decision_function(atributos), dtype=float)
    matriz = confusion_matrix(y, previsoes, labels=[0, 1])

    palavras = contar_palavras(pd.concat([treino["question1"], treino["question2"]], ignore_index=True))
    q1, q3 = palavras.quantile([0.25, 0.75])
    iqr = q3 - q1
    limite = q3 + 1.5 * iqr
    extremos = palavras > limite

    fp = exemplo_proximo(
        validacao, y, previsoes, margens, 0, 1,
        ("Quais são alguns dos lanches mais populares de Kerala?", "Qual é a cozinha popular em Kerala?"),
    )
    fn = exemplo_proximo(
        validacao, y, previsoes, margens, 1, 0,
        ("Podes dar-me algum conselho sobre perder peso?", "Como posso começar a perder peso?"),
    )
    relatorio = f"""# Análise de erros na validação

Esta análise foi gerada por `src/analisar_erros_validacao.py`. Ela usa somente `treino.csv` para o diagnóstico de comprimentos e `validacao.csv` para os erros. O pipeline salvo é apenas carregado: não há novo ajuste, treinamento ou alteração de limiar.

## Contagens

Na validação, com {fmt_int(len(validacao))} pares, a matriz de confusão na ordem dos rótulos `[0, 1]` foi `{matriz.tolist()}`:

- Verdadeiros negativos: {fmt_int(matriz[0, 0])}.
- Falsos positivos: {fmt_int(matriz[0, 1])}.
- Falsos negativos: {fmt_int(matriz[1, 0])}.
- Verdadeiros positivos: {fmt_int(matriz[1, 1])}.
- Acurácia: {fmt_float(accuracy_score(y, previsoes))}; F1 da classe 1: {fmt_float(f1_score(y, previsoes))}; precisão: {fmt_float(precision_score(y, previsoes))}; revocação: {fmt_float(recall_score(y, previsoes))}.

## Exemplos qualitativos

| Tipo de erro | Rótulo real | Previsão | Par de perguntas | Leitura cautelosa |
| --- | ---: | ---: | --- | --- |
| Falso positivo | 0 | 1 | “{fp[0]}” × “{fp[1]}” | Os enunciados compartilham tema e vocabulário, mas perguntam por informações diferentes. A sobreposição lexical pode contribuir para um sinal incorreto. |
| Falso negativo | 1 | 0 | “{fn[0]}” × “{fn[1]}” | Os enunciados podem expressar uma intenção próxima com formulações diferentes. O modelo não sinalizou este par. |

Os exemplos são ilustrativos, não demonstram uma causa geral para os erros. Como a fonte é uma tradução do Quora, construções pouco naturais e escolhas lexicais da tradução também podem influenciar as previsões. A conclusão é restrita à validação e não deve ser generalizada aos formulários QUALIPEN/PENRISK.

## Comprimentos extremos no treino

Foram contadas palavras nas {fmt_int(len(palavras))} ocorrências de enunciado do treino (duas por par). Q1={q1:.0f}, mediana={palavras.median():.0f}, Q3={q3:.0f} e IQR={iqr:.0f}; o limite superior de Tukey foi {limite:.0f} palavras. Foram marcadas {fmt_int(extremos.sum())} ocorrências ({fmt_float(extremos.mean() * 100, 2)}%), com máximo de {fmt_int(palavras.max())} palavras. Elas foram mantidas: comprimento isolado não justifica exclusão e os casos devem ser inspecionados como possíveis enunciados compostos ou narrativos.

## Rastreabilidade

- Comando: `{shlex.join(sys.argv)}`
- Python: `{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}`; pandas `{pd.__version__}`; scikit-learn `{sklearn.__version__}`; scipy `{scipy.__version__}`; joblib `{joblib.__version__}`.
- SHA-256 de `treino.csv`: `{sha256_bytes(treino_bytes)}`.
- SHA-256 de `validacao.csv`: `{sha256_bytes(validacao_bytes)}`.
- SHA-256 do artefato: `{sha256_bytes(artefato.read_bytes())}`.
"""
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(relatorio, encoding="utf-8")
    return relatorio


def main() -> None:
    parser = argparse.ArgumentParser(description="Reproduz a análise de erros somente na validação.")
    parser.add_argument("--dados", type=Path, default=PADRAO_DADOS)
    parser.add_argument("--artefato", type=Path, default=PADRAO_ARTEFATO)
    parser.add_argument("--saida", type=Path, default=PADRAO_SAIDA)
    parser.add_argument("--sobrescrever", action="store_true")
    args = parser.parse_args()
    gerar(args.dados, args.artefato, args.saida, args.sobrescrever)
    print(f"Relatório gravado em {args.saida}")


if __name__ == "__main__":
    main()
