# Detecção de redundância semântica entre itens de questionários com aprendizado de máquina

Trabalho individual de Aprendizado de Máquina. A entrada é um par de perguntas em português. O objetivo é apoiar a revisão de formulários identificando enunciados que pedem essencialmente a mesma informação.

**Repositório:** [Arielb17/revisao-formularios-am](https://github.com/Arielb17/revisao-formularios-am)

## Abrir no PyCharm

Abra no PyCharm a raiz do projeto: selecione a pasta que contém README.md, requirements.txt, app/, src/ e resultados/ no mesmo nível. Se após extrair aparecerem duas pastas chamadas revisao-formularios-am, escolha a interna que contém esses arquivos.

~~~text
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt
.\.venv312\Scripts\python.exe app/main.py
~~~

No Linux, use `python3.12 -m venv .venv312` e substitua o caminho do executável por `.venv312/bin/python`. Use Python 3.12 com Tk/Tcl instalado. O pipeline salvo está em `resultados/modelos/pipeline_vencedor_validacao.joblib`; os arquivos de partição e a avaliação final também estão no pacote. A aplicação não baixa dados nem treina novamente.

### Reprodução opcional dos experimentos

Para regenerar as partições, treinar os modelos e repetir a avaliação do teste sem substituir os resultados entregues, use uma pasta separada:

~~~text
.\.venv312\Scripts\python.exe src/preparar_dados.py --saida tmp/reproducao
.\.venv312\Scripts\python.exe src/treinar_modelos.py --dados tmp/reproducao/dados/processados --saida tmp/reproducao/modelos
.\.venv312\Scripts\python.exe src/avaliar_modelo_final.py --dados tmp/reproducao/dados/processados --artefato tmp/reproducao/modelos/pipeline_vencedor_validacao.joblib --saida tmp/reproducao/modelos/avaliacao_final_teste.json
~~~

Esse fluxo pode baixar a base do Hugging Face se o CSV bruto não estiver em dados/brutos/. Para apenas abrir a aplicação, não execute a reprodução: use o pipeline salvo incluído no projeto.

O programa lê o CSV da pasta `dados/brutos/`, se estiver disponível. Quando não há cópia local, ele busca a versão usada no experimento pelo endereço `hf://` do Hugging Face. Também é possível indicar explicitamente o arquivo:

```text
python src/preparar_dados.py --entrada "C:/caminho/para/quora_duplicate_questions_translated.csv"
```

A linha de pandas indicada para explorar o CSV em um console Python é:

```python
import pandas as pd

df = pd.read_csv(
    "hf://datasets/luiseduardobrito/ptbr-quora-translated/quora_duplicate_questions_translated.csv"
)
```

## Arquivos desta etapa

| Caminho | Conteúdo |
| --- | --- |
| `src/preparar_dados.py` | Auditoria, limpeza, divisão reproduzível e geração dos gráficos. |
| `src/analisar_atributos_treino.py` | Distribuições e correlações de atributos numéricos derivados, usando somente o treino. |
| `dados/dicionario.md` | Significado dos seis campos e papel de cada pergunta, identificador e rótulo. |
| `dados/processados/treino.csv`, `validacao.csv`, `teste.csv` | Pares da amostra experimental para treino, validação e teste; não são incluídos no repositório Git. |
| `dados/processados/particoes_ids.csv` | Identificadores dos 5.000 pares e sua partição. |
| `resultados/resumo_exploratorio.json` | Contagens, verificação de dados e estatísticas da análise. |
| `resultados/figuras/` | Distribuição dos rótulos, sobreposição lexical, distribuições e correlações dos atributos no treino. |
| `resultados/resumo_atributos_treino.json` | Estatísticas descritivas, correlações de Spearman e hash do treino. |
| `resultados/figuras/distribuicoes_atributos_treino.png` | Distribuições dos seis atributos numéricos derivados no treino. |
| `resultados/figuras/correlacao_atributos_treino.png` | Mapa de correlação de Spearman entre os atributos derivados no treino. |
| `src/representacao_pares.py`, `src/treinar_modelos.py` | Representação simétrica de pares e comparação de modelos usando treino e validação. |
| `src/avaliar_modelo_final.py` | Avaliação única do modelo selecionado no teste, sem reajuste. |
| `src/analisar_erros_validacao.py` | Reproduz a análise de erros na validação e de comprimentos extremos no treino, sem ler o teste. |
| `src/analisar_formularios_tcc.py` | Aplicação exploratória do modelo congelado aos itens dos formulários. |
| `src/gerar_diagrama_aplicacao.py` | Gera o diagrama da arquitetura desktop. |
| `app/main.py` | Interface desktop para comparar dois enunciados usando o pipeline salvo. |
| `resultados/modelos/` | Métricas, parâmetros, hashes, pipeline selecionado e avaliação final. |
| `resultados/registro_experimentos.md` | Registro dos procedimentos e resultados medidos para elaboração posterior do artigo. |
| `resultados/analise_erros_validacao.md` | Contagens e exemplos qualitativos de erros medidos na validação. |
| `resultados/figuras/arquitetura_aplicacao.png` | Diagrama da aplicação, gerado pelo script correspondente. |
| `docs/roteiro_video_demo.md` | Roteiro para gravar a demonstração exigida, com menos de cinco minutos. |
| `resultados/pares_formularios_todos.csv` | Predições e margens para os 666 pares; revisão humana registrada em 42 pares. |
| `resultados/pares_candidatos_formularios.csv` | Os 40 pares sinalizados pelo modelo, com as revisões humanas registradas. |
| `resultados/resumo_formularios_tcc.json` | Contagens, hashes e parâmetros da aplicação exploratória aos formulários. |
| `dados/formularios_tcc/README.md` | Enunciados dos 24 itens QUALIPEN e 13 itens PENRISK fornecidos para análise exploratória, sem respostas de pacientes. |
| `AGENTS.md`, `ORCHESTRATOR.md` e `.agents/skills/astra-orchestrator/SKILL.md` | Instruções do projeto e fluxo de agentes importado. |
| `docs/orchestrator/AGENTS-recebido.md` | Cópia intacta das instruções anexadas, guardada para consulta. |

O artigo SBC é mantido no projeto Overleaf compartilhado pelo autor. A versão atual tem 10 páginas e compilou sem erros nem avisos.

O script gera `treino.csv`, `validacao.csv` e `teste.csv` localmente. O ZIP portátil deste projeto inclui esses três CSVs e o manifesto. Ao publicar o repositório Git, o `.gitignore` exclui os CSVs processados e o bruto; nesse caso, regenere as partições pelo script antes de treinar.

## O que os primeiros dados mostram

Dos 404.289 pares da fonte, 396.624 ficaram elegíveis após a limpeza. A amostra exploratória contém 5.000 pares, com semente 42. A divisão agrupou perguntas compartilhadas por ID ou texto normalizado. A conferência encontrou interseção de zero IDs e zero textos normalizados entre as partições.

| Partição | Pares | Rótulo 0 | Rótulo 1 |
| --- | ---: | ---: | ---: |
| Treino | 3.000 | 1.919 | 1.081 |
| Validação | 1.000 | 640 | 360 |
| Teste | 1.000 | 640 | 360 |

No treino, o rótulo 1 representa 36,0% da amostra. A mediana da similaridade de Jaccard foi 0,20 na classe 0 e 0,39 na classe 1. Jaccard é a proporção de palavras em comum sobre o total de palavras distintas do par. Como as distribuições se sobrepõem, os modelos precisam combinar a sobreposição de palavras com outros atributos. A análise complementar descreve seis atributos numéricos derivados dos enunciados e suas correlações de Spearman, também somente no treino. Os valores extremos foram mantidos. Essas estatísticas são exploratórias e não demonstram validade para os formulários do TCC.

## Situação do experimento

A comparação na validação e a avaliação final no teste foram executadas. A regressão logística foi usada como baseline, junto à SVM linear e à Random Forest. O SVM linear (`C=0,5`) foi selecionado pela maior F1 da classe 1 na validação (0,5556). Na avaliação final, obteve F1 0,5841 e AUC-ROC 0,7628 no teste. Uma configuração de SVM (`C=1`) não convergiu e foi excluída da seleção. Os resultados completos, matrizes de confusão, parâmetros, versões e hashes estão em `resultados/registro_experimentos.md` e nos arquivos de `resultados/modelos/`.

O modelo congelado também foi aplicado aos 37 enunciados dos formulários: foram gerados 666 pares (276 dentro do QUALIPEN, 78 dentro do PENRISK e 312 entre instrumentos); 40 receberam a classe prevista 1. Essa saída é uma lista de candidatos para revisão. A margem do SVM não é uma probabilidade. Foram revisados os 40 candidatos e dois pares classe 0 escolhidos para inspeção; essa avaliação manual é exploratória e não estima o desempenho geral do modelo nos formulários.

## Aplicação desktop

No terminal do PyCharm aberto na raiz do projeto (a pasta que contém requirements.txt), execute `.\.venv312\Scripts\python.exe app/main.py` no Windows ou `.venv312/bin/python app/main.py` no Linux. Depois digite uma pergunta em cada campo e escolha **Analisar par**. A tela apresenta a classe prevista, a margem bruta do SVM e o Jaccard lexical como informação auxiliar. Margem positiva favorece a classe 1; negativa favorece a classe 0. É um escore relativo não calibrado, não um percentual nem uma probabilidade. O modelo foi treinado com pares do Quora traduzidos, então sua aplicação aos formulários clínicos envolve mudança de domínio. Classe 1 indica apenas um candidato para revisão; classe 0 não garante ausência de redundância. A ferramenta é acadêmica e exploratória; não diagnostica nem estima risco clínico.

## Vídeo de demonstração

**Status:** publicado no YouTube.  
**Link:** [Assistir à demonstração](https://youtu.be/9UrD6LX5xaw)

O vídeo deve ter até cinco minutos e mostrar a aplicação e os resultados. Publique o MP4 como vídeo não listado no YouTube ou no Google Drive com acesso por link; não inclua o arquivo de vídeo no repositório. Cole o link aqui e também no formulário de entrega. O roteiro está em [docs/roteiro_video_demo.md](docs/roteiro_video_demo.md).

## Artigo no Overleaf

O artigo é mantido no projeto Overleaf do autor, fora deste repositório. A versão revisada tem 10 páginas, dentro do limite de 8 a 12, e compila sem erros ou avisos. Os resumos em português e inglês estão dentro do limite de 10 linhas. O PDF inclui as figuras exploratórias, o diagrama e a captura da aplicação, resultados medidos, análise de erros, discussão ética e declaração de uso de IA. Não mantenha uma cópia-fonte do artigo nesta pasta.

## Pendências para a entrega

- Confirmar ou corrigir a justificativa de `QL-I17 × QL-I18`: o rótulo é “Relacionadas, mas distintas”, mas a justificativa atual menciona “resposta sexual”, embora os itens tratem de ansiedade e estresse.
- Inserir a URL do repositório no artigo. O CSV bruto está excluído pelo `.gitignore`; o script documenta como baixá-lo novamente. O modelo salvo tem cerca de 460 KB.
- Inserir ou confirmar o e-mail institucional no bloco de autoria do artigo e compilar a versão final.
- Antes da entrega, conferir novamente a discussão de todas as tabelas/figuras e as referências citadas no PDF após inserir os metadados finais.

A revisão humana atual cobre 42 dos 666 pares: todos os candidatos classe 1 e dois classe 0 escolhidos. Foi feita por um único revisor e não permite estimar precisão, revocação ou desempenho geral nos formulários. A tela exibe a margem de decisão bruta do SVM como escore não calibrado, não como probabilidade.

O checklist detalhado de conformidade com o enunciado e com o material de AED está em `docs/auditoria_requisitos.md`.

## Fonte

O arquivo usado corresponde à revisão `37cf776bec8df6248f21926d60c630e64eefd2ef` no Hugging Face e ao SHA-256 `8f65d207bfaf415b8832d72176c20591bc9af3548f4834aef8a557394534c4e7`. A publicação da Quora informa permissão para uso não comercial. O repositório da tradução não declara uma licença própria.

- [Quora Question Pairs traduzida](https://huggingface.co/datasets/luiseduardobrito/ptbr-quora-translated)
- [Quora Question Pairs original](https://www.kaggle.com/datasets/quora/question-pairs-dataset)
