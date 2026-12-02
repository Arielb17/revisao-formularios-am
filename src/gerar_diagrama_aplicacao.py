"""Gera o diagrama da arquitetura da aplicação desktop para o artigo SBC."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "resultados" / "figuras" / "arquitetura_aplicacao.png"


def gerar(caminho: Path = SAIDA) -> None:
    fig, ax = plt.subplots(figsize=(13.5, 4.2), dpi=180)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 4.2)
    ax.axis("off")

    boxes = [
        (0.25, "Revisor humano", "Insere dois\nenunciados"),
        (2.9, "Interface desktop", "Tkinter\nvalida entradas"),
        (5.55, "Pipeline salvo", "TF-IDF + atributos\nLinearSVC"),
        (8.2, "Saída", "Classe + escore\nJaccard auxiliar"),
        (10.85, "Revisão", "Interpretação\nhumana"),
    ]
    width, height, y = 2.25, 1.3, 1.85
    for x, title, description in boxes:
        patch = FancyBboxPatch(
            (x, y), width, height,
            boxstyle="round,pad=0.04,rounding_size=0.10",
            linewidth=1.5,
            edgecolor="#274060",
            facecolor="#edf4fb",
        )
        ax.add_patch(patch)
        ax.text(x + width / 2, y + 0.87, title, ha="center", va="center", fontsize=11, weight="bold", color="#14213d")
        ax.text(x + width / 2, y + 0.40, description, ha="center", va="center", fontsize=9.5, color="#334155")

    for x in (2.55, 5.20, 7.85, 10.50):
        ax.annotate("", xy=(x + 0.29, 2.50), xytext=(x, 2.50), arrowprops={"arrowstyle": "-|>", "lw": 1.5, "color": "#52677f"})

    ax.text(6.75, 1.18, "Sem retreinamento na aplicação; as perguntas não são armazenadas.", ha="center", va="center", fontsize=9.5, color="#475569")
    ax.text(6.75, 0.63, "A saída orienta a revisão e não confirma redundância nem produz avaliação clínica.", ha="center", va="center", fontsize=9, color="#475569")
    fig.tight_layout(pad=0.5)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    gerar()
