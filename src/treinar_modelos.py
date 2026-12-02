"""Compara modelos na validação para classificar pares semanticamente equivalentes.

Este script lê apenas treino.csv e validacao.csv. O arquivo teste.csv permanece
reservado para uma etapa posterior, depois que o modelo e os parâmetros forem
congelados.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shlex
import sys
import warnings

import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.svm import LinearSVC

try:
    from representacao_pares import RepresentadorPares, validar_tabela
except ImportError:  # permite executar também como módulo
    from src.representacao_pares import RepresentadorPares, validar_tabela


SEMENTE = 42
RAIZ = Path(__file__).resolve().parents[1]


def json_seguro(valor: object) -> object:
    """Converte tipos de bibliotecas numéricas em valores serializáveis."""
    if isinstance(valor, dict):
        return {str(chave): json_seguro(item) for chave, item in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [json_seguro(item) for item in valor]
    if isinstance(valor, (np.integer, np.floating, np.bool_)):
        return valor.item()
    if isinstance(valor, np.ndarray):
        return valor.tolist()
    if valor is None or isinstance(valor, (str, int, float, bool)):
        return valor
    return str(valor)


def carregar_particao(caminho: Path, nome: str) -> pd.DataFrame:
    tabela = pd.read_csv(caminho)
    validar_tabela(tabela, nome)
    return tabela


def candidatos() -> list[tuple[str, object, dict]]:
    """Retorna uma grade pequena e explícita para a comparação."""
    return [
        ("regressao_logistica_C_0.5", LogisticRegression(C=0.5, max_iter=2000, random_state=SEMENTE), {}),
        ("regressao_logistica_C_1.0", LogisticRegression(C=1.0, max_iter=2000, random_state=SEMENTE), {}),
        ("svm_linear_C_0.5", LinearSVC(C=0.5, max_iter=20000, random_state=SEMENTE), {}),
        ("svm_linear_C_1.0", LinearSVC(C=1.0, max_iter=20000, random_state=SEMENTE), {}),
        (
            "random_forest_150_arvores",
            RandomForestClassifier(n_estimators=150, max_depth=None, random_state=SEMENTE, n_jobs=-1, class_weight="balanced"),
            {},
        ),
    ]


def avaliar(modelo: object, atributos: object, rotulos: pd.Series) -> dict:
    previsoes = modelo.predict(atributos)
    if hasattr(modelo, "predict_proba"):
        scores = modelo.predict_proba(atributos)[:, 1]
    else:
        scores = modelo.decision_function(atributos)
    matriz = confusion_matrix(rotulos, previsoes, labels=[0, 1])
    return {
        "acuracia": float(accuracy_score(rotulos, previsoes)),
        "f1_classe_1": float(f1_score(rotulos, previsoes, pos_label=1)),
        "precisao_classe_1": float(precision_score(rotulos, previsoes, pos_label=1, zero_division=0)),
        "revocacao_classe_1": float(recall_score(rotulos, previsoes, pos_label=1, zero_division=0)),
        "auc_roc": float(roc_auc_score(rotulos, scores)),
        "matriz_confusao_labels_0_1": matriz.tolist(),
    }


def executar(dados: Path, saida: Path) -> dict:
    treino = carregar_particao(dados / "treino.csv", "treino")
    validacao = carregar_particao(dados / "validacao.csv", "validacao")
    representador = RepresentadorPares.ajustar_no_treino(treino)
    atributos_treino = representador.transformar(treino)
    atributos_validacao = representador.transformar(validacao)
    resultados: list[dict] = []
    modelos: dict[str, object] = {}
    for nome, modelo, parametros in candidatos():
        with warnings.catch_warnings(record=True) as avisos:
            warnings.simplefilter("always", ConvergenceWarning)
            modelo.fit(atributos_treino, treino["is_duplicate"])
        avisos_convergencia = [str(aviso.message) for aviso in avisos if issubclass(aviso.category, ConvergenceWarning)]
        sem_aviso_convergencia = not avisos_convergencia
        parametros_completos = modelo.get_params(deep=True)
        registro = {
            "modelo": nome,
            "parametros": json_seguro(parametros_completos),
            "sem_aviso_convergencia": sem_aviso_convergencia,
            "elegivel_selecao": sem_aviso_convergencia,
            "avisos_convergencia": avisos_convergencia,
            "metricas_validacao": avaliar(modelo, atributos_validacao, validacao["is_duplicate"]) if sem_aviso_convergencia else None,
        }
        resultados.append(registro)
        if sem_aviso_convergencia:
            modelos[nome] = modelo

    elegiveis = [item for item in resultados if item["elegivel_selecao"]]
    saida.mkdir(parents=True, exist_ok=True)
    if not elegiveis:
        _gravar_relatorio(saida, dados, representador, resultados, None)
        raise RuntimeError("Nenhum candidato convergiu; o experimento foi abortado sem selecionar um modelo.")
    vencedor = max(elegiveis, key=lambda item: (item["metricas_validacao"]["f1_classe_1"], item["metricas_validacao"]["auc_roc"]))
    _gravar_relatorio(saida, dados, representador, resultados, vencedor)
    pd.DataFrame([
        {"modelo": item["modelo"], "sem_aviso_convergencia": item["sem_aviso_convergencia"], "elegivel_selecao": item["elegivel_selecao"], "avisos_convergencia": " | ".join(item["avisos_convergencia"]), **(item["metricas_validacao"] or {})}
        for item in resultados
    ]).to_csv(saida / "comparacao_validacao.csv", index=False)
    joblib.dump({
        "representador": representador,
        "modelo": modelos[vencedor["modelo"]],
        "metadados": vencedor,
        "criterio_selecao": "maior F1 da classe 1; desempate por AUC-ROC",
    }, saida / "pipeline_vencedor_validacao.joblib")
    return vencedor


def _gravar_relatorio(saida: Path, dados: Path, representador: RepresentadorPares, resultados: list[dict], vencedor: dict | None) -> None:
    """Registra candidatos, inclusive avisos de não convergência, em JSON."""
    hashes = {
        nome: hashlib.sha256((dados / f"{nome}.csv").read_bytes()).hexdigest()
        for nome in ("treino", "validacao")
    }
    (saida / "metricas_validacao.json").write_text(
        json.dumps({
            "comando": shlex.join(sys.argv),
            "argumentos": list(sys.argv),
            "executavel_python": sys.executable,
            "diretorio_execucao": str(Path.cwd()),
            "versoes": {
                "python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
                "numpy": np.__version__,
                "pandas": pd.__version__,
                "scikit_learn": sklearn.__version__,
                "scipy": scipy.__version__,
                "joblib": joblib.__version__,
            },
            "semente": SEMENTE,
            "criterio_selecao": "maior F1 da classe 1; desempate por AUC-ROC",
            "particoes_usadas": ["treino.csv", "validacao.csv"],
            "representacao": representador.metadados(),
            "parametros_tfidf": json_seguro(representador.vectorizer.get_params(deep=True)),
            "sha256_csvs": hashes,
            "candidatos": resultados,
            "vencedor": vencedor,
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Treina e compara modelos usando treino e validação.")
    parser.add_argument("--dados", type=Path, default=RAIZ / "dados" / "processados")
    parser.add_argument("--saida", type=Path, default=RAIZ / "resultados" / "modelos")
    args = parser.parse_args()
    vencedor = executar(args.dados, args.saida)
    print(json.dumps(vencedor, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
