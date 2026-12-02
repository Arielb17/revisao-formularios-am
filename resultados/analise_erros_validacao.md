# Análise de erros na validação

Esta análise foi gerada por `src/analisar_erros_validacao.py`. Ela usa somente `treino.csv` para o diagnóstico de comprimentos e `validacao.csv` para os erros. O pipeline salvo é apenas carregado: não há novo ajuste, treinamento ou alteração de limiar.

## Contagens

Na validação, com 1.000 pares, a matriz de confusão na ordem dos rótulos `[0, 1]` foi `[[493, 147], [165, 195]]`:

- Verdadeiros negativos: 493.
- Falsos positivos: 147.
- Falsos negativos: 165.
- Verdadeiros positivos: 195.
- Acurácia: 0,6880; F1 da classe 1: 0,5556; precisão: 0,5702; revocação: 0,5417.

## Exemplos qualitativos

| Tipo de erro | Rótulo real | Previsão | Par de perguntas | Leitura cautelosa |
| --- | ---: | ---: | --- | --- |
| Falso positivo | 0 | 1 | “Quais são alguns dos lanches mais populares de Kerala?” × “Qual é a cozinha popular em Kerala?” | Os enunciados compartilham tema e vocabulário, mas perguntam por informações diferentes. A sobreposição lexical pode contribuir para um sinal incorreto. |
| Falso negativo | 1 | 0 | “Podes dar-me algum conselho sobre perder peso?” × “Como posso começar a perder peso?” | Os enunciados podem expressar uma intenção próxima com formulações diferentes. O modelo não sinalizou este par. |

Os exemplos são ilustrativos, não demonstram uma causa geral para os erros. Como a fonte é uma tradução do Quora, construções pouco naturais e escolhas lexicais da tradução também podem influenciar as previsões. A conclusão é restrita à validação e não deve ser generalizada aos formulários QUALIPEN/PENRISK.

## Comprimentos extremos no treino

Foram contadas palavras nas 6.000 ocorrências de enunciado do treino (duas por par). Q1=8, mediana=10, Q3=14 e IQR=6; o limite superior de Tukey foi 23 palavras. Foram marcadas 331 ocorrências (5,52%), com máximo de 63 palavras. Elas foram mantidas: comprimento isolado não justifica exclusão e os casos devem ser inspecionados como possíveis enunciados compostos ou narrativos.

## Rastreabilidade

- Comando: `src/analisar_erros_validacao.py --sobrescrever`
- Python: `3.12.14`; pandas `2.2.3`; scikit-learn `1.8.0`; scipy `1.18.1`; joblib `1.6.0`.
- SHA-256 de `treino.csv`: `15271a5e0397bbdc0b4e59ee4698690cf9c1ad52f5ea3141898da2baab6655c3`.
- SHA-256 de `validacao.csv`: `b807951d40e1bc7263516f3ca036cc474e52e3f48fb46c2914e921a6af0747b8`.
- SHA-256 do artefato: `c2bdaf764ecc6baecb831d44afff8062370732820bcb296a18c1b43343f8901b`.
