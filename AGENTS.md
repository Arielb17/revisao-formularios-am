# Instruções do projeto

Este repositório contém o trabalho individual de Aprendizado de Máquina sobre detecção de redundância semântica entre perguntas de formulários.

## Orquestração

- Siga `.agents/skills/astra-orchestrator/SKILL.md` para tarefas que se beneficiem de agentes.
- Use `ORCHESTRATOR.md` como mapa das frentes deste projeto. O agente principal coordena, integra e verifica.
- O arquivo `docs/orchestrator/AGENTS-recebido.md` preserva o AGENTS recebido. As instruções específicas de Next.js, Supabase e do sistema web de outro projeto não se aplicam aqui.
- Não invente resultados experimentais, fontes, referências, perguntas de formulários, rótulos ou regras clínicas. Só inclua afirmações sustentadas por execuções ou fontes verificáveis.

## Escopo e método

- O alvo é a equivalência semântica de pares de enunciados, para sinalizar possíveis redundâncias e apoiar revisão humana.
- A aplicação não diagnostica, não estima risco clínico e não substitui decisão profissional.
- A base principal é a tradução portuguesa do Quora Question Pairs. Trate a aplicação às perguntas dos formulários do TCC como exploratória e registre a mudança de domínio.
- Ajuste o pré-processamento e os modelos somente no treino; escolha modelos/parâmetros na validação; consulte o teste apenas para a avaliação final. Preserve as partições por pergunta para evitar vazamento.
- Registre fontes, semente, parâmetros, métricas e comandos realmente executados. Separe resultados medidos de planos e hipóteses.
- Os enunciados dos formulários QUALIPEN e PENRISK foram fornecidos pelo usuário e estão em `dados/formularios_tcc/README.md`. Guarde apenas os enunciados necessários. Não acrescente respostas de pacientes, nomes, contatos, identificadores ou outros dados pessoais.
- Comunique-se em português e explique os passos com linguagem acessível, pois o usuário está realizando seu primeiro trabalho deste tipo.

## Entrega

- Mantenha o artigo no projeto Overleaf compartilhado pelo autor, no modelo SBC. Compile e inspecione a prévia após mudanças no artigo; não mantenha cópia-fonte do artigo nesta pasta local.
- Mantenha o dicionário e as estatísticas alinhados com os arquivos de dados e com `resultados/resumo_exploratorio.json`.
- Não sobrescreva mudanças do usuário fora do escopo solicitado.
