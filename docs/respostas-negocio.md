# Respostas ao negócio

A pergunta do projeto: **que tipos de uso da bicicleta existem, e onde e quando cada um acontece?** As tabelas abaixo cruzam o segmento de cada viagem (`data/processed/segmentos.csv`) com as estações e a hora. Estão em `docs/tabelas/negocio/` e as figuras em `docs/imagens/negocio/`.

## Os 8 tipos de uso e quando acontecem

| Uso | Tipo | Participação | Quando | Duração | Distância | Membros |
|:--|:--|--:|:--|--:|--:|--:|
| A | Curta da manhã | 12,1% | dia útil, 8h | 5,4 min | 0,9 km | 91,5% |
| B | Curta da tarde | 16,5% | dia útil, 15h | 6,7 min | 0,9 km | 86,1% |
| C | Curta da noite | 15,1% | dia útil, 19h | 6,4 min | 0,9 km | 85,6% |
| D | Deslocamento longo da manhã | 11,1% | dia útil, 9h | 16,8 min | 2,8 km | 81,5% |
| E | Curta de fim de semana | 9,9% | fim de semana, 12h | 7,0 min | 0,9 km | 79,1% |
| F | Deslocamento longo do fim da tarde | 16,2% | dia útil, 17h | 19,0 min | 2,9 km | 77,9% |
| G | Fim de semana à noite | 8,9% | fim de semana, 18h | 9,5 min | 1,2 km | 74,5% |
| H | Passeio de fim de semana | 10,1% | fim de semana, 14h | 24,6 min | 3,3 km | 60,3% |

![Viagens por hora e tipo de uso](imagens/negocio/uso-por-hora.png)

As 10 estações de saída e chegada de cada uso estão em `tabelas/negocio/p2-top10-estacoes-por-uso.csv`.

## Redistribuição (Operações)

O saldo de chegadas menos saídas por dia, em dias úteis. Um saldo negativo quer dizer que a estação perde bicicletas e precisa ser reabastecida; um positivo, que acumula e precisa de recolhimento.

| Faixa | Perdem bicicletas | Acumulam bicicletas |
|:--|:--|:--|
| Manhã (dia útil) | 8 Ave & W 31 St (−50), W 43 St & 10 Ave (−45), FDR Drive & E 35 St (−44) | E 47 St & Park Ave (+95), 1 Ave & E 68 St (+88), W 18 St & 6 Ave (+73) |
| Tarde (dia útil) | North Moore St & Greenwich St (−112), West St & Chambers St (−79), Cleveland Pl & Spring St (−72) | 11 Ave & W 41 St (+79), 9 Ave & W 22 St (+70) |

As listas completas estão em `tabelas/negocio/redistribuicao-manha-dia-util.csv` e `redistribuicao-tarde-dia-util.csv`. Ressalva: este é o saldo de viagens, não a ocupação das docas. Sem o feed GBFS não dá para saber quando a estação de fato fica vazia.

## Conversão de casuais (Marketing)

Os usos A a D têm uma fatia de membros acima da média (80,5%). **38,9% das viagens de casuais (75.360 de 193.964)** caem neles, ou seja, já se parecem com as de membros.

| Estação | Viagens de casuais em uso de membro | Fatia das viagens de casuais da estação |
|:--|--:|--:|
| Grand Army Plaza & Central Park S | 634 | 41,8% |
| Central Park S & 6 Ave | 625 | 51,1% |
| 7 Ave & Central Park South | 494 | 29,5% |
| Broadway & W 58 St | 418 | 39,1% |
| West St & Chambers St | 366 | 40,5% |

!!! warning "Ressalva"
    A base não identifica o usuário: os números são viagens, não pessoas. No entorno do Central Park, parte dos casuais deve ser de turistas, que não assinariam. Por isso a campanha deve começar pelas estações fora do parque.

## Expansão

![Uso predominante por estação](imagens/negocio/mapa-uso-por-estacao.png)

Midtown é dominada pelo deslocamento de dia útil: a fatia de uso de fim de semana fica em 24,8% na mediana das estações. Brooklyn, Downtown e a orla do Hudson ficam em torno de 31%. Na prática, uma estação nova em área de escritório vai gerar pico de dia útil e saldo forte por faixa horária, e uma em área residencial ou de lazer vai gerar mais passeios de fim de semana e mais casuais. O perfil de cada estação está em `tabelas/negocio/perfil-de-uso-por-estacao.csv`.
