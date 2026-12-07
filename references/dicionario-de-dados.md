# Dicionário de dados

> Gerado pelo BEDA a partir de `references/dicionario.json`. O notebook `notebooks/00-dicionario-dados.ipynb` produz os arquivos que os outros notebooks leem (`data/processed/dicionario.csv` e `escala.csv`). Não edite este arquivo à mão: use o formulário.

Base descrita: `data/raw/202305-citibike-tripdata_1.csv` · 1000000 linhas × 13 colunas.

## Numéricas (4)

| Coluna | Tipo | Papel | Descrição |
|:---|:---|:---|:---|
| `start_lat` | Contínua | atributo | Latitude do ponto de retirada (graus) |
| `start_lng` | Contínua | atributo | Longitude do ponto de retirada (graus) |
| `end_lat` | Contínua | atributo | Latitude do ponto de devolução (graus) |
| `end_lng` | Contínua | atributo | Longitude do ponto de devolução (graus) |

## Temporais (2)

| Coluna | Tipo | Papel | Descrição |
|:---|:---|:---|:---|
| `started_at` | Temporal | atributo | Data e hora em que a bicicleta foi retirada (horário de Nova York) |
| `ended_at` | Temporal | atributo | Data e hora em que a bicicleta foi devolvida |

## Nominais (7)

| Coluna | Tipo | Papel | Descrição |
|:---|:---|:---|:---|
| `ride_id` | Nominal | identificador | Código único da viagem |
| `rideable_type` | Nominal | atributo | Tipo de bicicleta usada: clássica ou elétrica |
| `start_station_name` | Nominal | identificador | Nome da estação de retirada |
| `start_station_id` | Nominal | identificador | Código da estação de retirada |
| `end_station_name` | Nominal | identificador | Nome da estação de devolução (vazio quando a elétrica foi deixada fora de estação) |
| `end_station_id` | Nominal | identificador | Código da estação de devolução |
| `member_casual` | Nominal | reservada | Tipo de usuário: membro (assinante anual) ou casual (passe avulso/diário). Fica fora do agrupamento; serve para interpretar os grupos |
