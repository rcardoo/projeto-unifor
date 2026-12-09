# Modelagem dos dados

Esta página descreve **o desenho do experimento de modelagem**: qual problema o modelo
resolve, sobre que unidade de análise ele opera, quais variáveis entram, qual técnica foi
escolhida e como o resultado é avaliado.

!!! tip "Como preencher esta página"
    Nem todo objetivo exige modelo — objetivos descritivos são resolvidos na
    [análise exploratória](analise-exploratoria.md). Declare logo no início **quais**
    objetivos exigem modelagem e por quê.

    Regras práticas:

    - a **unidade de análise** vem da pergunta de negócio, não do formato da tabela; se a
      pergunta é sobre o cliente, um registro por transação faria os clientes recorrentes
      dominarem o resultado;
    - amarre cada variável ao **critério de aceite** que a pediu, e marque as que você
      acrescentou por conta própria;
    - justifique a **técnica** pelo tipo de dado (categórico, contínuo, misto, textual,
      temporal) — não pela familiaridade com a biblioteca;
    - toda métrica de avaliação vem com a **direção de leitura** (maior é melhor / menor é
      melhor) e com a ressalva de quando ela engana;
    - liste as **saídas** com caminho: modelo serializado, tabelas de resultado e figuras.

## Problema

Separar as viagens em tipos de uso, por quando acontecem e quão longas são, para saber onde e quando cada uso ocorre. Corresponde aos três objetivos dos [critérios de sucesso](criterios-sucesso.md): redistribuição, conversão de casuais e expansão.

A modelagem está dividida em notebooks, cada um com uma pergunta, gerados pelo formulário de modelagem do BEDA (`references/modelagem.json`).

| Notebook | Pergunta | Saída |
|:---|:---|:---|
| `04-0-modelagem-cluster` | Qual algoritmo, com qual configuração, segmenta melhor? | O modelo vencedor e o segmento de cada registro |
| `04-2-modelagem-reducao` | Quais variáveis carregam a estrutura da base? | Bases reduzidas por PCA e UMAP, com a relevância de cada variável |

## Unidade de análise

Um registro por **viagem** (`data/processed/202305-citibike-tripdata_1_preparada.csv`).

A entrada é a base preparada do notebook 03 (`data/processed/202305-citibike-tripdata_1_preparada.csv`): **994.371 registros × 5 colunas**, vindas de 5 variáveis. As reservadas (`member_casual`) ficam fora do modelo e servem para descrever os segmentos.

A viagem, porque o tipo de uso é uma propriedade de cada deslocamento: o mesmo membro vai ao trabalho de manhã e passeia no domingo. Agregar por estação misturaria usos diferentes na mesma linha e perderia o "quando". Agregar por usuário é impossível, porque a base não o identifica.

## Variáveis

| Critério pede | Variável usada | Observação |
|:---|:---|:---|
| quando (dia) | `fim_de_semana` | 1 = sábado ou domingo |
| quando (hora) | `hora_sin` | hora cíclica |
| quando (hora) | `hora_cos` | hora cíclica |
| quanto (tempo) | `log_duracao` | log dos minutos |
| quanto (espaço) | `log_distancia` | log(1 + km em linha reta) |

A hora em seno e cosseno mantém 23h e 0h vizinhas; `fim_de_semana` separa a rotina de trabalho do lazer; o log de duração e de distância separa a viagem curta de última milha do deslocamento longo e do passeio, sem que as caudas dominem a distância euclidiana.

### Pré-processamento

As transformações são as do notebook 03, descritas em [Preparação dos dados](preparacao.md): numéricas e ordinais levadas a uma escala comum, nominais em colunas 0/1 (*one-hot*). Assim a distância entre dois registros pesa todas as variáveis na mesma régua.

??? note "Transformações que costumam entrar aqui"
    - agrupamento de categorias raras em `Outros`, para que o modelo não gaste capacidade
      descrevendo ruído;
    - decisão sobre ausência: virar categoria própria, ser imputada ou excluir a linha;
    - transformação de escala em contagens com cauda longa (`log1p`, padronização);
    - codificação de categóricas, coerente com a técnica escolhida;
    - balanceamento, quando a classe de interesse é rara.

## Técnica

Agrupamento (aprendizado não supervisionado): não há um rótulo a prever, e o objetivo é descobrir em quantos grupos a base se divide e quais são. Como cada algoritmo define "grupo" de um jeito (centroides, hierarquia, mistura de distribuições, densidade), algoritmos de famílias diferentes são comparados **na mesma régua**: a silhueta euclidiana, no mesmo espaço.

```mermaid
flowchart LR
    A["base preparada<br/>994.371 × 5"] --> B["varredura<br/>3 algoritmos, 35 configurações"]
    B --> C["regra de admissão<br/>35 aprovadas"]
    C --> D["maior silhueta<br/>k-means, k = 8"]
    D --> E["perfil dos segmentos<br/>em unidades de negócio"]
```

Cada configuração da grade é treinada na **base completa** e rotula todos os registros. Antes de comparar silhuetas, a configuração precisa passar pela regra de admissão; entre as aprovadas, vence a maior silhueta. O vencedor é reajustado e seus segmentos são descritos na base em unidades de negócio.

### O desenho do experimento

| Família | Algoritmos | O que é varrido |
|:---|:---|:---|
| Centroides | k-means | *k* e a inicialização |
| Hierárquica | birch | *k* e o limiar |
| Probabilística | gaussian mixture | número de componentes e tipo de covariância |

Os algoritmos testam *k* ∈ {4, 5, 6, 7, 8}. São **35 configurações**, todas treinadas na base inteira e medidas pela silhueta euclidiana, calculada numa amostra fixa de 10.000 dos 994.371 registros.

### A regra de admissão

Antes de comparar silhuetas, a configuração precisa passar por três filtros de negócio:

1. **entre 4 e 8 segmentos**: a faixa que o negócio consegue operar;
2. **nenhum segmento com mais de 60,0% da base**: um grupo assim não segmenta, só isola exceções;
3. **no máximo 20,0% dos registros sem grupo**: o ruído dos algoritmos de densidade.

## Avaliação do modelo

| Métrica | Leitura |
|:---|:---|
| Silhueta (euclidiana) | De −1 a 1, **maior é melhor**: cada registro está mais perto do próprio grupo do que do vizinho. É a régua comum a todos os algoritmos |
| Maior segmento | Fatia da base no maior grupo, **menor é melhor** até certo ponto: um grupo com quase tudo não segmenta |
| Ruído | Fatia sem grupo (só nos de densidade), **menor é melhor** |
| Peso (04-1) | O custo que cada algoritmo minimiza; **sempre cai** com *k*, e o cotovelo diz onde a queda perde fôlego |

Não há divisão treino/teste: o agrupamento não tem rótulo a acertar, e a escolha é feita na base inteira. A grade de cada algoritmo está em [O desenho do experimento](#o-desenho-do-experimento); o critério é a regra de admissão, depois a maior silhueta. A estabilidade da partição (reamostragem) não é medida aqui.

!!! warning "Ressalva de métrica"
    A silhueta engana em dois sentidos. Configurações degeneradas — um grupo com quase tudo, ou
    muito ruído — podem ter a maior silhueta, por isso a regra de admissão vem antes. E com
    muitas colunas, a maioria *one-hot*, as distâncias se concentram e a silhueta fica baixa
    em todos os algoritmos. Quando os primeiros colocados empatam, o desempate é de negócio.

### Os algoritmos comparados

A melhor configuração aprovada de cada algoritmo, em ordem de silhueta:

| Algoritmo | Melhor configuração | Segmentos | Silhueta | Maior segmento | Ruído |
|:---|:---|:-:|--:|--:|--:|
| **k-means** | `init k-means++` | **8** | **0,274** | 16,5% | 0,0% |
| birch | `threshold 2.0` | 7 | 0,270 | 26,3% | 0,0% |
| gaussian mixture | `covariance_type diag` | 7 | 0,213 | 18,9% | 0,0% |

![Melhor silhueta por número de grupos](imagens/modelagem/cluster-silhueta-por-grupos.png)

### A escolha do modelo

O vencedor é o **k-means com 8 segmentos** (`init k-means++`), com silhueta de **0,274**. O modelo ajustado é gravado em `models/model_k_means.joblib`, o segmento de cada registro em `data/processed/segmentos.csv` e o resumo da escolha em `models/selecionado.json`.

## Interpretação do resultado

Os segmentos do vencedor são nomeados de A em diante, da maior para a menor fatia de `member_casual` = member, e descritos na base em unidades de negócio (a entrada do notebook 03), incluindo as colunas reservadas, que não entraram no agrupamento. A silhueta média de cada segmento diz o quanto ele é coeso.

### Os segmentos

|  | Uso A | Uso B | Uso C | Uso D | Uso E | Uso F |
|:---|--:|--:|--:|--:|--:|--:|
| Registros | 227.367 | 279.188 | 97.792 | 200.182 | 89.214 | 100.628 |
| % da base | 22,9% | 28,1% | 9,8% | 20,1% | 9,0% | 10,1% |
| % member_casual = member | 88,9% | 85,4% | 80,5% | 77,5% | 72,8% | 60,5% |
| member_casual (mais frequente) | member (89%) | member (85%) | member (80%) | member (78%) | member (73%) | member (60%) |
| start_lat (mediana) | 40,74 | 40,74 | 40,74 | 40,74 | 40,73 | 40,74 |
| start_lng (mediana) | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 |
| rideable_type (mais frequente) | classic_bike (60%) | classic_bike (61%) | classic_bike (67%) | electric_bike (51%) | classic_bike (62%) | classic_bike (59%) |
| duracao_min (mediana) | 6,92 | 6,95 | 6,35 | 20,91 | 10,90 | 23,72 |
| distancia_km (mediana) | 1,10 | 0,99 | 0,86 | 3,35 | 1,37 | 3,10 |
| hora (mediana) | 9 | 18 | 12 | 16 | 18 | 14 |
| fim_de_semana (mediana) | 0 | 0 | 1 | 0 | 1 | 1 |
| ida_e_volta (mediana) | 0 | 0 | 0 | 0 | 0 | 0 |
| velocidade_kmh (mediana) | 10,19 | 9,37 | 9,00 | 10,39 | 8,69 | 8,82 |
| Silhueta média | 0,338 | 0,317 | 0,281 | 0,191 | 0,232 | 0,278 |

Registros com silhueta negativa — mais perto de outro segmento do que do próprio: 1,5%.

![Os segmentos no plano dos dois primeiros componentes](imagens/modelagem/cluster-segmentos.png)

|  | Uso A | Uso B | Uso C | Uso D | Uso E | Uso F | Uso G | Uso H |
|:---|--:|--:|--:|--:|--:|--:|--:|--:|
| Registros | 120.054 | 164.466 | 150.552 | 110.796 | 98.764 | 160.869 | 88.701 | 100.169 |
| % da base | 12,1% | 16,5% | 15,1% | 11,1% | 9,9% | 16,2% | 8,9% | 10,1% |
| % member_casual = member | 91,5% | 86,1% | 85,6% | 81,5% | 79,1% | 77,9% | 74,5% | 60,3% |
| member_casual (mais frequente) | member (92%) | member (86%) | member (86%) | member (81%) | member (79%) | member (78%) | member (74%) | member (60%) |
| start_lat (mediana) | 40,74 | 40,74 | 40,74 | 40,74 | 40,74 | 40,74 | 40,74 | 40,74 |
| start_lng (mediana) | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 |
| rideable_type (mais frequente) | classic_bike (63%) | classic_bike (58%) | classic_bike (62%) | classic_bike (52%) | classic_bike (67%) | classic_bike (51%) | classic_bike (63%) | classic_bike (58%) |
| duracao_min (mediana) | 5,38 | 6,66 | 6,44 | 16,81 | 7,05 | 18,99 | 9,45 | 24,59 |
| distancia_km (mediana) | 0,90 | 0,93 | 0,94 | 2,79 | 0,95 | 2,93 | 1,17 | 3,28 |
| hora (mediana) | 8 | 15 | 19 | 9 | 12 | 17 | 18 | 14 |
| fim_de_semana (mediana) | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 1 |
| ida_e_volta (mediana) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| velocidade_kmh (mediana) | 10,39 | 9,19 | 9,49 | 10,78 | 9,03 | 10,12 | 8,61 | 8,87 |
| Silhueta média | 0,370 | 0,249 | 0,270 | 0,265 | 0,281 | 0,279 | 0,225 | 0,251 |

|  | Uso A | Uso B | Uso C | Uso D | Uso E | Uso F | Uso G | Uso H |
|:---|--:|--:|--:|--:|--:|--:|--:|--:|
| Registros | 120.054 | 164.466 | 150.552 | 110.796 | 98.764 | 160.869 | 88.701 | 100.169 |
| % da base | 12,1% | 16,5% | 15,1% | 11,1% | 9,9% | 16,2% | 8,9% | 10,1% |
| % member_casual = member | 91,5% | 86,1% | 85,6% | 81,5% | 79,1% | 77,9% | 74,5% | 60,3% |
| member_casual (mais frequente) | member (92%) | member (86%) | member (86%) | member (81%) | member (79%) | member (78%) | member (74%) | member (60%) |
| start_lat (mediana) | 40,74 | 40,74 | 40,74 | 40,74 | 40,74 | 40,74 | 40,74 | 40,74 |
| start_lng (mediana) | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 | -73,98 |
| rideable_type (mais frequente) | classic_bike (63%) | classic_bike (58%) | classic_bike (62%) | classic_bike (52%) | classic_bike (67%) | classic_bike (51%) | classic_bike (63%) | classic_bike (58%) |
| duracao_min (mediana) | 5,38 | 6,66 | 6,44 | 16,81 | 7,05 | 18,99 | 9,45 | 24,59 |
| distancia_km (mediana) | 0,90 | 0,93 | 0,94 | 2,79 | 0,95 | 2,93 | 1,17 | 3,28 |
| hora (mediana) | 8 | 15 | 19 | 9 | 12 | 17 | 18 | 14 |
| fim_de_semana (mediana) | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 1 |
| ida_e_volta (mediana) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| velocidade_kmh (mediana) | 10,39 | 9,19 | 9,49 | 10,78 | 9,03 | 10,12 | 8,61 | 8,87 |
| Silhueta média | 0,370 | 0,249 | 0,270 | 0,265 | 0,281 | 0,279 | 0,225 | 0,251 |

### Redução de dimensionalidade

O notebook 04-2 não treina agrupamentos: aplica reduções de dimensionalidade e mostra **quais variáveis mais pesam** em cada uma.

Na base preparada, 5 colunas vêm de 5 variáveis; a relevância é somada por variável de origem (o *one-hot* espalha uma variável em várias colunas).

| Redução | Resultado | Como a relevância é medida |
|:---|:---|:---|
| **PCA** | 4 componentes guardam 93,5% da variância; PC1 explica 33,8% e PC2, 26,1% | Cargas ao quadrado, ponderadas pela variância de cada componente |

| # | PCA |
|:-:|:---|
| 1 | hora_cos (21,4%) |
| 2 | fim_de_semana (21,3%) |
| 3 | hora_sin (21,3%) |
| 4 | log_distancia (18,1%) |
| 5 | log_duracao (17,9%) |

![A base nas duas primeiras dimensões de cada redução](imagens/modelagem/reducao-dispersao.png)

## Saídas

| Arquivo | Conteúdo |
|:---|:---|
| `data/processed/segmentos.csv` | Segmento de cada registro, na ordem da base (04-0) |
| `models/model_k_means.joblib` | O modelo vencedor, ajustado (04-0) |
| `models/selecionado.json` | Nome, parâmetros, número de segmentos, silhueta e arquivo do vencedor (04-0) |
| `data/processed/202305-citibike-tripdata_1_preparada_pca.csv` | A base reduzida por PCA (04-2) |
| `docs/imagens/modelagem/*.png` | As figuras dos notebooks 04 |
| `docs/tabelas/modelagem/*.csv` | As tabelas desta página |

## Reprodução

```bash
uv run invoke notebooks     # executa a cadeia; a fase 4 são os notebooks 04-0 a 04-3
```

No BEDA: tela **Modelagem**, botão “Rodar a modelagem”.
