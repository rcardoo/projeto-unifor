# Critérios de sucesso

O sucesso do projeto é dado à completude dos objetivos de negócio definidos a seguir. Cada
objetivo está descrito no formato de história de usuário (**Como** / **Quero** / **Para** /
**Objetivo**), acompanhado dos respectivos critérios de aceite.

!!! tip "Como preencher esta página"
    A estrutura abaixo é um ponto de partida: replique o bloco de objetivo quantas vezes
    forem necessárias e substitua os textos em destaque pelos do seu projeto.

    Regras práticas:

    - um objetivo por necessidade de negócio, com **um solicitante identificável**;
    - de 2 a 4 critérios de aceite por objetivo, cada um **verificável** (dá para dizer
      "sim" ou "não" ao final);
    - a **entrega** aponta o artefato concreto (notebook, tabela, figura, relatório);
    - critérios que dependem de dado indisponível ficam desmarcados e vão para a seção de
      pendências, em vez de serem reescritos para caber no que existe.

## Visão geral

| # | Objetivo de negócio | Solicitante (papel) | Entrega principal | Situação |
|:-:|:---|:---|:---|:-:|
| 1 | Redistribuição de bicicletas | Operações / equipe de rebalanceamento | tipo de uso de cada viagem e saldo por estação e hora | ❌ 0 de 3 |
| 2 | Conversão de casuais em membros | Marketing / CRM | estações-alvo para a campanha de assinatura | ❌ 0 de 2 |
| 3 | Expansão da rede | Planejamento / Expansão | tipo de uso predominante por estação | ❌ 0 de 2 |

---

## 1. Redistribuição de bicicletas

???+ success "Redistribuição de bicicletas"
    **Como** Operações / equipe de rebalanceamento<br>
    **Quero** saber, por tipo de uso, em que estações e horários saem mais bicicletas do que chegam (e o contrário)<br>
    **Para** montar as rotas e os horários dos caminhões que levam bicicletas de estações cheias para vazias<br>
    **Objetivo** menos estações vazias ou lotadas nos picos

    **Critérios de aceite:**

    - [ ] Entre 3 e 8 tipos de uso, com silhouette >= 0,25 (crítico)
    - [ ] Cada tipo de uso descrito por hora, dia da semana, duração e distância (crítico)
    - [ ] Saldo de saídas menos chegadas por estação e faixa de hora, por tipo de uso (crítico)

    **Entrega:** notebooks/04-0-modelagem.ipynb · data/processed/ · notebooks/06-0-implantacao.ipynb

## 2. Conversão de casuais em membros

???+ success "Conversão de casuais em membros"
    **Como** Marketing / CRM<br>
    **Quero** encontrar as viagens de casuais que se comportam como as de membros e onde elas começam<br>
    **Para** dirigir a oferta de assinatura a quem já usa a bicicleta como um membro<br>
    **Objetivo** mais conversão de casual para membro com menos custo de campanha

    **Critérios de aceite:**

    - [ ] Percentual de viagens casuais em grupos dominados por membros, medido (crítico)
    - [ ] Lista das estações com mais casuais de perfil membro

    **Entrega:** notebooks/05-0-avaliacao.ipynb · notebooks/06-0-implantacao.ipynb

## 3. Expansão da rede

???+ success "Expansão da rede"
    **Como** Planejamento / Expansão<br>
    **Quero** saber que tipo de uso cada região da cidade gera<br>
    **Para** decidir onde abrir estações novas e de que tamanho<br>
    **Objetivo** estações novas com uso acima da mediana

    **Critérios de aceite:**

    - [ ] Mapa das estações colorido pelo tipo de uso predominante
    - [ ] Perfil de uso por estação (participação de cada grupo)

    **Entrega:** notebooks/06-0-implantacao.ipynb · docs/

---

## Consolidado dos critérios de aceite

| Objetivo | Critérios de aceite | Concluídos | Observação |
|:---|:-:|:-:|:---|
| 1. Redistribuição de bicicletas | 3 | 0 | — |
| 2. Conversão de casuais em membros | 2 | 0 | — |
| 3. Expansão da rede | 2 | 0 | — |
| **Total** | **7** | **0** | |

## Pendências de dados

Critérios em aberto que **não dependem de análise**, e sim de dado que não veio na origem.
Registre aqui para que a conversa com a área provedora tenha uma lista objetiva.

| # | Pendência | Destrava |
|:-:|:---|:---|
| 1 | Capacidade e ocupação das estações ao longo do dia (feed GBFS station_status), que não vem no arquivo de viagens | Medir estações vazias/cheias de fato (meta de negócio do Objetivo 1); hoje só o saldo de saídas e chegadas é medido |

!!! info "Fonte"
    Pergunta do projeto definida no Encontro 1 (Canvas do Problema v1.0, 07/12/2026)
