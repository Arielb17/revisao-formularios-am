# Auditoria de requisitos da entrega

Auditoria do projeto em 25/11/2026, com base no enunciado do Trabalho Final de Aprendizado de Máquina, no material de Análise Exploratória de Dados e nos artefatos registrados neste repositório. “Concluído” indica que há código ou evidência local; “Parcial” indica uma limitação explicitada; “Pendente” indica uma ação externa ou uma decisão do autor.

## Trabalho Final de Aprendizado de Máquina

| Requisito | Estado | Evidência ou ação restante |
| --- | --- | --- |
| Definir problema, objetivo e aplicação | Concluído | Apoio à revisão de itens; a aplicação não diagnostica nem estima risco clínico. |
| Usar base adequada e explicar campos/limpeza | Concluído | Base Quora traduzida, dicionário, contagens de ausência e regras de exclusão registradas. |
| Explorar dados e apresentar pelo menos duas figuras | Concluído | Distribuição de rótulos, sobreposição lexical, seis distribuições de atributos e mapa de correlação; análise exploratória calculada só no treino. |
| Separar treino, validação e teste e evitar vazamento | Concluído | 3.000/1.000/1.000 pares; partições agrupadas por pergunta e sem interseção de IDs ou textos normalizados; TF-IDF ajustado no treino. |
| Comparar pelo menos três abordagens e justificar seleção | Concluído | Regressão logística como baseline, SVM linear e Random Forest; seleção pelo F1 positivo na validação. SVM `C=1` não convergiu e foi excluída conforme registrado. |
| Avaliar no teste com métricas e matriz de confusão | Concluído | F1, precisão, revocação, AUC-ROC, acurácia e matriz de confusão em `resultados/modelos/avaliacao_final_teste.json`. |
| Interpretar resultados e erros | Concluído | Exemplos qualitativos de falsos positivos/negativos em `resultados/analise_erros_validacao.md`; aplicação aos formulários tratada como exploratória. |
| Salvar modelo e disponibilizar interface funcional | Concluído com limitação documentada | Pipeline joblib e aplicação desktop funcional. A saída apresenta classe prevista, margem bruta da SVM como escore relativo não calibrado e Jaccard como explicação lexical auxiliar; a margem não é uma probabilidade. |
| Documentar instalação e reprodução | Concluído | `README.md`, `requirements.txt`, scripts e instruções para baixar novamente a base e regenerar partições/modelo. |
| Entregar repositório com URL | Parcial | O repositório público `Arielb17/revisao-formularios-am` foi criado; publicar a árvore local e inserir a URL no artigo. |
| Artigo SBC de 8 a 12 páginas | Concluído, sujeito à inserção dos metadados | Projeto Overleaf compila em 10 páginas, sem erros nem avisos. Resumo e abstract foram conferidos abaixo de 10 linhas; inclui tabela de trabalhos relacionados, referências, figuras, ética e declaração de uso de IA. |
| Informar metadados do autor | Parcial | O autor informou o e-mail institucional; falta confirmar sua inserção no Overleaf e conferir a compilação final. |
| Demonstrar a aplicação em vídeo de até 5 minutos | Concluído | O autor forneceu o link do vídeo publicado; ele está registrado no README. |

## Revisão exploratória dos formulários

O modelo foi aplicado aos 37 itens QUALIPEN/PENRISK, gerando 666 pares. Sinalizou 40 pares; todos foram revisados por uma pessoa. Também foram revisados dois pares classe 0 escolhidos intencionalmente. Nos sinalizados, a revisão marcou 35 como “Não redundantes” e 5 como “Relacionadas, mas distintas”; os dois pares classe 0 foram avaliados como parcialmente redundantes. A seleção dirigida e a revisão por uma única pessoa não estimam o desempenho geral nos formulários.

Há uma correção autoral a confirmar antes de fechar o registro: `QL-I17 × QL-I18` recebeu o rótulo “Relacionadas, mas distintas”, mas a justificativa escrita menciona “momentos e mecanismos diferentes da resposta sexual”; os enunciados perguntam sobre ansiedade e estresse no mesmo período. Manter a anotação como está até o autor confirmar a redação correta.

## Alinhamento com o material de AED

O projeto aplica os conceitos de análise exploratória de forma compatível com o escopo: perfil das classes, verificação de ausências, distribuição e comprimento dos enunciados, inspeção de valores extremos pelo critério de Tukey, distribuições dos atributos e correlações de Spearman. Os valores extremos permaneceram nos dados, pois não havia justificativa para removê-los. Gráficos e medidas são descritivos; não sustentam inferência clínica nem causalidade.

## Ações finais do autor

1. Inserir ou confirmar o e-mail institucional no artigo e compilar a versão final.
2. Publicar a árvore local no repositório e inserir a URL no artigo.
3. Corrigir ou confirmar a justificativa de `QL-I17 × QL-I18`.
4. Incluir o link do vídeo na entrega.
5. Fazer conferência final do PDF e das referências após inserir a URL do repositório.
