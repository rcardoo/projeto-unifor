# Entendimento dos dados

Esta página responde a três perguntas sobre o conjunto de dados: **o que existe**, **em que
qualidade** e **o que isso impede ou permite** dentro dos objetivos do projeto.

!!! tip "Como preencher esta página"
    Preencha depois de [Fonte dos dados](fonte-dados.md) e antes de
    [Preparação dos dados](preparacao.md): aqui você descreve o que encontrou, lá você
    descreve o que fez a respeito.

    Regras práticas:

    - descreva o **grão** antes de qualquer outra coisa — quase todo erro de análise nasce
      de somar coisas em grãos diferentes;
    - agrupe as colunas por **dimensão de negócio**, não em ordem alfabética: é assim que
      quem conhece o negócio procura;
    - confronte os dados com os [critérios de sucesso](criterios-sucesso.md) e diga, para
      cada requisito, se ele está **atendido, parcial ou inviável**;
    - registre cada achado de qualidade com a **consequência para a análise**, não apenas a
      constatação ("a coluna X tem 30% de nulo" → "por isso a distribuição de X é calculada
      sobre a base com informação");
    - o que não puder ser resolvido com dado disponível vira **limitação declarada**, não
      um objetivo silenciosamente reduzido.

## Dados iniciais

Os dados são o arquivo público `202305-citibike-tripdata_1.csv` da Citi Bike (1.000.000 viagens × 13 colunas, ver [fonte de dados](fonte-dados.md)). A apuração desta página está no notebook `01-analise-exploratoria.ipynb`.

## Descrição dos dados

### Grão

Cada linha é um(a) **viagem** (`ride_id`).

A tabela é achatada: cada viagem traz embutidas três dimensões, a estação de origem (nome, id, coordenadas), a estação de destino (as mesmas quatro) e o tipo de bicicleta. O tipo de usuário (`member_casual`) é um atributo da viagem.

### Grupos de colunas

| Dimensão | Exemplos de colunas |
|:---|:---|
| Quando | `started_at`, `ended_at` |
| Onde | `start_station_name`, `start_station_id`, `start_lat`, `start_lng`, `end_station_name`, `end_station_id`, `end_lat`, `end_lng` |
| Quem e com quê | `member_casual`, `rideable_type` |
| Métricas | `metrica_a`, `metrica_b` |

### Cobertura frente aos critérios de sucesso

| Requisito | Situação |
|:---|:---|
| Tipos de uso e quando acontecem | **atendida**: carimbos de tempo e coordenadas de cada viagem |
| Onde a estação esvazia ou lota | **parcial**: falta a capacidade e a ocupação das docas (GBFS) |
| Lista de usuários casuais para a campanha | **inviável**: os dados públicos não identificam o usuário |

## Qualidade dos dados

### Valores sentinela

Muitos sistemas de origem não gravam nulo: a ausência de informação vira uma categoria de
texto ou um código negativo. Sem tratamento, essas sentinelas aparecem nas distribuições
como se fossem valores reais.

| Sentinela | Significado |
|:---|:---|
| vazio em `end_station_*` / `end_lat` | bicicleta não devolvida em doca (perdida, roubada ou fora do sistema) |
| vazio em `start_station_*` | origem não registrada |

As regras estão no notebook 02 (`references/regras-limpeza.json`). Não há sentinela em texto: a ausência vem como vazio, e só nas pontas da viagem.

### Achados que mudam a análise

Registre aqui o que foi descoberto na exploração e que **altera alguma decisão** adiante.

??? note "O que costuma aparecer nesta seção"
    - **coluna quase certa**: existem duas colunas parecidas e a informação útil está na
      menos óbvia;
    - **sujeira de formatação**: espaços de preenchimento, caixa inconsistente ou acentuação
      que fragmentam a mesma categoria em várias;
    - **preenchimento descontínuo**: a coluna deixa de ser alimentada em parte da série;
    - **ausência estrutural, não aleatória**: o campo falta justamente em um subconjunto
      (um canal, um período, um tipo de cliente) — descartar essas linhas enviesa o retrato;
    - **valores extremos legítimos**: outliers que são reais e não podem ser removidos de
      somas, mas distorcem médias.

1. **Não há comportamento pronto na base**, só carimbos de tempo e coordenadas. A análise depende de variáveis derivadas (duração, hora, fim de semana, distância).
2. **A duração tem cauda de até 50 dias**, mas é falha de devolução, não uso. Cortar acima de 3 h e usar log evita que poucos registros dominem o agrupamento.
3. **O período real é de 01 a 14/05/2023**, não o mês inteiro. Toda leitura de dia da semana tem só duas ocorrências de cada dia.

## Dimensões-chave

Use esta seção para detalhar uma dimensão que exigiu tratamento próprio — porque não existia
na origem, porque foi derivada, ou porque sustenta sozinha um critério de aceite.

**Tipo de uso** (o segmento do k-means). Não existe na origem: é atribuído a cada viagem pelo modelo, a partir de quando ela acontece (hora em seno/cosseno, fim de semana) e de quão longa é (log de duração e de distância). Foi derivado assim para valer em qualquer estação e ser reaplicável a viagens novas.

| Valor | Descrição | Regra de derivação |
|:---|:---|:---|
| `Uso A`–`Uso D` | curtas de dia útil (manhã, tarde, noite) e deslocamento longo da manhã | centróide do k-means mais próximo, em dia útil |
| `Uso F` | deslocamento longo do fim da tarde | dia útil, pico às 17h, ~3 km |
| `Uso E`, `Uso G`, `Uso H` | fim de semana: curta, à noite e passeio | `fim_de_semana` = 1 |

## Limitações

O que os dados **não** permitem responder, com o impacto em cada objetivo afetado.

- **Sem ocupação das docas** (afeta Redistribuição): o saldo de saídas e chegadas mostra a pressão sobre a estação, não o momento em que ela fica vazia. Depende do feed GBFS, já registrado nas pendências dos [critérios de sucesso](criterios-sucesso.md).
- **Sem identificação do usuário** (afeta Marketing): a resposta é em viagens e estações, não numa lista de pessoas.
- **Só duas semanas de maio** (afeta os três objetivos): não há sazonalidade, clima ou feriados.
