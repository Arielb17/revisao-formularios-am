# Dicionário da base de perguntas

Cada linha representa um par de perguntas do Quora. As perguntas foram traduzidas automaticamente do inglês para o português. A coluna `is_duplicate` contém o rótulo herdado da base original.

| Campo | Tipo no CSV | Ausentes (n / %) | Descrição | Uso no trabalho |
| --- | --- | ---: | --- | --- |
| `id` | Inteiro | 0 (0,00%) | Identificador do par, único no CSV. | Registrar quais pares entraram em cada partição. |
| `qid1` | Inteiro | 0 (0,00%) | Identificador da primeira pergunta na base original. | Agrupar pares que compartilham uma pergunta. |
| `qid2` | Inteiro | 0 (0,00%) | Identificador da segunda pergunta na base original. | Agrupar pares que compartilham uma pergunta. |
| `question1` | Texto | 0 (0,00%) | Enunciado traduzido da primeira pergunta. | Entrada para extrair características do par. |
| `question2` | Texto | 0 (0,00%) | Enunciado traduzido da segunda pergunta. | Entrada para extrair características do par. |
| `is_duplicate` | Inteiro binário | 0 (0,00%) | `0`: sentidos diferentes. `1`: sentidos considerados equivalentes na anotação de origem. | Alvo supervisionado. |

Na auditoria, os textos foram normalizados em Unicode (NFKC), comparados em minúsculas e com espaços uniformizados. Palavras de negação, números e pontuação foram preservados nessa etapa. Para detectar repetições, a comparação dos pares considera as duas ordens possíveis. Dois enunciados com os mesmos termos podem continuar a pedir informações diferentes.

Na base bruta, 255.026 dos 404.289 pares têm rótulo 0 e 149.263 têm rótulo 1. A limpeza excluiu 782 registros inconsistentes e retirou 6.883 ocorrências repetidas, preservando uma ocorrência por par restante. O relatório de auditoria em `resultados/resumo_exploratorio.json` registra as contagens e os tamanhos das partições.

- [Base traduzida em português](https://huggingface.co/datasets/luiseduardobrito/ptbr-quora-translated)
- [Base original e termos de uso não comercial](https://www.kaggle.com/datasets/quora/question-pairs-dataset)
