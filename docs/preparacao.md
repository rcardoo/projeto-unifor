# Preparação dos dados

Esta página descreve **o que foi feito com os dados** entre a origem e a análise: como eles
são materializados, que regras de limpeza foram aplicadas e como a transformação é
conferida.

!!! tip "Como preencher esta página"
    Preencha em par com [Entendimento dos dados](entendimento-dados.md): lá ficam os achados
    de qualidade, aqui ficam as decisões tomadas a respeito deles.

    Regras práticas:

    - separe os dados em **camadas** e trate a camada bruta como imutável — reprocessar deve
      sempre partir dela, nunca de um arquivo editado à mão;
    - toda regra de limpeza vem acompanhada do **motivo**; regra sem motivo é removida na
      primeira refatoração e o problema volta;
    - a carga precisa ser **idempotente**: reexecutar não pode duplicar dado nem exigir
      recomeçar do zero;
    - registre as **conferências** que provam que a transformação não perdeu nem inventou
      dado — é o que permite confiar nos números depois;
    - decisão sobre outlier é decisão de negócio, não de código: declare se o extremo é
      legítimo e o que foi feito com ele.

## Arquitetura em camadas

```mermaid
flowchart TD
    A["Origem<br/>formato e volume"] -->|"módulo de ingestão"| B
    B["data/raw<br/>cópia imutável"] -->|"módulo de preparação"| C
    C["data/processed/base curada<br/>colunas selecionadas e limpas"] --> D
    D["data/processed/agregados<br/>um por objetivo"]
```

| Camada | Diretório | Papel |
|:---|:---|:---|
| Bruta | `data/raw` | cópia imutável da origem |
| Curada | `data/processed/202305-citibike-tripdata_1_tratado.csv` | colunas selecionadas, tipadas e limpas (notebook 02) |
| Agregada | `data/processed/<agregados>` | um agregado por objetivo de negócio |
| Pré-processada | `data/processed/202305-citibike-tripdata_1_preparada.csv` | numéricas e ordinais transformadas, nominais em *one-hot* (notebook 03) |

## Materialização da camada bruta

O arquivo CSV da Citi Bike é copiado como está para `data/raw`, um arquivo por parte do mês, sem conversão. A camada bruta fica igual à origem, e a conferência é o hash.

```
data/raw/202305-citibike-tripdata_1.csv
```

É idempotente: `references/ingestao.json` guarda o sha256 do arquivo (`2238d0e9…`), linhas (1.000.000) e colunas (13). Uma nova ingestão do mesmo arquivo é conferida contra esse manifesto.

!!! note "Decisão técnica (opcional)"
    Use um bloco como este para registrar uma escolha de implementação não óbvia —
    ordenação, compressão, particionamento, uso de memória — e o motivo dela.

## Regras de limpeza

As regras estão implementadas em `notebooks/02-ajustes-dados.ipynb` e são aplicadas em uma única passada sobre `data/raw/202305-citibike-tripdata_1.csv`, sem alterá-la. A base tratada vai para `data/processed/202305-citibike-tripdata_1_tratado.csv`, e o efeito de cada regra fica em `reports/tables/preparacao/02-ajustes.csv`.

| # | Regra | Motivo |
|:-:|:---|:---|
| 1 | started_at em data | O CSV traz a hora de retirada como texto; sem converter não há hora, dia da semana nem duração. |
| 2 | ended_at em data | A hora de devolução vem como texto; é preciso data para calcular a duração da viagem. |
| 3 | Remover viagens sem origem ou sem destino | 0,39% das viagens não têm estação ou coordenada final (bicicleta perdida, roubada ou deixada fora do sistema) e 0,01% não têm origem. Sem as duas pontas não há distância nem saldo por estação, que são a base da pergunta. |
| 4 | Duração da viagem em minutos | A duração é o primeiro traço do tipo de uso: trajeto curto de deslocamento × passeio longo. A base não a traz pronta. |
| 5 | Remover viagens inválidas ou fora do período | Menos de 1 min é retirada desistida ou rebalanceamento; mais de 3 h (0,3%) é falha de devolução (cauda até 50 dias). As 120 viagens iniciadas antes de maio são registros residuais: o período analisado é 01 a 14/05/2023. |
| 6 | Variáveis de uso: quando, quanto e como | A base só traz carimbos de tempo e coordenadas; o tipo de uso está em quando (hora, dia, fim de semana), quanto (duração, distância) e como (velocidade, ida e volta, elétrica). A hora vira seno/cosseno porque é cíclica, e duração/distância viram log pela cauda longa vista na EDA. Velocidade limitada a 40 km/h (acima disso é erro de GPS). |

??? note "Regras que costumam aparecer aqui"
    - seleção das colunas que sustentam os objetivos, para reduzir uma tabela larga a um
      conjunto navegável;
    - normalização de texto (`trim`, caixa, acentuação) — sem isso a mesma categoria vira
      várias;
    - conversão de sentinelas em `NULL`, com as exceções deliberadas declaradas;
    - `coalesce` nas métricas, para que somas não virem nulo;
    - renomeação de rótulos longos, para que gráficos e tabelas fiquem legíveis;
    - derivação de colunas novas a partir das existentes.

O dicionário fica em `references/dicionario.json` (exportado em `data/processed/dicionario.csv`). As colunas derivadas têm a expressão registrada nas regras de `references/regras-limpeza.json`.

## O pré-processamento

O notebook 03 prepara a base tratada para algoritmos baseados em distância. As colunas
são separadas pelo tipo declarado no dicionário de dados do notebook 00, e cada bloco
recebe a sua transformação. A entrada é `data/processed/202305-citibike-tripdata_1_tratado.csv`.

| Bloco | Colunas | Na base preparada | Transformação |
|:---|---:|---:|:---|
| Numéricas | 5 | 5 | `StandardScaler`: média 0 e desvio padrão 1 |
| Temporais | 2 | 0 | Descartadas: o tempo não entra na distância entre os registros |
| Fora do modelo | 11 | 0 | Identificadores, reservadas e removidas: ride_id, start_station_name, start_station_id, end_station_name, end_station_id, member_casual, rideable_type, start_lat, start_lng, end_lat, end_lng |

São **5 colunas** em `data/processed/202305-citibike-tripdata_1_preparada.csv`, para 994.371 registros. Identificadores e reservadas ficam em `data/processed/202305-citibike-tripdata_1_preparada_fora_do_modelo.csv`, na mesma ordem das linhas, para a avaliação.

As numéricas foram padronizadas (z-score) para que hora, fim de semana, duração e distância pesem igual no k-means. Duração e distância foram para log por causa da cauda longa, e a hora para seno/cosseno por ser cíclica. Coordenadas e tipo de bicicleta ficaram fora. Fica em aberto: a estação, que entra só na leitura dos segmentos, e a ocupação das docas, que a base não tem.

## Conferências

Validações executadas antes de seguir para a análise:

- **contagem de linhas** — &lt;o que é comparado com o quê&gt;;
- **métricas** — &lt;quais somas precisam bater entre camadas&gt;;
- **efeito da limpeza** — &lt;cardinalidade antes e depois nas dimensões afetadas&gt;;
- **perfil de qualidade** — &lt;onde o relatório de nulos e cardinalidade é gravado&gt;;
- **totais dos agregados** — &lt;cada agregado reproduz o total do seu recorte&gt;.

## Agregados

Um agregado por objetivo de negócio, no menor grão que aquele objetivo precisa.

| Agregado | Objetivo | Grão |
|:---|:-:|:---|
| `nome_do_agregado` | &lt;n&gt; | &lt;dimensões que compõem o grão&gt; |
| `nome_do_agregado` | &lt;n&gt; | &lt;dimensões que compõem o grão&gt; |

A coluna **Objetivo** referencia a numeração dos [critérios de sucesso](criterios-sucesso.md).

## Tratamento de outliers

Os extremos de coordenada são estações reais e foram mantidos. Na duração, < 1 min e > 3 h foram removidos como falha. O restante da cauda (passeios longos) é legítimo e foi mantido, com log de duração e de distância no modelo e mediana nas descrições.

## Reprodução

```bash
# comandos que refazem cada camada
uv run invoke ingestao      # data/raw
uv run invoke preparacao    # data/processed
```
