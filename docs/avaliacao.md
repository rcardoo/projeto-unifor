# Avaliação dos resultados

Enquanto a avaliação feita em [Modelagem dos dados](modelagem.md) é **técnica**, esta página
olha para o **projeto como um todo**: os resultados atendem aos objetivos de negócio, o
processo foi conduzido corretamente, e o que fazer em seguida.

!!! tip "Como preencher esta página"
    Esta é a fase em que o projeto é confrontado com o que prometeu. Preencha com os
    [critérios de sucesso](criterios-sucesso.md) abertos ao lado.

    Regras práticas:

    - avalie **critério a critério**, não em bloco: "o projeto foi bem" não é avaliação;
    - critério não atendido é registrado como **não atendido**, com a causa — reescrever o
      critério para caber no resultado é a forma mais comum de um projeto falhar em
      silêncio;
    - separe o que falhou por **limitação de dado** do que falhou por **decisão de
      condução** — as ações são diferentes;
    - a revisão de processo é sobre o **como**, e vale mesmo quando tudo deu certo;
    - termine com uma decisão explícita: implantar, iterar ou encerrar.

!!! success "Decisão formal: aprovado para implantação"
    8 de 8 critérios atendidos, **todos os críticos**.

## Confronto com os critérios de aceite

Cada critério de aceite comparado com o que foi efetivamente entregue.

| Objetivo | Critério de aceite | Situação | Evidência |
|:---|:---|:---|:---|
| 1 | Segmentos operáveis: 3 a 8 | atendido | `05-avaliacao` · obtido 8 |
| 1 | Menor segmento: ≥ 3% da base | atendido | `05-avaliacao` · obtido 8,9% |
| 2 | member_casual = member distingue os segmentos: razão ≥ 1,3 e p < 0,05 | atendido | `05-avaliacao` · obtido 1,52 (p ≈ 0) |
| 1 | Registro novo classificável: acurácia ≥ 85% | atendido | `05-avaliacao` · obtido 99,6% |
| 1 | Separação dos grupos: silhueta ≥ 0,25 | atendido | `05-avaliacao` · obtido 0,274 |
| 1 | Cobertura da base: 100% com segmento | atendido | `05-avaliacao` · obtido 100,0% |
| 3 | Maior segmento: ≤ 50% da base | atendido | `05-avaliacao` · obtido 16,5% |
| 1 | Segmentos estáveis: ARI ≥ 0,80 em 5 reamostragens | atendido | `05-avaliacao` · obtido 0,923 |

Leitura consolidada: **8 de 8 critérios** do notebook 05 atendidos; os críticos, todos. Para o negócio, o modelo pode seguir para a implantação.

### O modelo avaliado

O modelo avaliado é o **k-means**, `init k-means++`, com **8 segmentos** e silhueta **0,274** — o vencedor da [varredura do 04-0](modelagem.md#a-escolha-do-modelo). A avaliação lê os segmentos de `data/processed/segmentos.csv` e o resumo de `models/selecionado.json`, sem reajustar nada.

### Os critérios do notebook

Os critérios foram declarados no formulário de avaliação **antes** de o resultado ser lido. Os **críticos** traduzem o uso do modelo pelo negócio: se algum falhar, o modelo não vai para implantação. Os **não críticos** são qualidade técnica: se falharem, o modelo pode seguir, com ressalva.

| Critério | Meta | Obtido | Atende | Crítico |
|:---|:---|:---|:-:|:-:|
| Segmentos operáveis | 3 a 8 | 8 | ✅ | sim |
| Menor segmento | ≥ 3% da base | 8,9% | ✅ | sim |
| member_casual = member distingue os segmentos | razão ≥ 1,3 e p < 0,05 | 1,52 (p ≈ 0) | ✅ | sim |
| Registro novo classificável | acurácia ≥ 85% | 99,6% | ✅ | sim |
| Separação dos grupos | silhueta ≥ 0,25 | 0,274 | ✅ | sim |
| Cobertura da base | 100% com segmento | 100,0% | ✅ | não |
| Maior segmento | ≤ 50% da base | 16,5% | ✅ | não |
| Segmentos estáveis | ARI ≥ 0,80 em 5 reamostragens | 0,923 | ✅ | sim |

- **Valor.** Um teste (Kruskal-Wallis para uma coluna numérica, qui-quadrado para uma categoria) verifica se os segmentos diferem, e a razão entre o maior e o menor mede se a diferença é grande o bastante para importar.
- **Registro novo classificável.** Uma random forest aprende a atribuir o segmento a partir das mesmas variáveis, em validação cruzada estratificada. A acurácia estima quantos registros novos seriam classificados corretamente — e viabiliza usar o modelo no dia a dia mesmo quando o algoritmo vencedor não classifica registros novos sozinho.

### Quanto vale cada segmento

| Segmento | Registros | % da base | % member_casual = member | start_lat (mediana) | start_lng (mediana) | rideable_type (mais frequente) | duracao_min (mediana) | member_casual (mais frequente) | hora (mediana) | fim_de_semana (mediana) | distancia_km (mediana) |
|:---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **Uso A** | 120.054 | 12,1% | 91,5% | 40,74 | -73,98 | classic_bike (63%) | 5,38 | member (92%) | 8 | 0 | 0,90 |
| **Uso B** | 164.466 | 16,5% | 86,1% | 40,74 | -73,98 | classic_bike (58%) | 6,66 | member (86%) | 15 | 0 | 0,93 |
| **Uso C** | 150.552 | 15,1% | 85,6% | 40,74 | -73,98 | classic_bike (62%) | 6,44 | member (86%) | 19 | 0 | 0,94 |
| **Uso D** | 110.796 | 11,1% | 81,5% | 40,74 | -73,98 | classic_bike (52%) | 16,81 | member (81%) | 9 | 0 | 2,79 |
| **Uso E** | 98.764 | 9,9% | 79,1% | 40,74 | -73,98 | classic_bike (67%) | 7,05 | member (79%) | 12 | 1 | 0,95 |
| **Uso F** | 160.869 | 16,2% | 77,9% | 40,74 | -73,98 | classic_bike (51%) | 18,99 | member (78%) | 17 | 0 | 2,93 |
| **Uso G** | 88.701 | 8,9% | 74,5% | 40,74 | -73,98 | classic_bike (63%) | 9,45 | member (74%) | 18 | 1 | 1,17 |
| **Uso H** | 100.169 | 10,1% | 60,3% | 40,74 | -73,98 | classic_bike (58%) | 24,59 | member (60%) | 14 | 1 | 3,28 |

![O valor e a participação de cada segmento](imagens/avaliacao/segmentos.png)

### Impacto operacional

| Indicador operacional | Valor |
|:---|:---|
| Planos de ação a manter | 8 (um por segmento) |
| Registros da base com segmento | 100,0% |
| Registros novos classificados corretamente | 99,6% |
| Maior segmento (concentração da carga) | 16,5% da base |
| Re-treino recomendado | semestral ou a cada 10% de registros novos |

### Decisão formal

| Item | Resultado |
|:---|:---|
| Critérios críticos que falharam | **nenhum** |
| Ressalvas (não críticos) | **nenhuma** |
| Decisão | **Aprovado para implantação** |

A regra de aprovação foi declarada antes de ler o resultado: nenhum critério crítico pode falhar.

### Critérios não atendidos

| Critério | Causa | Natureza |
|:---|:---|:---|
| — | todos os critérios do notebook 05 foram atendidos | — |

O que destravaria: nada a destravar — todos os critérios do notebook 05 foram atendidos.

## Revisão do processo

Retrospectiva da condução, independente do resultado.

- **O que funcionou** — declarar os critérios antes de ler o resultado. Foi isso que barrou a primeira iteração e evitou implantar segmentos instáveis.
- **O que atrasou** — a modelagem com 1 milhão de viagens: a primeira tentativa (mini batch k-means) precisou de nova iteração, e o dicionário com o `ride_id` listado travou a tela de modelagem até ser corrigido.
- **O que foi esquecido** — o feed de capacidade das docas (GBFS) não foi juntado. Sem ele, o saldo de bicicletas indica a pressão sobre a estação, mas não quando ela fica vazia. Fica como ação nos próximos passos.

??? note "Perguntas que ajudam nesta revisão"
    - alguma conclusão está apoiada em dado que não foi conferido?
    - as decisões metodológicas relevantes ficaram registradas, ou só existem na cabeça de
      quem executou?
    - alguém que não participou consegue reproduzir os resultados a partir do repositório?
    - o tratamento de dados pessoais e sigilosos foi adequado em todas as etapas?

### Análise das fases

| Fase | Notebook | O que entregou | Situação |
|:---|:---|:---|:---|
| 1 · Entendimento do negócio | — | Canvas e critérios de sucesso | ✅ |
| 2 · Entendimento dos dados | 00 · 01 | dicionário (13 colunas), exploração | ✅ |
| 3 · Preparação | 02 · 03 | base tratada · base preparada (994.371 × 5 no modelo) | ✅ |
| 4 · Modelagem | 04-0 · 04-2 | 1 algoritmos comparados · vencedor: k-means com 8 segmentos | ⚠️ ver lacuna 2 |
| 5 · Avaliação | 05 | esta página | — |

### Lacunas e erros identificados

As lacunas vêm do formulário de avaliação e entram também no notebook 05.

| # | Lacuna | Onde | Efeito | Correção |
|:-:|:---|:---|:---|:---|
| 1 | Sem capacidade/ocupação das estações | ingestão (2.1) | a meta de estações vazias/cheias não pode ser medida; só o saldo saídas − chegadas | ingerir o feed GBFS station_status/station_information no mesmo período |
| 2 | 1ª iteração: mini batch k-means (6 usos) instável, ARI 0,548 | 04-0 | reprovou o critério crítico de estabilidade (≥ 0,80) e barrou a implantação; os segmentos dependiam da amostra | 2ª iteração só com k-means completo e k de 4 a 8: em teste de reamostragem o k-means teve ARI 0,92 a 0,98 para k ≥ 4, e k = 3 também era instável (0,61). Critérios mantidos |

### Sumário das descobertas

- A base foi dividida em **8 segmentos** pelo k-means; o menor tem 8,9% dos registros.
- A fatia de `member_casual` = member vai de **60,3%** a **91,5%** (1,52×) entre os segmentos.
- As variáveis que mais separam os segmentos são **fim_de_semana, hora_cos, hora_sin**.
- Um registro novo é atribuído ao segmento certo em **99,6%** dos casos.
- A separação geométrica é adequada (silhueta 0,274).

![O que mais diferencia os segmentos](imagens/avaliacao/importancia.png)

### Limitações do modelo

- A base cobre só 01 a 14/05/2023 (primavera, duas semanas): o padrão de verão, inverno e férias precisa ser confirmado com outros meses.
- O modelo descreve viagens, não pessoas: sem identificador de usuário, "casual com comportamento de membro" é uma viagem, não um cliente a contatar diretamente; a campanha é dirigida por estação e horário.
- O saldo de saídas e chegadas mostra pressão sobre a estação, mas não a ocupação real: sem a capacidade das docas não dá para dizer quando ela fica vazia ou cheia.
- A distância é em linha reta entre as estações, não o trajeto percorrido; idas e voltas têm distância zero.
- Os segmentos refletem as escolhas de pré-processamento do 03 (hora cíclica, log de duração e distância, padronização); com outra escala, eles podem mudar.

## Próximas etapas

Decisão sobre o destino do projeto, com base nas duas seções anteriores.

!!! info "Decisão"
    - [x] **Implantar** — seguir para [Implementação](implementacao.md)
    - [ ] **Iterar** — voltar a uma fase anterior; indique qual e por quê
    - [ ] **Encerrar** — registrar o aprendizado e não prosseguir

| Ação | Responsável | Prazo |
|:---|:---|:---|
| Expor o classificador para atribuir registros novos, publicar um plano de ação por segmento e agendar o re-treino | Pablo Magalhães Holanda (aplicação e entrega) · Dalton Linconl Saraiva Damasceno Lima (re-treino) | aplicação e plano por segmento: 07/12/2026 (feito) · re-treino: semestral, o próximo em 06/2027 |

### A regra da próxima ação

A próxima ação sai de uma regra declarada antes de olhar o resultado:

| Situação | Próxima ação |
|:---|:---|
| Nenhum critério crítico falha | **Implantação**, com as ressalvas registradas |
| Algum critério crítico falha, mas a maioria dos critérios é atendida | **Iterar mais**: voltar às fases 3 e 4 com as correções das lacunas |
| A maioria dos critérios falha | **Novo projeto**: revisar a pergunta de negócio ou os dados |

!!! abstract "Próxima ação: implantação"
    **Justificativa:** 8 de 8 critérios atendidos; críticos com falha: nenhum.

    **Para a implantação:** expor o classificador para atribuir registros novos, publicar um plano de ação por segmento e agendar o re-treino — ver [Implementação](implementacao.md).

## Reprodução

```bash
uv run invoke notebooks     # executa a cadeia; a fase 5 é o notebook 05-avaliacao
```

No BEDA: tela **Avaliação**, botão “Rodar a avaliação”. O registro fica em `reports/05-avaliacao.json`; as escolhas, em `references/avaliacao.json`.
