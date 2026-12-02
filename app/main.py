"""Interface desktop para revisar pares de perguntas sinalizados pelo modelo.

Uso:
    python app/main.py

A aplicação carrega o pipeline persistido em ``resultados/modelos``. Ela não
treina novamente, não recalibra o classificador e não interpreta o resultado
como diagnóstico ou risco clínico.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

import joblib
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
ARTIFACT = ROOT / "resultados" / "modelos" / "pipeline_vencedor_validacao.joblib"

# O artefato serializado referencia RepresentadorPares, que está em src/.
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def tokens(text: str) -> set[str]:
    """Retorna tokens simples apenas para a descrição lexical auxiliar."""
    return set(re.findall(r"\w+", text.casefold(), flags=re.UNICODE))


def jaccard(left: str, right: str) -> float:
    left_tokens, right_tokens = tokens(left), tokens(right)
    union = left_tokens | right_tokens
    return len(left_tokens & right_tokens) / len(union) if union else 0.0


class ReviewApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Revisão de redundância semântica")
        self.root.geometry("840x690")
        self.root.minsize(700, 580)
        self.root.configure(bg="#f5f7fb")

        self.package: dict[str, object] | None = None
        self.load_error: str | None = None
        try:
            self.package = joblib.load(ARTIFACT)
        except Exception as exc:  # a mensagem aparece na própria interface
            self.load_error = f"Não foi possível carregar o pipeline:\n{exc}"

        self._configure_style()
        self._build_ui()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", background="#f5f7fb", foreground="#14213d", font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background="#f5f7fb", foreground="#4b5563", font=("Segoe UI", 10))
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Card.TLabel", background="#ffffff", foreground="#14213d", font=("Segoe UI", 10, "bold"))
        style.configure("Info.TLabel", background="#ffffff", foreground="#4b5563", font=("Segoe UI", 9))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"))

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root, padding=24)
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="Revisão de redundância semântica", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            outer,
            text="Compare duas perguntas e use o resultado como apoio à revisão humana de formulários.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 18))

        cards = ttk.Frame(outer)
        cards.pack(fill="x", expand=True)
        cards.columnconfigure(0, weight=1, uniform="question-card")
        cards.columnconfigure(1, weight=1, uniform="question-card")
        self.left_text = self._question_card(cards, "Pergunta 1")
        self.right_text = self._question_card(cards, "Pergunta 2")

        ttk.Button(outer, text="Analisar par", style="Primary.TButton", command=self.analyze).pack(anchor="e", pady=14)

        result = ttk.Frame(outer, style="Card.TFrame", padding=16)
        result.pack(fill="both", expand=True)
        ttk.Label(result, text="Resultado", style="Card.TLabel").pack(anchor="w")
        # Mantém a quebra de linha dentro da janela mínima, mesmo com o padding.
        self.result_title = ttk.Label(result, text="Preencha as duas perguntas para começar.", style="Info.TLabel", wraplength=580)
        self.result_title.pack(anchor="w", pady=(12, 4))
        self.result_detail = ttk.Label(result, text="", style="Info.TLabel", wraplength=580, justify="left")
        self.result_detail.pack(anchor="w")

        warning = (
            "Uso acadêmico exploratório. O escore de decisão/confiança relativo do SVM é não calibrado: "
            "margem > 0 favorece a classe 1 e margem < 0 favorece a classe 0; não é percentual nem probabilidade. "
            "Classe 1 é apenas um candidato para revisão; classe 0 não prova ausência de redundância. "
            "O modelo foi treinado no Quora traduzido, portanto a mudança de domínio limita a interpretação nos "
            "formulários clínicos. A ferramenta não diagnostica nem estima risco clínico."
        )
        ttk.Label(result, text=warning, style="Info.TLabel", wraplength=580, justify="left").pack(anchor="w", pady=(18, 0))

        if self.load_error:
            self.result_title.configure(text="Pipeline indisponível", foreground="#b42318")
            self.result_detail.configure(text=self.load_error)

    def _question_card(self, parent: ttk.Frame, title: str) -> tk.Text:
        card = ttk.Frame(parent, style="Card.TFrame", padding=12)
        column = 0 if title == "Pergunta 1" else 1
        card.grid(row=0, column=column, sticky="nsew", padx=(0, 8) if column == 0 else (8, 0))
        parent.rowconfigure(0, weight=1)
        ttk.Label(card, text=title, style="Card.TLabel").pack(anchor="w", pady=(0, 8))
        text = tk.Text(card, width=1, height=7, wrap="word", relief="solid", borderwidth=1, font=("Segoe UI", 10), undo=True)
        text.pack(fill="both", expand=True)
        return text

    def analyze(self) -> None:
        left, right = self.left_text.get("1.0", "end").strip(), self.right_text.get("1.0", "end").strip()
        if not left or not right:
            messagebox.showerror("Entrada inválida", "Digite uma pergunta em cada campo antes de analisar.")
            return
        if not tokens(left) or not tokens(right):
            messagebox.showerror("Entrada inválida", "Cada pergunta precisa conter pelo menos uma palavra ou termo.")
            return
        if self.package is None:
            messagebox.showerror("Pipeline indisponível", self.load_error or "Artefato não carregado.")
            return

        try:
            table = pd.DataFrame({"question1": [left], "question2": [right]})
            representer = self.package["representador"]
            model = self.package["modelo"]
            features = representer.transformar(table[["question1", "question2"]])
            predicted = int(model.predict(features)[0])
            margin = float(model.decision_function(features)[0])
            lexical = representer.vectorizer.transform(table[["question1", "question2"]].stack().astype(str))
            lexical_empty = [lexical.getrow(index).nnz == 0 for index in range(2)]
        except Exception as exc:
            messagebox.showerror("Erro na análise", f"Não foi possível analisar o par:\n{exc}")
            return

        if predicted == 1:
            title = "Candidato a possível redundância — revise manualmente"
            color = "#9a3412"
        else:
            title = "Sem sinal de redundância pelo modelo"
            color = "#166534"
        self.result_title.configure(text=title, foreground=color)
        overlap = jaccard(left, right)
        lexical_note = ""
        if any(lexical_empty):
            empty_names = [name for name, empty in zip(("Pergunta 1", "Pergunta 2"), lexical_empty) if empty]
            lexical_note = (
                "\nAviso: " + ", ".join(empty_names)
                + " não possui termos no vocabulário aprendido no treino; interprete o sinal com cautela."
            )
        self.result_detail.configure(
            text=(
                f"Classe prevista: {predicted}\n"
                f"Margem de decisão SVM (não calibrada): {margin:.4f}\n"
                f"Sobreposição lexical de Jaccard (auxiliar descritivo): {overlap:.3f}\n\n"
                "A decisão deve ser conferida considerando o objetivo, o período e o contexto de cada pergunta."
                f"{lexical_note}"
            )
        )


def main() -> None:
    app_root = tk.Tk()
    ReviewApp(app_root)
    app_root.mainloop()


if __name__ == "__main__":
    main()
