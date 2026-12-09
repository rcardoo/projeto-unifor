# Tipos de uso da Citi Bike — maio de 2023

## Introdução

A Citi Bike registra cada viagem, mas trata todas como iguais. Este projeto descobre que tipos de uso da bicicleta existem e onde e quando cada um acontece, para orientar a redistribuição das bicicletas, a campanha de assinatura e a escolha de novas estações.

## Dados do projeto

1 milhão de viagens da Citi Bike entre 01 e 14/05/2023 (arquivo público `202305-citibike-tripdata_1.csv`, 13 colunas). Ver [fonte de dados](fonte-dados.md).

### Levantamento inicial

!!! info "Tipo do projeto"
    - [x] Análise exploratória
    - [ ] Modelo preditivo
    - [ ] Modelo de classificação
    - [x] Modelo de agrupamento
    - [ ] Detecção de anomalias

### Nível de acesso

!!! warning "Confidencialidade"
    - [x] Público
    - [ ] Interno (toda a organização)
    - [ ] Restrito (apenas a área requisitante)

### Objetivos de negócio

!!! quote ""
    Redistribuição: saber onde e quando faltam ou sobram bicicletas. Marketing: achar os casuais que já usam como membros. Expansão: saber que tipo de região gera que tipo de uso.

## Sobre o projeto

### Histórico do documento

| Data       | Versão | Descrição                   | Autor         |
| :--------- | :----- | :-------------------------- | :------------ |
| 07/12/2026 | 1.0    | Versão inicial do documento | Equipe Mobilidade |

### Dados do solicitante

``` mermaid
flowchart TD
    id1[Área de negócio] --o id2[Setor requisitante]
```

| Área | Papel |
| :--- | :---- |
| Operações / Rebalanceamento (Citi Bike) | recebe o saldo de bicicletas por estação e horário |
| Marketing / CRM (Citi Bike) | recebe as estações-alvo da campanha de assinatura |
| Planejamento / Expansão (Citi Bike) | recebe o mapa de uso por região |

Projeto acadêmico com dados públicos: as áreas acima são os destinatários das respostas, sem um solicitante nomeado.

### Dados da equipe técnica

| Nome | Matrícula | Papel no projeto | E-mail |
| :--- | :-------- | :--------------- | :----- |
| José Ricardo Teixera Lages Sampaio | 2651200 | Exploração e tratamento dos dados | josericardo.barras18@gmail.com |
| Gustavo de Oliveira Rocha | 2650874 | Exploração e tratamento dos dados | não informado |
| Dalton Linconl Saraiva Damasceno Lima | 2650529 | Treinamento e avaliação do modelo | daltonlinconl19@hotmail.com |
| Pablo Magalhães Holanda | 2650484 | Implementação | pablomagalhes@gmail.com |
