# Orquestração deste trabalho

O fluxo geral de coordenação, delegação, integração e revisão está em
`.agents/skills/astra-orchestrator/SKILL.md`. O agente principal mantém a
responsabilidade pela pergunta de pesquisa, pelo protocolo, pela integração
dos resultados e pela revisão final.

| Frente | Escopo | Dependência |
| --- | --- | --- |
| Dados e modelos | Preparar pares, ajustar modelos e registrar métricas reais em `src/` e `resultados/`. | Partições reproduzíveis prontas. |
| Artigo | Atualizar o artigo no projeto Overleaf compartilhado pelo autor, com método, resultados medidos e referências verificadas; compilar e conferir o PDF. | Resultados do experimento. |
| Aplicação | Implementar a interface em `app/` e carregar o pipeline salvo. | Modelo e formato de entrada definidos. |
| Revisão | Conferir vazamento entre partições, reprodutibilidade, alegações do texto e limitações. | Mudanças concretas para revisar. |

Para tarefas independentes, cada agente deve receber arquivos e critérios de
conclusão delimitados. Uma mesma seção/arquivo terá um único responsável por
edição por vez. O relatório final registra agentes usados, arquivos alterados
e verificações realmente executadas. Os papéis devem ser compatíveis com os
agentes disponíveis na sessão; não presumir a existência de configurações
locais `.codex/agents/` ou `.codex/config.toml` que não tenham sido fornecidas.

## Retomar o trabalho

Abra esta pasta no PyCharm e peça ao Codex:

> Leia `AGENTS.md`, `ORCHESTRATOR.md` e o README. Continue a partir dos
> resultados registrados, use o fluxo de agentes do projeto quando a tarefa
> se beneficiar de delegação e não invente métricas nem referências.
