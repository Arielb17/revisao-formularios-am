# Registro do experimento de classificação

Este arquivo preserva decisões, comandos e resultados medidos para elaboração posterior do artigo SBC. Os resultados abaixo foram obtidos em execução; não são estimativas nem valores planejados.

## Dados e protocolo

- Fonte: versão `37cf776bec8df6248f21926d60c630e64eefd2ef` da base Quora traduzida para português, conforme a referência e o hash registrados em `README.md`.
- A base bruta contém 404.289 pares; após limpeza e remoção de duplicatas, 396.624 pares ficaram elegíveis.
- A amostra experimental tem 5.000 pares, com semente 42: 3.000 treino, 1.000 validação e 1.000 teste. As partições têm aproximadamente 64% de rótulo 0 e 36% de rótulo 1.
- A auditoria confirmou IDs de perguntas e textos normalizados sem sobreposição entre partições. Os manifestos original e regenerado coincidiram; os CSVs mantidos em `dados/processados/` correspondem a esse manifesto.
- O rótulo positivo (`is_duplicate=1`) representa pares considerados semanticamente equivalentes na anotação de origem. O estudo sinaliza possíveis pares para revisão humana; não faz diagnóstico nem estima risco clínico.

## Representação e modelos

- O vocabulário TF-IDF foi ajustado exclusivamente com as perguntas do treino: palavras e bigramas (`ngram_range=(1, 2)`), `min_df=2`, minúsculas, frequência sublinear e normalização L2. Não foram removidas stopwords, preservando termos de negação.
- Cada par foi representado simetricamente por diferença absoluta e produto elemento a elemento entre os vetores TF-IDF, acrescidos do mínimo e máximo de palavras distintas, diferença absoluta nessa contagem, Jaccard e cosseno.
- Foram comparadas regressão logística (`C=0,5` e `C=1`), SVM linear (`C=0,5` e `C=1`) e Random Forest (150 árvores, `class_weight=balanced`). Semente dos estimadores: 42.
- Seleção exclusivamente na validação: maior F1 da classe 1; desempate por AUC-ROC. O teste ficou reservado até a seleção do modelo e foi consultado uma única vez, sem reajuste do TF-IDF, do modelo ou do limiar.

## Resultados de validação

| Modelo | Acurácia | F1 (classe 1) | Precisão (classe 1) | Revocação (classe 1) | AUC-ROC | Situação da execução |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Regressão logística, C=0,5 | 0,6770 | 0,4865 | 0,5688 | 0,4250 | 0,7434 | Sem aviso de convergência |
| Regressão logística, C=1 | 0,6870 | 0,5086 | 0,5848 | 0,4500 | 0,7514 | Sem aviso de convergência |
| SVM linear, C=0,5 | 0,6880 | **0,5556** | 0,5702 | 0,5417 | 0,7459 | Selecionado; sem aviso com `max_iter=20000` |
| SVM linear, C=1 | — | — | — | — | — | Excluído: aviso de não convergência com `max_iter=20000` |
| Random Forest, 150 árvores | 0,7070 | 0,5236 | 0,6314 | 0,4472 | **0,7775** | Execução concluída sem aviso; maior AUC-ROC na validação |

O SVM linear com `C=0,5` foi escolhido pelo critério pré-definido de F1 da classe 1. A matriz de confusão na validação, na ordem `[0, 1]`, foi `[[493, 147], [165, 195]]`. A Random Forest apresentou AUC-ROC maior, mas F1 menor; portanto, não venceu o critério de seleção. A segunda configuração de SVM foi registrada com aviso de não convergência e não participou da seleção.

### Análise de erros na validação

A matriz indica 147 falsos positivos e 165 falsos negativos, além de 493 verdadeiros negativos e 195 verdadeiros positivos. Foram inspecionados exemplos próximos da fronteira de decisão: um falso positivo sobre lanches/cozinha em Kerala compartilha tema e vocabulário, mas pergunta por informações distintas; um falso negativo sobre aconselhamento e início de perda de peso tem formulações diferentes para uma intenção próxima. Esses casos ilustram erros possíveis, sem provar suas causas. Os exemplos, números e interpretação estão em `resultados/analise_erros_validacao.md`. A análise é reproduzível por `src/analisar_erros_validacao.py`; ela usa treino e validação, não altera o modelo e não lê o teste.

### Valores extremos no comprimento dos enunciados

Na parte exploratória do treino, o comprimento foi contado em palavras para as 6.000 ocorrências de enunciado (duas por par, incluindo eventuais repetições entre pares). Q1=8, mediana=10, Q3=14 e IQR=6; pelo limite superior de Tukey (`Q3 + 1,5 × IQR`), ocorrências acima de 23 palavras foram marcadas para inspeção. Foram 331 ocorrências (5,52%), com máximo de 63 palavras. Esses casos podem ser enunciados compostos ou narrativos; foram mantidos, pois tamanho isolado não justifica exclusão e o modelo deve lidar com a variedade observada. O cálculo foi feito somente no treino e não foi usado para filtrar dados.

### Distribuições e correlações dos atributos derivados

Como complemento da AED, `src/analisar_atributos_treino.py` descreveu seis atributos derivados por par: quantidades de tokens distintos em Q1 e Q2, diferença absoluta, interseção, união e Jaccard. O script usa somente os 3.000 pares de treino e não ajusta modelos. `resultados/figuras/distribuicoes_atributos_treino.png` mostra os seis histogramas; `resultados/figuras/correlacao_atributos_treino.png` mostra a matriz de Spearman. No treino, Q1 e Q2 tiveram correlação ρ=0,528; interseção e Jaccard, ρ=0,827; união e Jaccard, ρ=−0,574; Jaccard e o rótulo, ρ=0,362. As relações de Jaccard com interseção e união decorrem parcialmente da própria definição da métrica e não devem ser tratadas como evidências independentes. As associações são descritivas, não causais, e não demonstram validade clínica. Nenhum valor extremo foi removido. O JSON com estatísticas completas e o hash do treino está em `resultados/resumo_atributos_treino.json`.

## Avaliação final no teste

O modelo selecionado na validação foi avaliado uma vez no conjunto de teste, sem retreinamento. A avaliação usou 1.000 pares (640 rótulo 0 e 360 rótulo 1). O avaliador impede sobrescrever o resultado existente, e `avaliacao_final_teste.json` registra a execução realizada.

| Acurácia | F1 (classe 1) | Precisão (classe 1) | Revocação (classe 1) | AUC-ROC |
| ---: | ---: | ---: | ---: | ---: |
| 0,7180 | 0,5841 | 0,6226 | 0,5500 | 0,7628 |

Matriz de confusão no teste, ordem `[0, 1]`: `[[520, 120], [162, 198]]`.

## Aplicação exploratória aos formulários

- O artefato vencedor foi aplicado sem retreinamento ou recalibração aos 37 enunciados de QUALIPEN e PENRISK.
- Foram enumerados 666 pares não ordenados: 276 intrainstrumento QUALIPEN, 78 intrainstrumento PENRISK e 312 entre instrumentos.
- O modelo classificou 40 pares como classe 1/candidatos para revisão: 38 QUALIPEN, 1 PENRISK e 1 entre instrumentos. Os demais 626 ficaram na classe 0.
- A margem da SVM é um valor de decisão não calibrado, não uma probabilidade. Classe 1 não confirma redundância.
- Os arquivos `pares_formularios_todos.csv`, `pares_candidatos_formularios.csv` e `resumo_formularios_tcc.json` guardam as predições, margens, contagens e hashes. A revisão humana foi registrada para os 40 candidatos classe 1 e para dois pares classe 0 escolhidos para inspeção; os demais campos continuam vazios.
- A mudança de domínio de Quora traduzido para itens de instrumentos clínicos torna a aplicação apenas exploratória. A lista deve ser revisada manualmente considerando objetivo, período, frequência, condição, população e negações.

## Interface desktop

- `app/main.py` carrega `resultados/modelos/pipeline_vencedor_validacao.joblib`; não refaz o pré-processamento nem retreina o classificador.
- A interface recebe dois enunciados, rejeita campos vazios ou sem palavras e avisa quando não há termos do vocabulário aprendido no treino.
- A saída apresenta a classe prevista, o escore bruto de decisão do SVM (positivo favorece a classe 1; negativo, a classe 0) e a sobreposição lexical de Jaccard como dado auxiliar. O escore não é calibrado nem é uma probabilidade.
- A interface informa que pares classe 1 são candidatos para revisão, que classe 0 não exclui redundância e que o modelo treinado em Quora traduzido não estabelece diagnóstico nem risco clínico. As perguntas não são persistidas pela aplicação.
- O diagrama de arquitetura foi gerado por `src/gerar_diagrama_aplicacao.py` e a captura real da aplicação está em `resultados/figuras/captura_aplicacao.png`; ambos foram incluídos no artigo no Overleaf.

## Revisão humana exploratória (24/11/2026)

- Foram importadas para o projeto as 40 revisões do arquivo preenchido pelo usuário. A margem do SVM foi mantida a partir do CSV original do projeto; valores reformatados pelo editor de planilhas não foram usados. Duas justificativas que estavam vazias foram preenchidas com a explicação fornecida pelo usuário: “Perguntam coisas diferentes.”
- Nos 40 candidatos classe 1, a revisão registrou 35 como “Não redundantes” e 5 como “Relacionadas, mas distintas”.
- Também foram registrados dois pares classe 0 escolhidos para inspeção, ambos avaliados pelo usuário como “Redundância parcial”: (QL-I01, PR-I08), devido à sobreposição em sangramento com diferenças de escopo e período; e (QL-I02, PR-I03), pois o item PENRISK sobre mau cheiro é mais amplo e inclui o sintoma recente do QUALIPEN. As justificativas completas estão em `pares_formularios_todos.csv`.
- No total, há 42 pares revisados: 35 “Não redundantes”, 5 “Relacionadas, mas distintas” e 2 “Redundância parcial”. Esta revisão foi feita por um único revisor, cobre todos os candidatos positivos e apenas dois negativos escolhidos; é descritiva e não permite estimar precisão, revocação ou desempenho geral nos formulários. Não houve novo treinamento nem nova consulta ao conjunto de teste.

## Rastreabilidade

- Comandos executados nesta cópia de trabalho (Linux): `.venv312/bin/python src/treinar_modelos.py` e `.venv312/bin/python src/avaliar_modelo_final.py`.
- Ambiente: Python 3.12.14, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, SciPy 1.18.1 e joblib 1.6.0.
- Hash SHA-256 de `treino.csv`: `15271a5e0397bbdc0b4e59ee4698690cf9c1ad52f5ea3141898da2baab6655c3`.
- Hash SHA-256 de `validacao.csv`: `b807951d40e1bc7263516f3ca036cc474e52e3f48fb46c2914e921a6af0747b8`.
- Hash SHA-256 de `teste.csv`: `5ac04601cdaa697dc92c9e35e64ec89583770c2ae5b5349e4585f86d3fdb8867`.
- A primeira execução de validação emitiu avisos de convergência com o limite padrão do SVM; ela não foi usada para seleção. O limite foi aumentado para 20.000 iterações e a comparação foi refeita. Na execução final, SVM `C=0,5` convergiu; SVM `C=1` permaneceu com aviso e foi excluído.
- Registro das execuções: a tentativa inicial de validação usou o padrão de `max_iter=1000` para LinearSVC e foi descartada após avisos nas duas configurações; a comparação final foi executada com `max_iter=20000` e os candidatos com aviso foram excluídos. Em seguida, o avaliador final foi executado uma única vez e gravou `avaliacao_final_teste.json`; não houve ajuste ou seleção após essa leitura do teste.
- Aplicação aos formulários: `.venv312/bin/python src/analisar_formularios_tcc.py`; hash do README usado durante a execução `aee6cbf7b5bb75942473149cb03cd925c6a014bebacd4b201181e4a7654bb1f4`; hash do artefato conferido com a avaliação final `c2bdaf764ecc6baecb831d44afff8062370732820bcb296a18c1b43343f8901b`.
- Análise de erros e outliers: `.venv312/bin/python src/analisar_erros_validacao.py --sobrescrever`; o script usa apenas treino e validação e preserva versões e hashes em `resultados/analise_erros_validacao.md`.
- Complemento da AED numérica: `.venv312/bin/python src/analisar_atributos_treino.py --sobrescrever`; usa só treino, gera histogramas e matriz de Spearman em imagens separadas e registra o SHA-256 em `resultados/resumo_atributos_treino.json`.
- Diagrama da aplicação: `.venv312/bin/python src/gerar_diagrama_aplicacao.py`.
- Depois da execução, o bloco documental de revisão em `dados/formularios_tcc/README.md` foi atualizado com o resumo dos resultados; os 37 códigos e enunciados da tabela foram preservados. O SHA-256 do arquivo documental atual é `16945b4863936bb5902a67b3f10950b228ac0ce2883bc12bc7029595df41574e`; o JSON mantém o hash da versão efetivamente usada na aplicação.
- Artefatos completos: `metricas_validacao.json`, `comparacao_validacao.csv`, `pipeline_vencedor_validacao.joblib` e `avaliacao_final_teste.json`, em `resultados/modelos/`.

## Limitações e próximos passos

- A base é uma tradução automática do Quora; o desempenho nela não demonstra validade para instrumentos clínicos em português nem para os formulários QUALIPEN/PENRISK.
- A aplicação aos 37 enunciados dos formulários é uma análise exploratória fora do domínio de treino. Os pares sugeridos devem ser revisados manualmente, verificando período, frequência, condição, população e objetivo de cada pergunta.
- As métricas refletem o recorte de 5.000 pares e a decisão padrão dos classificadores. Não devem ser apresentadas como evidência diagnóstica nem como validação clínica.
