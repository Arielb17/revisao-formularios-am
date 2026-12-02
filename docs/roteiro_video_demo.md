# Roteiro resumido para o vídeo (até 5 minutos)

O projeto já possui uma aplicação desktop em Tkinter. Ela carrega o pipeline salvo e compara dois enunciados; não é preciso treinar o modelo durante a gravação.

## Preparação e execução

1. Abra no PyCharm a pasta raiz do projeto, onde estão `README.md`, `requirements.txt`, `app/`, `src/` e `resultados/`.
2. Abra o terminal integrado nessa pasta. Se ainda não instalou as dependências neste ambiente, execute uma vez:

   ```powershell
   .\.venv312\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Inicie a aplicação:

   ```powershell
   .\.venv312\Scripts\python.exe app/main.py
   ```

   No Linux, use `.venv312/bin/python app/main.py`. Se o ambiente já estiver configurado, basta executar o comando de inicialização.

## Fala sugerida

**0:00–0:30 — Objetivo**  
“O trabalho investiga o uso de aprendizado de máquina para sinalizar pares de perguntas que talvez sejam redundantes. A ferramenta apoia a revisão de formulários; não faz diagnóstico nem estima risco clínico.”

**0:30–1:00 — Dados e método**  
“Usei a base Quora Question Pairs traduzida para português. Separei 5.000 pares em treino, validação e teste, comparei regressão logística, SVM linear e Random Forest e escolhi o SVM pela F1 da classe positiva na validação.”

**1:00–2:10 — Demonstração da aplicação**  
Mostre os dois campos, digite um par de enunciados e clique em **Analisar par**. Explique que a tela apresenta a classe prevista, a margem de decisão do SVM e a sobreposição lexical de Jaccard. A margem não é probabilidade; o resultado é apenas um sinal para revisão humana. Se houver tempo, deixe um campo vazio e mostre a mensagem de validação.

**2:10–3:00 — Resultados**  
“No teste com 1.000 pares, o modelo obteve F1 de 0,5841 para a classe positiva, precisão de 0,6226, revocação de 0,5500 e AUC-ROC de 0,7628. Esses números descrevem o teste da base Quora traduzida.”

**3:00–3:50 — Uso exploratório nos formulários e limites**  
“A aplicação analisou 37 itens dos formulários QUALIPEN e PENRISK, formando 666 pares e sinalizando 40 para revisão. Foram revisados 42 pares ao todo, por uma pessoa. Essa análise é exploratória: o modelo foi treinado com perguntas do Quora e isso não valida o modelo clinicamente nem mede seu desempenho geral nos formulários.”

**3:50–4:20 — Encerramento**  
“A ferramenta pode ajudar a localizar itens que merecem atenção, mas a decisão de manter, alterar ou remover perguntas depende da análise humana do contexto e do objetivo de cada item.”

## Lembretes para a gravação

- Grave a aplicação real aberta e uma análise concluída; mantenha o vídeo abaixo de 5 minutos.
- Use os números registrados em `resultados/modelos/avaliacao_final_teste.json` e no artigo.
- Não chame a margem de probabilidade, nem apresente a saída como certeza de redundância ou avaliação clínica.
- O vídeo não precisa mostrar treinamento: a aplicação carrega `resultados/modelos/pipeline_vencedor_validacao.joblib`.
- Depois de publicar o vídeo, substitua o marcador do link na seção correspondente do `README.md`.
