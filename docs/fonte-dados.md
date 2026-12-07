# Fonte de dados

Esta página descreve **de onde vêm os dados** do projeto: a origem, como ela está
organizada, qual é o grão de cada registro e como a carga é reproduzida.

!!! tip "Como preencher esta página"
    Substitua os textos em destaque pelos do seu projeto. Preencha antes de começar a
    análise — quem chega depois no repositório lê esta página primeiro.

    Regras práticas:

    - descreva a origem de forma que **outra pessoa consiga acessá-la** (sistema, caminho,
      credencial necessária), sem expor segredos ou caminhos com dados pessoais;
    - registre o **grão** em uma frase: "cada linha é um(a) …";
    - anote **volumetria e período**, que são o que dimensiona todo o resto do projeto;
    - liste as **métricas aditivas** separadamente das dimensões — são elas que podem ser
      somadas com segurança;
    - deixe a seção de reprodução com os comandos reais, testados.

## Origem

**A fonte.** A base principal é `data/raw/202305-citibike-tripdata_1.csv`, com 1.000.000 registros e 13 colunas. Ela vem de: Citi Bike / Lyft (2023). Citi Bike System Data, viagens de maio de 2023 (202305-citibike-tripdata). https://citibikenyc.com/system-data. O arquivo foi enviado à mão para a pasta: não há endereço de download, e a prova de origem é o hash do conteúdo registrado no manifesto. Período coberto: maio de 2023.

!!! quote "Citação"
    Citi Bike / Lyft (2023). Citi Bike System Data, viagens de maio de 2023 (202305-citibike-tripdata). https://citibikenyc.com/system-data

!!! info "Licença e uso"
    Citi Bike Data License Agreement: uso livre com citação

!!! warning "Dados sensíveis"
    Não versione caminhos que contenham nome de usuário, token ou host interno
    identificável. Prefira um placeholder aqui e o valor real em um `.env` fora do git.

### Extração vigente

**O manifesto da carga.** A cada execução, `uv run invoke ingestao` grava `data/raw/manifesto_carga.json` com a origem, a data da carga, o tamanho, o hash SHA-256 e as dimensões de cada fonte. A carga **falha** se o conteúdo não bater com o hash fixado ou as dimensões não baterem com as declaradas: é o que permite detectar que a origem mudou.

| Arquivo | Origem | Carregado em | Linhas × colunas | Tamanho | SHA-256 | Situação |
|:---|:---|:---|---:|---:|:---|:---|
| `data/raw/202305-citibike-tripdata_1.csv` | enviado à mão | 07/12/2026 | 1.000.000 × 13 | 186,5 MB | `2238d0e9408f…` | ✅ conferida |

| Coluna | Conteúdo |
|:---|:---|
| `ride_id` | identificador da viagem |
| `rideable_type` | bicicleta clássica ou elétrica |
| `started_at`, `ended_at` | retirada e devolução |
| `start_station_*`, `end_station_*` | nome e id das estações de origem e destino |
| `start_lat`/`lng`, `end_lat`/`lng` | coordenadas das pontas |
| `member_casual` | membro (assinante) ou casual |

## Organização da origem

A Citi Bike publica um arquivo por mês, dividido em partes de até 1 milhão de linhas (`202305-citibike-tripdata_1.csv`, `_2`, …). Este projeto usa a primeira parte de maio de 2023, que cobre de 01 a 14/05.

```
s3.amazonaws.com/tripdata/
└── 202305-citibike-tripdata.zip
    ├── 202305-citibike-tripdata_1.csv   ← este projeto (01–14/05)
    ├── 202305-citibike-tripdata_2.csv
    └── ...
```

| Característica | Valor |
|:---|---:|
| Partições | — |
| Arquivos | 1 |
| Registros | 1.000.000 |
| Colunas | 13 |
| Volume na origem | 186,5 MB |
| Período | maio de 2023 |

## Grão e conteúdo

Cada linha é um(a) **viagem** (`ride_id`).

Há três dimensões embutidas na viagem: estação de origem (nome, id, latitude e longitude), estação de destino (os mesmos quatro campos) e tipo de bicicleta. O tipo de usuário (`member_casual`) é um atributo da viagem.

As métricas aditivas são:

| Métrica | Descrição |
|:---|:---|
| contagem de viagens | número de linhas (viagens) |
| `duracao_min` (derivada) | minutos entre retirada e devolução |

## Fluxo de dados no projeto

```mermaid
flowchart LR
    A["Origem<br/>formato e volume"] --> B["data/raw<br/>o que é materializado"]
    B --> C["data/processed/base curada<br/>colunas curadas"]
    C --> D["data/processed/agregados<br/>um por objetivo"]
    D --> E["notebooks<br/>figuras, tabelas e relatórios"]
```

**A carga.** O módulo `src/data/ingestao.py` (`uv run invoke ingestao`) materializa `data/raw` e confere cada fonte; os notebooks leem dali. A carga é idempotente: rodar de novo não baixa nem duplica nada, e um download interrompido não deixa arquivo pela metade.

## Fontes complementares

Dados que não vêm da origem principal, mas entram na análise.

| Arquivo | Conteúdo |
|:---|:---|
| — | Nenhuma: o projeto usa só a base principal. |

## Reprodução

```bash
uv run invoke ingestao                        # baixa o que falta, confere e grava o manifesto
uv run python -m src.data.ingestao --forcar   # baixa tudo de novo
uv run invoke notebooks                       # do dicionário à implantação
```
