# Detecção de redundância semântica entre itens de questionários

Projeto individual de aprendizado de máquina que compara dois enunciados em português e sinaliza possíveis duplicatas semânticas para apoiar a revisão de formulários. A ferramenta serve como apoio à revisão humana; não realiza diagnóstico nem estima risco clínico.

## Requisitos

- Python 3.12
- Tk/Tcl disponível para a interface desktop
- Dependências listadas em `requirements.txt`

## Executar a aplicação

Na raiz do projeto, abra o terminal do PyCharm e execute no Windows:

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt
.\.venv312\Scripts\python.exe app/main.py
```

No Linux:

```bash
python3.12 -m venv .venv312
.venv312/bin/python -m pip install -r requirements.txt
.venv312/bin/python app/main.py
```

A aplicação carrega o pipeline salvo em `resultados/modelos/pipeline_vencedor_validacao.joblib`; não treina novamente ao iniciar.

## Reproduzir o experimento (opcional)

Os comandos abaixo geram os dados e resultados em `tmp/reproducao`, preservando os arquivos já incluídos no projeto:

```powershell
.\.venv312\Scripts\python.exe src/preparar_dados.py --saida tmp/reproducao
.\.venv312\Scripts\python.exe src/treinar_modelos.py --dados tmp/reproducao/dados/processados --saida tmp/reproducao/modelos
.\.venv312\Scripts\python.exe src/avaliar_modelo_final.py --dados tmp/reproducao/dados/processados --artefato tmp/reproducao/modelos/pipeline_vencedor_validacao.joblib --saida tmp/reproducao/modelos/avaliacao_final_teste.json
```

O preparador obtém a base quando necessário e grava localmente os CSVs das partições. Os dados brutos, os CSVs completos das partições e o ambiente virtual não são versionados. Para executar apenas a aplicação, use o pipeline já incluído.

## Estrutura principal

- `app/main.py`: interface desktop para comparar dois enunciados.
- `src/`: preparação dos dados, representação dos pares, treinamento, avaliação e aplicação exploratória aos formulários.
- `dados/dicionario.md`: descrição dos campos da base usada no treinamento.
- `dados/formularios_tcc/README.md`: itens dos formulários fornecidos para a análise exploratória; não contém respostas de pacientes.
- `resultados/modelos/`: pipeline salvo e arquivos estruturados de métricas e avaliação.
- `resultados/figuras/`: gráficos exploratórios e imagens da aplicação.
- `resultados/pares_*.csv`: pares dos formulários e respectivas previsões/revisões humanas.

## Demonstração

[Assistir ao vídeo de demonstração](https://youtu.be/9UrD6LX5xaw)
