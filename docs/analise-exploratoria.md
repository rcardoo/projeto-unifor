# Análise exploratória

Esta página resume **o desenho** da análise exploratória: quais notebooks existem, o
que cada um responde e o que a exploração encontrou. As figuras ficam em
`docs/imagens/eda/` e as tabelas que as originaram em `docs/tabelas/`.

## Mapa dos notebooks

| Notebook | Fase | Recorte | Saída principal |
|:---|:-:|:---|:---|
| `00-dicionario-dados` | 2.2 | camada bruta, 1.000.000 × 13 | Dicionário com o tipo de cada coluna e as escalas ordinais |
| `01-analise-exploratoria` | 2.3 | camada bruta, 13 colunas do dicionário | 16 figuras, 6 tabelas, 11 insights e a base de colunas selecionadas |

Um notebook por **fase do CRISP-DM**. É o que permite rastrear cada entrega até o
critério de aceite que ela atende — ver [critérios de sucesso](criterios-sucesso.md).

## Desenho da EDA

O fluxo é o das oito etapas, aplicado sobre a **camada bruta** (`data/raw/202305-citibike-tripdata_1.csv`) — antes
dos ajustes, justamente porque é a exploração que descobre o que precisa ser ajustado.
As colunas e os tipos vêm do dicionário de dados: o notebook 01 faz os gráficos de todas
as colunas de cada tipo. Ficam fora dos gráficos: `ride_id` (identificador), `start_station_name` (identificador), `start_station_id` (identificador), `end_station_name` (identificador), `end_station_id` (identificador), `member_casual` (reservada).

| Etapa | O que o notebook 01 faz | O que responde |
|:---|:---|:---|
| **1ª** Distribuição dos atributos | `info`, contagem por tipo do dicionário, cardinalidade das categóricas e estatísticas descritivas | Que natureza de dado existe? |
| **2ª** Univariada | Barras (nominais e ordinais, na ordem da escala), mínimo e máximo, histograma e caixa (numéricas) e linha do tempo (temporais) — `rideable_type`, `start_lat`, `start_lng`, `end_lat`, `end_lng`, `started_at`, `ended_at` | Como cada variável se distribui? |
| **3ª** Bivariada | Cada nominal (`rideable_type`) cruzada com as numéricas (média por categoria), com o tempo e com as ordinais (contingência) | A variação de uma acompanha a de outra? |
| **4ª** Multivariada | Análise de correspondência entre cada par de `rideable_type`, desenhada quando duas dimensões explicam pelo menos 80% da inércia | Que estrutura aparece quando se olham várias juntas? |
| **5ª** Valores ausentes | Células preenchidas por coluna, na base bruta com as 13 colunas | Onde falta dado, e quanto? |
| **6ª** Discrepantes | Limites de Tukey (1,5 × IQR) para `start_lat`, `start_lng`, `end_lat`, `end_lng` | Há valor fora do esperado? |
| **7ª** Correlação | Correlograma de Pearson entre as numéricas; pares com \|r\| ≥ 0,8 apontados como redundantes | Onde há redundância? |
| **8ª** Seleção de características | As 13 colunas do dicionário seguem para o 02, em `data/processed/202305-citibike-tripdata_1_colunas_selecionadas.csv` | O que entra nos ajustes? |

![](imagens/eda-steps.png)

### O que cada etapa mostrou

=== "1ª · Distribuição"
    ![](imagens/eda/panorama-atributos.png)

=== "2ª · Univariada"
    ![](imagens/eda/univariada-continua-end_lng.png)

=== "3ª · Bivariada"
    ![](imagens/eda/bivariada-nominal-continua-rideable_type-x-end_lat.png)

=== "5ª · Ausentes"
    ![](imagens/eda/valores-ausentes.png)

=== "6ª · Discrepantes"
    ![](imagens/eda/univariada-continua-start_lat.png)

=== "7ª · Correlação"
    ![](imagens/eda/correlacao.png)

**O que cada etapa mostrou e o que decide:**

- **Panorama:** 13 colunas, nenhuma de comportamento pronta (só carimbos de tempo, estações e coordenadas). Decide: o tipo de uso tem de ser derivado na limpeza.
- **Univariada:** as coordenadas se concentram em Manhattan, com cauda real para Brooklyn, Queens, Bronx e Jersey City. Decide: não cortar por coordenada.
- **Bivariada:** a bicicleta elétrica e a clássica ocupam as mesmas regiões. Decide: `rideable_type` não descreve onde nem como se usa, e ficou fora do modelo.
- **Ausentes:** só as pontas finais (0,39%) e as de origem (0,01%) faltam. Decide: remover essas viagens, porque sem as duas pontas não há distância nem saldo por estação.
- **Discrepantes:** os "atípicos" de latitude são estações reais. Decide: manter. Na duração, cortar só o que é falha (< 1 min e > 3 h).
- **Correlação:** origem e destino têm correlação de 0,80 a 0,89 (as viagens são locais). Decide: as coordenadas ficam fora do agrupamento e voltam só para mapear os grupos.

### Escolhas metodológicas

Cada item declara **a decisão** e **o motivo** — o motivo é o que evita que a decisão seja
revertida por engano depois.

??? note "Decisões que costumam entrar aqui"
    - **percentual × volume** ao comparar grupos de tamanhos muito diferentes: valor
      absoluto mede tamanho, não comportamento;
    - **como tratar a ausência**: calcular sobre a base com informação e reportar o
      percentual ausente, em vez de descartar linhas ou tratar a sentinela como categoria;
    - **associação em vez de contagem cruzada**: a tabela de contingência bruta é dominada
      pelas categorias grandes;
    - **média × mediana** quando existe cauda longa legítima;
    - **amostragem** em cálculos de custo quadrático, quando a leitura comparativa não muda.

- **A exploração roda sobre a camada bruta, antes dos ajustes** — porque é ela que
  descobre o que precisa ser ajustado; ajustar antes esconderia o problema.
- **Discrepante pela régua de Tukey (1,5 × IQR), sem remoção automática** — porque
  atípico não é erro: remover é decisão de negócio, registrada nas regras de limpeza.
- **Correspondência só quando duas dimensões explicam 80% da inércia** — porque
  abaixo disso o plano distorce as distâncias e o agrupamento das categorias engana.
- **Até 10 categorias por gráfico, as mais frequentes** — porque as categorias raras
  ilegíveis escondem as que pesam; o total de categorias aparece no título.
- **A estação fica fora do agrupamento**, porque o tipo de uso precisa valer para qualquer estação, inclusive uma que ainda não existe (objetivo de expansão). O "onde" é lido depois, cruzando o segmento com as estações.
- **Hora em seno e cosseno**, porque 23h e 0h são vizinhas. Como número de 0 a 23, a hora poria as duas no extremo oposto.
- **Log de duração e distância**, porque a cauda longa (passeios de horas) dominaria a distância euclidiana do agrupamento.
- **`member_casual` reservado**, porque é o rótulo que o Marketing quer explicar. Se entrasse, o agrupamento só o reproduziria.

## Coleção de insights

O notebook 01 registra **11 insights** em `docs/tabelas/insights.csv`. A coluna **Na cadeia atual** diz o que aconteceu com cada um na preparação e na modelagem.

| # | Insight | Na cadeia atual |
|:-:|:---|:---|
| 1 | O período real é 01 a 14/05/2023 (duas semanas completas): 1 milhão de viagens; 120 viagens começam entre 18/03 e 30/04 e são devoluções atrasadas ou registros antigos. Consequência: a limpeza mantém só viagens iniciadas em maio e a análise é de dias úteis × fim de semana dessas duas semanas. | **Na cadeia:** o 02 filtra `started_at` ≥ 01/05/2023. As análises de hora e dia usam só as duas semanas de maio. |
| 2 | Nenhum ride_id duplicado: cada linha é de fato uma viagem, a entidade de análise do Canvas. | **Na cadeia:** `ride_id` foi confirmado como chave da viagem, a unidade de análise; ele fica fora do modelo como identificador. |
| 3 | 0,39% das viagens não têm estação final (3.877) e 3.866 não têm nem coordenada final: são bicicletas perdidas, roubadas ou devolvidas fora do sistema. Sem destino não há distância nem saldo por estação. Consequência: remover essas linhas na limpeza (perda desprezível). | **Na cadeia:** removidas no 02 (regra "Remover viagens sem origem ou sem destino"). |
| 4 | 148 viagens (0,01%) não têm estação nem coordenada de origem. Consequência: remover. | **Na cadeia:** removidas no 02, na mesma regra das pontas ausentes. |
| 5 | A base bruta não tem nenhuma variável de comportamento pronta: só carimbos de tempo e coordenadas. O tipo de uso está em variáveis derivadas. Consequência: a limpeza cria duração (min), hora de início, dia da semana, fim de semana, distância em linha reta (km), velocidade média e ida e volta à mesma estação. | **Na cadeia:** o 02 cria duração, hora, dia, fim de semana, distância, velocidade e ida e volta. O 03 leva ao modelo só fim de semana, hora (seno/cosseno) e log de duração e distância. |
| 6 | Duração: mediana de 10 min, 95% abaixo de 41 min, mas cauda até 50 dias (1.242 viagens acima de 24 h, 3.345 acima de 3 h). Consequência: remover viagens com mais de 3 h (falha de devolução) e com menos de 1 min (retirada desistida); usar log da duração no modelo por causa da assimetria. | **Na cadeia:** o 02 remove < 1 min e > 3 h, e o modelo usa `log_duracao`. |
| 7 | Distância em linha reta: mediana de 1,4 km, 99% abaixo de 8,2 km; 3,4% das viagens começam e terminam na mesma estação (distância 0). Essas idas e voltas são um padrão de passeio, não erro. Consequência: manter, com uma marca ida_e_volta, e usar log(1+km). | **Na cadeia:** mantidas; o modelo usa `log_distancia`, e a marca de ida e volta serviu à leitura dos passeios (uso H), mas não entrou no modelo. |
| 8 | start_lat × end_lat têm correlação 0,89 e start_lng × end_lng 0,80: as viagens são locais, quase sempre no mesmo bairro. As coordenadas descrevem onde, não como se usa. Consequência: coordenadas ficam fora do agrupamento e voltam só para mapear os grupos por estação. | **Na cadeia:** as coordenadas foram removidas no 03 e voltam no mapa de uso por estação (`docs/imagens/negocio/mapa-uso-por-estacao.png`). |
| 9 | Os 'atípicos' de latitude/longitude (cerca de 2%) são estações reais do Bronx, alto Manhattan e Jersey City, não erros. Consequência: não cortar por coordenada. | **Na cadeia:** nenhum corte por coordenada. |
| 10 | 80% das viagens são de membros e 20% de casuais. Casuais pedalam mais tempo (mediana 16 min contra 9) e mais no fim de semana (43% contra 26%). Isso indica que hora, dia e duração separam usos, mas o rótulo fica reservado: entra só para interpretar os grupos. | **Na cadeia:** `member_casual` ficou reservado. Depois do agrupamento, a fatia de membros vai de 60,3% (passeio de fim de semana) a 91,5% (curta da manhã). |
| 11 | Bicicleta elétrica é 41% das viagens e a proporção de casuais quase não muda entre clássica e elétrica (18% contra 21%). Consequência: rideable_type entra no modelo como um traço do uso (0/1), não como proxy do tipo de usuário. | **Na cadeia:** revisto: `rideable_type` foi removido no 03, porque a escolha da elétrica depende da bicicleta disponível na doca, não do tipo de uso, e não separou regiões. |

## Reprodução

```bash
# comando que executa os notebooks na ordem
uv run invoke notebooks
```

Os notebooks são versionados **sem saída** (`nbstripout` no `pre-commit`). Por isso
toda figura e toda tabela relevante é persistida em disco: as do notebook 01 em
`docs/imagens/eda/` e `docs/tabelas/`. As versões executadas, com saída, ficam em
`reports/notebooks/` depois de `uv run invoke notebooks`.

## Dados por trás de cada gráfico

Boa prática: exportar a tabela-fonte de cada figura no mesmo momento em que a figura é
gravada, de modo que o dado não tenha como divergir do gráfico.

O notebook 01 grava cada figura com a função `salvar` e a tabela que a originou com
`salvar_tabela`, as duas na célula de importações: CSV com separador `;`, decimal `.` e
codificação UTF-8.

| Destino | Conteúdo | Quem grava |
|:---|:---|:---|
| `docs/imagens/eda/*.png` | 16 figuras: 1 panorama, 7 univariadas, 6 bivariadas, 1 de ausentes, 1 de correlação | notebook 01 |
| `docs/tabelas/*.csv` | Medidas das numéricas (média, desvio, assimetria, curtose); Inércia da correspondência, por par; Valores ausentes por característica; Valores discrepantes (método IQR); Pares de numéricas redundantes; Coleção de insights | notebook 01 |
| `data/processed/202305-citibike-tripdata_1_colunas_selecionadas.csv` | As colunas que seguem para os ajustes | notebook 01 |
| `data/processed/dicionario.csv` e `escala.csv` | O dicionário e as escalas ordinais que o 01 lê | notebook 00 |
