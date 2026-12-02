"""Aplica exploratoriamente o modelo congelado aos itens dos formulários do TCC.

Esta etapa não treina, recalibra nem altera o modelo. Os resultados são apenas
pares candidatos para revisão humana; a margem da SVM não é uma probabilidade
nem uma confirmação de redundância.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from itertools import combinations
from pathlib import Path
import shlex
import sys

import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn

try:
    from representacao_pares import PERGUNTAS
except ImportError:
    from src.representacao_pares import PERGUNTAS


RAIZ = Path(__file__).resolve().parents[1]
FONTE_PADRAO = RAIZ / "dados" / "formularios_tcc" / "README.md"
ARTEFATO_PADRAO = RAIZ / "resultados" / "modelos" / "pipeline_vencedor_validacao.joblib"
SAIDA_PADRAO = RAIZ / "resultados"


def sha256_bytes(conteudo: bytes) -> str:
    return hashlib.sha256(conteudo).hexdigest()


def ler_itens(caminho: Path) -> list[dict[str, str]]:
    """Lê somente linhas de tabela com códigos QL-Ixx ou PR-Ixx."""
    itens: list[dict[str, str]] = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        partes = [parte.strip() for parte in linha.strip().strip("|").split("|")]
        if len(partes) != 2:
            continue
        codigo, enunciado = partes
        if codigo.startswith(("QL-I", "PR-I")) and enunciado:
            itens.append({"codigo": codigo, "instrumento": "QUALIPEN" if codigo.startswith("QL-") else "PENRISK", "enunciado": enunciado})
    if len(itens) != 37 or len({item["codigo"] for item in itens}) != 37:
        raise ValueError(f"Esperados 37 itens com códigos únicos; encontrados {len(itens)}.")
    return itens


def grupo(item_a: dict[str, str], item_b: dict[str, str]) -> str:
    if item_a["instrumento"] == item_b["instrumento"]:
        return "qualipen" if item_a["instrumento"] == "QUALIPEN" else "penrisk"
    return "entre_instrumentos"


def json_seguro(valor: object) -> object:
    if isinstance(valor, dict):
        return {str(chave): json_seguro(item) for chave, item in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [json_seguro(item) for item in valor]
    if isinstance(valor, (np.integer, np.floating, np.bool_)):
        return valor.item()
    if isinstance(valor, np.ndarray):
        return valor.tolist()
    return valor


def analisar(fonte: Path, artefato: Path, saida: Path) -> dict:
    nomes_saida = ("pares_formularios_todos.csv", "pares_candidatos_formularios.csv", "resumo_formularios_tcc.json")
    existentes = [saida / nome for nome in nomes_saida if (saida / nome).exists()]
    if existentes:
        raise FileExistsError("Saídas já existentes; interrompido para preservar revisão humana: " + ", ".join(map(str, existentes)))
    if not fonte.is_file():
        raise FileNotFoundError(f"Fonte dos itens não encontrada: {fonte}")
    if not artefato.is_file():
        raise FileNotFoundError(f"Artefato do modelo não encontrado: {artefato}")
    relatorio_final = artefato.parent / "avaliacao_final_teste.json"
    if not relatorio_final.is_file():
        raise FileNotFoundError(f"Relatório final não encontrado: {relatorio_final}")
    artefato_bytes = artefato.read_bytes()
    hash_artefato = sha256_bytes(artefato_bytes)
    relatorio = json.loads(relatorio_final.read_text(encoding="utf-8"))
    hash_registrado = relatorio.get("insumos", {}).get("sha256_artefato_vencedor")
    if not hash_registrado or hash_registrado != hash_artefato:
        raise ValueError("O hash do artefato não coincide com o registrado na avaliação final.")
    itens = ler_itens(fonte)
    pares: list[dict[str, object]] = []
    for item_a, item_b in combinations(itens, 2):
        pares.append({
            "item_a": item_a["codigo"],
            "item_b": item_b["codigo"],
            "instrumento_a": item_a["instrumento"],
            "instrumento_b": item_b["instrumento"],
            "grupo": grupo(item_a, item_b),
            "question1": item_a["enunciado"],
            "question2": item_b["enunciado"],
        })
    if len(pares) != 666:
        raise AssertionError(f"Esperados 666 pares; encontrados {len(pares)}.")

    pacote = joblib.load(io.BytesIO(artefato_bytes))
    representador = pacote["representador"]
    modelo = pacote["modelo"]
    tabela = pd.DataFrame(pares)
    atributos = representador.transformar(tabela[list(PERGUNTAS)])
    tabela["classe_prevista"] = modelo.predict(atributos).astype(int)
    tabela["margem_svm_nao_calibrada"] = modelo.decision_function(atributos).astype(float)
    tabela["sugestao_modelo"] = np.where(tabela["classe_prevista"].eq(1), "candidato_para_revisao", "sem_sinal_modelo")
    candidatos = tabela.loc[tabela["classe_prevista"].eq(1)].copy()
    for quadro in (tabela, candidatos):
        quadro["revisao_humana"] = ""
        quadro["justificativa"] = ""

    saida.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(saida / "pares_formularios_todos.csv", index=False)
    candidatos.to_csv(saida / "pares_candidatos_formularios.csv", index=False)
    resumo = {
        "comando": shlex.join(sys.argv),
        "argumentos": list(sys.argv),
        "executavel_python": sys.executable,
        "diretorio_execucao": str(Path.cwd()),
        "versoes": {"python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}", "numpy": np.__version__, "pandas": pd.__version__, "scikit_learn": sklearn.__version__, "scipy": scipy.__version__, "joblib": joblib.__version__},
        "fonte": {"arquivo": str(fonte), "sha256": sha256_bytes(fonte.read_bytes()), "itens": len(itens)},
        "modelo": {"artefato": str(artefato), "sha256": hash_artefato, "nome": pacote.get("metadados", {}).get("modelo"), "margem_nao_calibrada": True, "nao_e_probabilidade": True},
        "avaliacao_final": {"arquivo": str(relatorio_final), "sha256_artefato_verificado": hash_artefato, "hash_registrado": hash_registrado},
        "pares": {"total": len(tabela), "candidatos_classe_1": int(len(candidatos)), "por_grupo": tabela["grupo"].value_counts().sort_index().to_dict(), "candidatos_por_grupo": candidatos["grupo"].value_counts().sort_index().to_dict(), "por_classe_prevista": tabela["classe_prevista"].value_counts().sort_index().to_dict()},
        "interpretacao": "Pares classe 1 são candidatos para revisão humana. O resultado é exploratório, sem confirmação de redundância e sem interpretação clínica.",
    }
    (saida / "resumo_formularios_tcc.json").write_text(json.dumps(json_seguro(resumo), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return resumo


def main() -> None:
    parser = argparse.ArgumentParser(description="Aplica exploratoriamente o pipeline congelado aos formulários do TCC.")
    parser.add_argument("--fonte", type=Path, default=FONTE_PADRAO)
    parser.add_argument("--artefato", type=Path, default=ARTEFATO_PADRAO)
    parser.add_argument("--saida", type=Path, default=SAIDA_PADRAO)
    args = parser.parse_args()
    print(json.dumps(analisar(args.fonte, args.artefato, args.saida), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
