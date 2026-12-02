"""Avalia uma única vez o pipeline selecionado no conjunto de teste.

O pipeline é carregado do artefato salvo na validação. Este script não refaz
ajuste do TF-IDF, não treina o modelo e não altera limiar ou parâmetros.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import shlex
import sys

import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

try:
    from representacao_pares import validar_tabela
except ImportError:  # permite executar também como módulo
    from src.representacao_pares import validar_tabela


RAIZ = Path(__file__).resolve().parents[1]


def sha256_bytes(conteudo: bytes) -> str:
    """Calcula SHA-256 a partir dos bytes já carregados."""
    return hashlib.sha256(conteudo).hexdigest()


def avaliar(dados: Path, artefato: Path, saida: Path) -> dict:
    """Carrega o teste e o pipeline salvo, sem qualquer refit."""
    if saida.exists():
        raise FileExistsError(
            f"O arquivo de saída já existe: {saida}. Remova-o ou escolha outro caminho para evitar reavaliação acidental."
        )
    if not artefato.is_file():
        raise FileNotFoundError(f"Artefato vencedor não encontrado: {artefato}")
    teste_path = dados / "teste.csv"
    if not teste_path.is_file():
        raise FileNotFoundError(f"CSV de teste não encontrado: {teste_path}")

    relatorio_path = artefato.parent / "metricas_validacao.json"
    if not relatorio_path.is_file():
        raise FileNotFoundError(f"Relatório de validação não encontrado: {relatorio_path}")
    relatorio = json.loads(relatorio_path.read_text(encoding="utf-8"))
    vencedor_relatorio = relatorio.get("vencedor") or {}

    pacote = joblib.load(artefato)
    representador = pacote["representador"]
    modelo = pacote["modelo"]
    metadados_vencedor = pacote.get("metadados", {})
    nome_pacote = metadados_vencedor.get("modelo")
    nome_relatorio = vencedor_relatorio.get("modelo")
    if not nome_pacote or nome_pacote != nome_relatorio:
        raise ValueError("O modelo vencedor do artefato não coincide com o vencedor registrado na validação.")
    criterio_selecao = relatorio.get("criterio_selecao")
    if not criterio_selecao:
        raise KeyError("O relatório de validação não contém o critério de seleção.")

    # O único CSV lido por esta etapa é o teste reservado, em uma única leitura.
    teste_bytes = teste_path.read_bytes()
    teste = pd.read_csv(io.BytesIO(teste_bytes))
    validar_tabela(teste, "teste")

    atributos = representador.transformar(teste)
    rotulos = teste["is_duplicate"]
    previsoes = modelo.predict(atributos)
    if hasattr(modelo, "predict_proba"):
        scores = modelo.predict_proba(atributos)[:, 1]
    else:
        scores = modelo.decision_function(atributos)
    matriz = confusion_matrix(rotulos, previsoes, labels=[0, 1])

    resultado = {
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
        "insumos": {
            "particao": "teste.csv",
            "sha256_teste": sha256_bytes(teste_bytes),
            "sha256_artefato_vencedor": sha256_bytes(artefato.read_bytes()),
            "artefato": str(artefato),
        },
        "amostras": {
            "total": int(len(teste)),
            "rotulos": {str(chave): int(valor) for chave, valor in rotulos.value_counts().sort_index().items()},
        },
        "vencedor": {
            "modelo": nome_relatorio,
            "parametros": vencedor_relatorio.get("parametros"),
            "criterio_selecao": criterio_selecao,
            "sem_aviso_convergencia": vencedor_relatorio.get("sem_aviso_convergencia"),
            "avisos_convergencia_na_validacao": vencedor_relatorio.get("avisos_convergencia", []),
        },
        "metricas_teste": {
            "acuracia": float(accuracy_score(rotulos, previsoes)),
            "f1_classe_1": float(f1_score(rotulos, previsoes, pos_label=1)),
            "precisao_classe_1": float(precision_score(rotulos, previsoes, pos_label=1, zero_division=0)),
            "revocacao_classe_1": float(recall_score(rotulos, previsoes, pos_label=1, zero_division=0)),
            "auc_roc": float(roc_auc_score(rotulos, scores)),
            "matriz_confusao_labels_0_1": matriz.tolist(),
        },
    }
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return resultado


def main() -> None:
    parser = argparse.ArgumentParser(description="Avalia o pipeline vencedor uma única vez no teste.")
    parser.add_argument("--dados", type=Path, default=RAIZ / "dados" / "processados")
    parser.add_argument("--artefato", type=Path, default=RAIZ / "resultados" / "modelos" / "pipeline_vencedor_validacao.joblib")
    parser.add_argument("--saida", type=Path, default=RAIZ / "resultados" / "modelos" / "avaliacao_final_teste.json")
    args = parser.parse_args()
    resultado = avaliar(args.dados, args.artefato, args.saida)
    print(json.dumps(resultado["metricas_teste"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
