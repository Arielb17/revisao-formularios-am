# Perguntas dos formulários do TCC

Os enunciados abaixo foram fornecidos pelo autor para uma análise exploratória
de possíveis redundâncias semânticas. Foram mantidos como enviados. Este
arquivo contém apenas itens dos formulários, sem respostas de pacientes.

A aplicação compara somente os enunciados e sinaliza pares candidatos à
revisão humana. Ela não faz diagnóstico nem valida risco clínico. As opções de
resposta não foram fornecidas e não estão sendo consideradas pelo modelo.

## QUALIPEN — qualidade de vida

| Código | Enunciado |
| --- | --- |
| QL-I01 | Percebi algum sangramento no meu pênis no último mês. |
| QL-I02 | Senti mau cheiro no meu pênis no último mês. |
| QL-I03 | Senti alguma dificuldade ou incômodo para urinar no último mês. |
| QL-I04 | Senti dor ou desconforto no meu pênis no último mês. |
| QL-I05 | Observei algum inchaço na minha região genital ou virilha no último mês |
| QL-I06 | Senti cansaço ou falta de energia para realizar minhas atividades do dia a dia no último mês. |
| QL-I07 | Senti alguma dificuldade para ter ou manter ereção no último mês. |
| QL-I08 | A doença afetou o meu desejo sexual no último mês. |
| QL-I09 | Senti vergonha ou insegurança em relação a minha vida sexual no último mês. |
| QL-I10 | A doença prejudicou a forma como eu me relaciono sexualmente com minha parceira ou parceiro no último mês. |
| QL-I11 | Senti que a minha masculinidade foi afetada pela doença no último mês. |
| QL-I12 | A doença afetou o meu prazer sexual no último mês. |
| QL-I13 | Eu me senti triste ou desanimado por causa da doença no último mês. |
| QL-I14 | Senti medo em relação à doença ou ao futuro no último mês. |
| QL-I15 | Senti vergonha ou constrangimento por causa da doença no último mês. |
| QL-I16 | A doença afetou a minha autoestima ou confiança no último mês. |
| QL-I17 | Eu me senti ansioso por causa da doença no último mês. |
| QL-I18 | Eu me senti estressado por causa da doença no último mês. |
| QL-I19 | A doença dificultou minha convivência com familiares e amigos no último mês. |
| QL-I20 | Não recebi apoio da minha família e amigos para lidar com a doença no último mês. |
| QL-I21 | Evitei atividades sociais (por exemplo, sair de casa, ir à igreja, ir à casa de um parente) por causa da doença no último mês. |
| QL-I22 | Tive dificuldades para acessar serviços de saúde para consultas e exames no último mês. |
| QL-I23 | Evitei praticar exercícios físicos ou esportes (por exemplo, caminhadas, corridas, futebol) por causa da doença no último mês. |
| QL-I24 | A doença afetou minha capacidade de trabalhar ou de manter minha rotina no último mês. |

## PENRISK

| Código | Enunciado |
| --- | --- |
| PR-I01 | Você puxa a pele do pênis e lava a cabeça do pênis diariamente com água e sabão? |
| PR-I02 | Ao puxar a pele do pênis, você consegue colocar a cabeça do pênis para fora? |
| PR-I03 | Você ou alguém do seu convivo íntimo já sentiu mau cheiro no seu pênis? |
| PR-I04 | Você percebeu alguma mudança na cor ou textura da pele do pênis? |
| PR-I05 | Você já foi diagnosticado com o vírus do HPV por algum profissional da saúde? |
| PR-I06 | Você já foi diagnosticado com o vírus da AIDS por algum profissional da saúde? |
| PR-I07 | A cabeça do seu pênis apresenta alguma secreção esbranquiçada? |
| PR-I08 | A pele ou a cabeça do seu pênis apresenta alguma ferida ou sangramento? |
| PR-I09 | Você fuma ou fumou por muito tempo? |
| PR-I10 | Você já teve infecções no pênis? |
| PR-I11 | Você apresenta ou apresentou recentemente coceira na pele ou na cabeça do pênis? |
| PR-I12 | Você tem verruga no pênis? |
| PR-I13 | Você já fez sexo com animais? |

## Revisão exploratória de pares

O modelo selecionado no Quora foi aplicado, sem retreinamento, aos 37
enunciados acima. Foram comparados 666 pares não ordenados: 276 dentro do
QUALIPEN, 78 dentro do PENRISK e 312 entre os instrumentos. O modelo sinalizou
40 pares para revisão: 38 dentro do QUALIPEN, 1 dentro do PENRISK e 1 entre
instrumentos.

Essa aplicação é exploratória e fora do domínio de treino. A margem da SVM não
é uma probabilidade; classe 1 significa apenas “candidato para revisão”, não
redundância confirmada. Nenhuma revisão humana foi registrada ainda. Consulte
`resultados/pares_candidatos_formularios.csv` para os 40 candidatos e
`resultados/pares_formularios_todos.csv` para as 666 comparações. A justificativa
da revisão deve considerar objetivo, período, frequência, condição, população
de referência e negações.

| Item A | Item B | Sugestão do modelo | Revisão humana | Justificativa |
| --- | --- | --- | --- | --- |
