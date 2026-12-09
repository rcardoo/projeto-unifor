<!-- Gerado pelo BEDA a partir de references/relatorio.json e das saídas dos notebooks · 25d4a896357133fa -->
# Tipos de uso da Citi Bike — maio de 2023 — relatório final

**Equipe Mobilidade · José Ricardo Teixera Lages Sampaio, Gustavo de Oliveira Rocha, Dalton Linconl Saraiva Damasceno Lima e Pablo Magalhães Holanda** · CRISP-DM, fases 1 a 6 · semente 42

> Todos os números deste relatório vêm das saídas dos notebooks 00 a 06 e dos arquivos que eles gravam (`models/selecionado.json`, `data/processed/segmentos.csv`, `reports/05-avaliacao.json`, `reports/06-implantacao.json`). O detalhe de cada fase está no site do projeto, em `docs/`.

## 1 · Sumário executivo

* 3 algoritmos de agrupamento foram comparados na mesma régua sobre **994.371 registros**. O vencedor é **k-means com 8 segmentos**, com silhueta de 0,274.
* Um classificador atribui o segmento certo a **99,6%** dos registros novos, o que viabiliza usar o modelo com dados que chegam depois.
* **O modelo foi aprovado para implantação**: todos os critérios críticos foram atendidos, e o menor segmento tem 8,9% da base.
* **Há 8 tipos de uso**, e o que os separa é **quando** a viagem acontece (hora e dia útil × fim de semana) e **quão longa** ela é: quatro usos curtos (~1 km, 5–9 min) e dois deslocamentos longos (~3 km, 17–19 min) em dia útil; três usos de fim de semana, o mais distinto o passeio de 25 min e 3,3 km.
* **Redistribuição:** no pico da manhã de dia útil, estações residenciais e de terminais (8 Ave & W 31 St, W 43 St & 10 Ave, FDR Drive & E 35 St) perdem 40–50 bicicletas por dia, e estações de escritório (E 47 St & Park Ave, 1 Ave & E 68 St) acumulam ~90; à tarde o fluxo se inverte, com Tribeca (North Moore St & Greenwich St, −112/dia) como o maior esvaziamento.
* **Marketing:** 38,9% das viagens de casuais (75.360 de 193.964) já caem nos usos dominados por membros (A–D). As estações com mais desses casuais ficam no entorno do Central Park, o que pede cautela: pode ser turista, não residente.
* **Expansão:** Midtown é dominada pelo deslocamento de dia útil (24,8% de uso de fim de semana); Brooklyn, Downtown e a orla do Hudson têm ~31%, ou seja, áreas residenciais e de lazer geram mais uso de fim de semana.

## 2 · O problema

Hoje a operadora trata todas as viagens como iguais. Na prática há usos muito diferentes (ida ao trabalho no pico, passeio de fim de semana no parque, trajeto curto de última milha, viagem turística de casual), e cada um esvazia ou lota estações em horários diferentes. Sofrem o usuário que encontra a estação vazia ou cheia, a equipe de rebalanceamento que manda caminhões sem saber o padrão, e o Marketing, que oferece assinatura a todo casual por igual.

Responder: que tipos de uso da bicicleta existem, e onde e quando cada um acontece? Com isso a operadora decide (1) a rota e o horário dos caminhões de redistribuição por tipo de uso e estação, (2) quais usuários casuais que já se comportam como membros recebem oferta de assinatura e (3) que tipo de região gera que tipo de uso, para priorizar estações novas.

**A ação esperada com o resultado.** Operações recebe, por grupo, as estações e horários que mais esvaziam ou lotam, para montar as rotas dos caminhões; Marketing recebe a lista de estações onde casuais têm comportamento de membro, para a campanha de assinatura; Expansão recebe o mapa de que tipo de uso cada região gera.

Os critérios de sucesso foram declarados no notebook 05 antes de o resultado ser lido. Críticos: segmentos operáveis (3 a 8); menor segmento (≥ 3% da base); member_casual = member distingue os segmentos (razão ≥ 1,3 e p < 0,05); registro novo classificável (acurácia ≥ 85%); separação dos grupos (silhueta ≥ 0,25); segmentos estáveis (ARI ≥ 0,80 em 5 reamostragens). Não críticos: cobertura da base (100% com segmento); maior segmento (≤ 50% da base).

## 3 · Metodologia

| Fase | O que decidiu | Evidência |
|:--|:--|:--|
| 1 · Entendimento do negócio | Canvas do Problema com 3 perguntas SMART e critérios de sucesso | docs/pbl/canvas-do-problema.md · docs/criterios-sucesso.md |
| 2 · Entendimento dos dados | Dicionário com o tipo de cada uma das 13 colunas (4 contínuas, 2 temporais, 1 nominal) e exploração no notebook 01 | docs/entendimento-dados.md · docs/analise-exploratoria.md |
| 3 · Preparação dos dados | 1.000.000 → 994.371 registros; 5 variáveis no modelo (member_casual fora, como rótulo reservado) | docs/preparacao.md |
| 4 · Modelagem | 3 algoritmos de 3 famílias, regra de admissão antes da silhueta; k-means com 8 segmentos; PCA e UMAP como leituras complementares | docs/modelagem.md |
| 5 · Avaliação | 8 de 8 critérios atendidos, todos os críticos; próxima ação: implantação | docs/avaliacao.md |
| 6 · Implantação | Classificação de registros novos (notebook 06) e aplicação Streamlit sobre os artefatos do notebook; plano de entrada em produção em 3 janelas | docs/implementacao.md |

Sete decisões de método sustentam o resto:

1. **a coluna `member_casual` ficou fora do agrupamento.** Ela é retirada da matriz antes de qualquer algoritmo rodar, e só é lida para descrever os segmentos;
2. **todos os algoritmos foram medidos na mesma régua**, a silhueta no mesmo espaço, e só depois de passar por uma regra de admissão declarada antes do resultado;
3. **a decisão de implantar saiu de uma regra**, também declarada antes: um critério crítico reprovado basta para barrar.
4. **a unidade de análise é a viagem** (`ride_id`), e o espaço do agrupamento tem só 5 colunas: hora em seno/cosseno (23h e 0h ficam vizinhas), fim de semana, e log de duração e de distância (as caudas longas não dominam a distância euclidiana);
5. **a estação ficou fora do agrupamento de propósito:** o "onde" é lido depois, cruzando o segmento de cada viagem com as estações de saída e chegada, para os tipos valerem em qualquer estação, inclusive em uma nova;
6. **a primeira iteração (mini batch k-means) foi reprovada** na estabilidade (ARI 0,548 < 0,80, critério crítico); a segunda, só k-means com k de 4 a 8, passou com ARI 0,923 sem mudar nenhum critério;
7. **o k-means venceu técnicas de outras famílias**: na terceira rodada, birch (hierárquica) e gaussian mixture (probabilística) varreram a mesma faixa de *k*, e a melhor silhueta de cada um ficou abaixo do k-means (birch 0,270 com o maior grupo em 26%; gaussian mixture 0,213, contra 0,274). O modelo vencedor saiu idêntico ao da segunda rodada.

## 4 · Resultados

| Resultado | Valor | Critério declarado |
|:--|:--|:--|
| Segmentos operáveis | 8 | 3 a 8 ✅ |
| Menor segmento | 8,9% | ≥ 3% da base ✅ |
| member_casual = member distingue os segmentos | 1,52 (p ≈ 0) | razão ≥ 1,3 e p < 0,05 ✅ |
| Registro novo classificável | 99,6% | acurácia ≥ 85% ✅ |
| Separação dos grupos | 0,274 | silhueta ≥ 0,25 ✅ |
| Cobertura da base | 100,0% | 100% com segmento ✅ (não crítico) |
| Maior segmento | 16,5% | ≤ 50% da base ✅ (não crítico) |
| Segmentos estáveis | 0,923 | ARI ≥ 0,80 em 5 reamostragens ✅ |

### Os 8 segmentos

| Segmento | Retrato | Registros | % da base | % member_casual = member |
|:--|:--|--:|--:|--:|
| Uso A | **Curta da manhã, dia útil** (12,1%). Pico às 8h, 5,4 min, 0,9 km, 91,5% membros: a última milha até o trabalho. | 120.054 | 12,1% | 91,5% |
| Uso B | **Curta da tarde, dia útil** (16,5%). Pico às 15h, 6,7 min, 0,9 km, 86,1% membros: recados e trechos curtos no meio do dia. | 164.466 | 16,5% | 86,1% |
| Uso C | **Curta da noite, dia útil** (15,1%). Pico às 19h, 6,4 min, 0,9 km, 85,6% membros: volta curta do trabalho e saída à noite. | 150.552 | 15,1% | 85,6% |
| Uso D | **Deslocamento longo da manhã** (11,1%). Pico às 9h, 16,8 min, 2,8 km, 81,5% membros: o commute inteiro feito de bicicleta. | 110.796 | 11,1% | 81,5% |
| Uso E | **Curta de fim de semana** (9,9%). Pico ao meio-dia, 7,0 min, 0,9 km, 79,1% membros: deslocamentos de bairro no sábado e domingo. | 98.764 | 9,9% | 79,1% |
| Uso F | **Deslocamento longo do fim da tarde** (16,2%). Pico às 17h, 19,0 min, 2,9 km, 77,9% membros: a volta para casa, mais longa e sem pressa que a ida. | 160.869 | 16,2% | 77,9% |
| Uso G | **Fim de semana à noite** (8,9%). Pico às 18h, 9,5 min, 1,2 km, 74,5% membros: saída de lazer no fim do dia. | 88.701 | 8,9% | 74,5% |
| Uso H | **Passeio de fim de semana** (10,1%). Pico às 14h, 24,6 min, 3,3 km, só 60,3% membros: lazer em parques e orla, onde estão os casuais. | 100.169 | 10,1% | 60,3% |

## 5 · Insights

| # | Insight | Evidência | Dono |
|:--|:--|:--|:--|
| 1 | A fatia de `member_casual` = member vai de 60,3% a 91,5% (1,52×) entre os segmentos | notebook 05 · avaliação | Marketing |
| 2 | As variáveis que mais separam os segmentos são fim_de_semana, hora_cos, hora_sin | notebook 05 · avaliação | Operações (rebalanceamento) |
| 3 | Um registro novo é atribuído ao segmento certo em 99,6% dos casos | notebook 05 · avaliação | Ciência de dados |
| 4 | A separação geométrica é adequada (silhueta 0,274) | notebook 05 · avaliação | Ciência de dados |
| 5 | O pico da manhã esvazia estações residenciais e de terminais e lota as de escritório em Midtown; à tarde o sentido se inverte | docs/tabelas/negocio/redistribuicao-manha-dia-util.csv e redistribuicao-tarde-dia-util.csv | Operações (rebalanceamento) |
| 6 | 38,9% das viagens de casuais já têm perfil de membro, concentradas no entorno do Central Park | docs/tabelas/negocio/p3-resumo.csv e p3-estacoes-alvo-assinatura.csv | Marketing |
| 7 | Regiões residenciais e de lazer (Brooklyn, Downtown, orla do Hudson) geram mais uso de fim de semana que Midtown (31% contra 25%) | docs/imagens/negocio/mapa-uso-por-estacao.png e perfil-de-uso-por-estacao.csv | Expansão |

## 6 · As perguntas SMART, respondidas

| Pergunta | Resposta medida nesta cadeia | Situação |
|:--|:--|:--|
| Quantos tipos de uso distintos aparecem nas viagens de maio/2023, e qual a participação de cada um no total de viagens? | Oito tipos de uso. Participação: A curta da manhã 12,1%, B curta da tarde 16,5%, C curta da noite 15,1%, D deslocamento longo da manhã 11,1%, E curta de fim de semana 9,9%, F deslocamento longo do fim da tarde 16,2%, G fim de semana à noite 8,9%, H passeio de fim de semana 10,1% (`docs/tabelas/negocio/p1-tipos-de-uso.csv`). | respondida |
| Em que horas e dias da semana, e em quais estações, cada tipo de uso se concentra (top 10 estações de saída e chegada por grupo)? | Hora mediana e dia: A 8h, B 15h, C 19h, D 9h e F 17h em dia útil; E 12h, G 18h e H 14h no fim de semana. As 10 estações de saída e de chegada de cada uso estão em `docs/tabelas/negocio/p2-top10-estacoes-por-uso.csv`; por exemplo, A sai de W 31 St & 7 Ave e chega em Broadway & E 14 St, e H se concentra no Central Park e na orla. O saldo por estação e faixa horária, para os caminhões, está nas tabelas `redistribuicao-*.csv`. | respondida |
| Que percentual das viagens de usuários casuais cai em grupos dominados por membros, e em quais estações esses casuais estão? | 38,9% (75.360 de 193.964 viagens de casuais) caem nos usos A–D, em que a fatia de membros supera a média de 80,5%. As estações com mais desses casuais são Grand Army Plaza & Central Park S, Central Park S & 6 Ave e 7 Ave & Central Park South (`p3-estacoes-alvo-assinatura.csv`). Ressalva: os dados não identificam o usuário, então trata-se de viagens, não de pessoas, e no entorno do Central Park parte pode ser de turistas, que não assinariam. | respondida, com ressalva |

## 7 · Implantação

* **classificação de registros novos** no notebook 06: o pré-processamento do 03 é refeito e conferido contra a saída do 03, e o modelo relido reproduz 100,0% dos segmentos;
* **aplicação de consulta** em `src/deployment/app.py` (`uv run invoke app`), local, que lê os artefatos do notebook 06: classifica um registro, classifica um lote em CSV com o desvio (PSI) e mostra a procedência do modelo;
* **grau de confiança**: registros com razão de fronteira a partir de 0,90 vão para revisão humana;
* **plano de entrada em produção em 3 janelas**, a primeira (sombra, D+0 a D+30). Pré-requisitos pendentes: cada segmento ter uma ação e uma métrica de negócio definidas com a área de negócio; o corte de fronteira estar calibrado contra o volume que a equipe consegue revisar.

## 8 · Monitoramento e manutenção

Sem gabarito, o que se acompanha é a entrada, a coesão e a composição. O plano propõe 6 indicadores — desvio de distribuição dos atributos (PSI), composição dos segmentos, registros de fronteira, coesão dos segmentos (silhueta), volume e integridade da carga e efeito no negócio — com gatilho e responsável.

| Indicador | Linha de base | Gatilho |
|:--|:--|:--|
| Desvio de distribuição dos atributos (PSI) | zero por definição: a base de treino é a referência (models/linha_de_base.json) | PSI ≥ 0,25 em qualquer atributo, ou ≥ 0,1 em três |
| Composição dos segmentos | Uso A 12,1% · Uso B 16,5% · Uso C 15,1% · Uso D 11,1% · Uso E 9,9% · Uso F 16,2% · Uso G 8,9% · Uso H 10,1% | variação ≥ 10 p.p. em qualquer segmento |
| Registros de fronteira | 11,0% da base com razão ≥ 0,90 | acima do volume que a equipe consegue revisar à mão |
| Coesão dos segmentos (silhueta) | 0,274 | queda de mais de 20% contra a linha de base, por dois trimestres seguidos |
| Volume e integridade da carga | 994.371 registros na base de treino | queda > 30% no volume ou rejeição > 5% dos registros |

A reciclagem do modelo: semestralmente, ou a cada 10% de registros novos, ou quando um gatilho do monitoramento disparar. A nova partição é comparada com a vigente pelo índice de Rand ajustado: a partir de 0,90, é a mesma estrutura; abaixo de 0,75, é outra segmentação e volta para a fase 5.

## 9 · O que não foi entregue

* **Capacidade e ocupação das docas:** o saldo de saídas e chegadas mostra onde a estação esvazia ou lota, mas não quando ela fica de fato vazia. Isso pede o feed GBFS da Citi Bike, a lacuna já registrada nos critérios de sucesso.
* **Mês inteiro:** a base tem 1 milhão de viagens de 01 a 14/05/2023 (o primeiro arquivo do mês), então não há duas semanas completas de cada dia da semana nem efeito de clima ou feriado.
* **Identificação do usuário:** sem um id de cliente, a resposta de Marketing é em viagens e estações, não numa lista de pessoas para a campanha.

## 10 · Próximos passos

1. Operações: testar por duas semanas as rotas de caminhão a partir das tabelas de redistribuição (manhã e tarde) e medir a queda de estações vazias ou cheias.
2. Marketing: campanha de assinatura nas estações-alvo fora do Central Park primeiro (Broadway & W 58 St, West St & Chambers St, 10 Ave & W 14 St), onde é menos provável que o casual seja turista.
3. Dados: juntar o feed GBFS (capacidade e ocupação) e os demais arquivos de maio, e refazer o 05 com o mês inteiro.
4. Pré-requisito da primeira janela: cada segmento ter uma ação e uma métrica de negócio definidas com a área de negócio.
5. Pré-requisito da primeira janela: o corte de fronteira estar calibrado contra o volume que a equipe consegue revisar.

## 11 · Como reproduzir

```bash
uv sync
uv run invoke notebooks
uv run invoke app
```

A semente do projeto é 42.
