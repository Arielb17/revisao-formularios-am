# Instruções do projeto para o Codex

## Orquestração

Para trabalho complexo, leia e aplique `.agents/skills/astra-orchestrator/SKILL.md`.
Use os papéis definidos em `.codex/agents/` e a configuração local em `.codex/config.toml`.

- O coordenador usa GPT-5.6 Luna com raciocínio `max` e responde por arquitetura, divisão do trabalho, integração e verificação final.
- Explorer, worker, tester e researcher usam GPT-5.6 Luna com raciocínio `medium`.
- Reviewer usa GPT-6 Astra com raciocínio `low` para revisão independente.
- Delegue tarefas delimitadas, com objetivo, arquivos envolvidos, restrições e critérios de conclusão. Defina um único responsável por cada arquivo editado.
- Paralelize apenas trabalhos independentes. Aguarde os agentes necessários antes de concluir e relate falhas de delegação com transparência.
- Não crie agentes para alterações triviais. Não altere o modelo do coordenador durante uma sessão.
- Instruções explícitas do usuário prevalecem sobre esta política, respeitadas as restrições do ambiente.

## Contexto e limites

- O projeto usa Next.js com Pages Router, React, TypeScript e MUI. Confirme versões em `package.json` e no arquivo de dependências antes de decisões de compatibilidade.
- As rotas estão em `src/pages`, as funcionalidades em `src/modules` e os recursos compartilhados em `src/shared`. Inspecione o fluxo real antes de propor mudanças.
- Preserve o comportamento, as rotas e a identidade visual existentes, salvo mudanças solicitadas.
- Os documentos em `docs/auditoria/` registram uma auditoria e um plano proposto. Consulte-os em tarefas relacionadas aos formulários ou à arquitetura funcional, mas confirme suas conclusões no código atual.
- O plano de implementação não representa autorização automática para executar todas as etapas. Trabalhe no escopo solicitado; respeite aprovações por etapa quando exigidas pelo usuário.
- Diferencie código local, branches históricas, site publicado e documentos de referência. Não presuma que descrevem a mesma versão.
- Não invente perguntas, pesos, pontos de corte ou regras clínicas para PENRISK, QUALIPEN ou outros instrumentos. Use a fonte indicada e sinalize lacunas que impeçam implementar o requisito.
- Preserve alterações locais e arquivos existentes do usuário. Não restaure exclusões nem sobrescreva mudanças fora do escopo.

## Ferramentas e orientação ao usuário

Direção recomendada em 16/09/2026, a pedido do usuário. A base atual e o Orchestrator já estão definidos; os novos serviços e testes abaixo são recomendações para adoção nas etapas correspondentes, não instalações concluídas.

| Ferramenta | Para que usar | Situação |
| --- | --- | --- |
| Codex + Orchestrator | Planejar, implementar, testar e revisar com os papéis configurados | Configurado |
| Next.js + React + TypeScript + MUI; Node.js/npm | Desenvolver e executar o site, suas telas e rotas de servidor | Base existente; manter |
| Git/GitHub | Histórico, branches e revisão das alterações | Manter como base de colaboração |
| Figma | Consultar o desenho das telas e conferir a implementação | Referência visual existente |
| Supabase (PostgreSQL) + autenticação no servidor Next.js | Hospedar o banco de contas/sessões; login por usuário e senha sem e-mail | Backend implementado; conexão SSL, migração e conta de banco limitada confirmadas em 18/09/2026. Falta criar a primeira conta administrativa do site. Supabase Auth não é usado; Storage fica para a etapa de imagens |
| Vitest + Testing Library; Playwright | Testar regras/componentes e fluxos completos no navegador | Recomendados para E1 |
| GitHub Actions | Executar verificações automaticamente a cada alteração enviada | Recomendado para E1 |
| Vercel | Hospedar o Next.js e disponibilizar prévias para revisão | Publicação existente; conferir acesso e vínculo com o repositório em E0 |

Supabase não muda a separação entre apresentação, aplicação e domínio nem autoriza persistir respostas ou resultados individuais. A autenticação usa `pg` com consultas parametrizadas e transações; não adicionar ORM por antecipação. Conferir versões, custos e limites dos serviços antes da adoção. Referências: [Supabase](https://supabase.com/docs), [testes no Next.js](https://nextjs.org/docs/pages/guides/testing) e [Next.js na Vercel](https://vercel.com/docs/frameworks/full-stack/nextjs).

**Orientação para o Codex:** o usuário delega as recomendações técnicas e deseja aprender conforme precisar. Ao introduzir uma ferramenta ou quando ele tiver dificuldade, explique em português para que serve, ensine apenas os passos da tarefa atual e mostre como confirmar o resultado. Execute o que estiver autorizado; guie o usuário nas ações pessoais de conta ou acesso. Não presuma conhecimento prévio nem peça senhas no chat. Mantenha este resumo atualizado quando uma recomendação for adotada ou substituída.

## Verificação e entrega

- Escolha verificações proporcionais à mudança. Para código, os comandos disponíveis incluem `npm run lint`, `npx tsc --noEmit` e `npm run build`.
- Para economizar tempo e tokens, aproveite resultados já válidos e execute apenas testes que verifiquem o que foi criado ou alterado; não repita a suíte completa sem uma razão concreta.
- `npm run test:auth` executa os testes de autenticação com PostgreSQL temporário e isolado. Confira os scripts atuais antes de escolher outras verificações.
- Para mudanças em telas ou fluxos, valide também a interação afetada quando houver ambiente disponível.
- Registre o que realmente foi executado, os resultados e as limitações. Não confunda configuração de agentes com execução comprovada de agentes.
- Comunique-se em português, com foco no resultado e em linguagem simples.

O guia de operação está em `docs/orchestrator.md`.
O guia de configuração do banco e das contas está em `docs/backend-autenticacao.md`; consulte-o em tarefas de autenticação. As credenciais locais nunca devem ser copiadas para o chat, código, logs ou variáveis `NEXT_PUBLIC_`.

<!-- BEGIN:nextjs-agent-rules -->

# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->
