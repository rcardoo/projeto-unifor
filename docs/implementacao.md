# Implementação

Um resultado só é útil quando quem decide consegue acessá-lo. Esta página descreve **como a
entrega chega ao usuário**, como ela é mantida em funcionamento e como o projeto é encerrado.

!!! tip "Como preencher esta página"
    A complexidade desta fase varia muito: pode ser um relatório recorrente, um painel, um
    arquivo publicado em rede ou um serviço em produção. Descreva o que se aplica ao seu
    caso e remova o resto.

    Regras práticas:

    - defina o **consumidor** da entrega antes do meio: quem abre, com que frequência e para
      decidir o quê;
    - descreva como a entrega é **atualizada** — entrega que só existe porque alguém rodou o
      notebook uma vez não está implantada;
    - modelo em produção **degrada**: sem plano de monitoramento, a fase de implantação está
      incompleta;
    - registre o que acontece **quando falha** — quem é avisado e qual é o comportamento
      esperado enquanto não há dado novo;
    - encerre com o relatório final e a retrospectiva, senão o aprendizado fica só no
      repositório.

!!! warning "Aprovado pela fase 5"
    A [avaliação](avaliacao.md) **aprovou** o modelo para implantação. A aplicação já serve o modelo vencedor. A entrada em produção segue o plano abaixo e depende de 2 pré-requisitos: cada segmento ter uma ação e uma métrica de negócio definidas com a área de negócio; o corte de fronteira estar calibrado contra o volume que a equipe consegue revisar.

## Classificação de registros novos

O notebook 06 atribui um segmento a um registro novo em três passos:

1. **modelo:** lê o vencedor do 04-0 a partir de `models/selecionado.json`;
2. **entrada:** o registro novo, em unidades de negócio, passa pelo mesmo pré-processamento do 03;
3. **saída:** o segmento do registro, com o perfil desse segmento na base.

O 03 grava a base transformada, mas não o pré-processador. O 06 o refaz com as mesmas regras, ajustado na mesma base tratada, e **confere que o resultado bate com a saída do 03** — 5 colunas, idênticas. Também confere que o código da aplicação (`src/deployment/segmentacao.py`) leva a base ao mesmo espaço do modelo (confere) e que a atribuição pelo predict do modelo reproduz `segmentos.csv`: **100,0% de concordância**.

O registro novo pode vir incompleto. O que não foi informado é emprestado do **registro mais parecido da base**: o que tem as mesmas categorias informadas e os números mais próximos. Os exemplos do notebook:

| Exemplo | `fim_de_semana` | `hora_cos` | `hora_sin` | `log_distancia` | `log_duracao` | Segmento | Razão de fronteira |
|:---|--:|--:|--:|--:|--:|:---|--:|
| típico do Uso A | 0 | -0,67 | 0,74 | 0,63 | 1,61 | **Uso A** | 0,071 |
| típico do Uso B | 0 | -0,66 | -0,75 | 0,64 | 1,86 | **Uso B** | 0,069 |
| típico do Uso C | 0 | 0,55 | -0,83 | 0,65 | 1,81 | **Uso C** | 0,103 |
| típico do Uso D | 0 | -0,87 | 0,50 | 1,39 | 2,90 | **Uso D** | 0,123 |
| típico do Uso E | 1 | -0,99 | -0,11 | 0,64 | 1,91 | **Uso E** | 0,140 |
| típico do Uso F | 0 | 0,05 | -1,00 | 1,41 | 3,02 | **Uso F** | 0,104 |
| típico do Uso G | 1 | 0,50 | -0,87 | 0,77 | 2,21 | **Uso G** | 0,170 |
| típico do Uso H | 1 | -0,75 | -0,66 | 1,47 | 3,27 | **Uso H** | 0,198 |

## A aplicação

```bash
uv run invoke app
```

Sobe em `http://localhost:8501` e roda **inteiramente local**: nenhuma chamada de rede, nenhum serviço externo. Lê os arquivos que os notebooks gravam em `models/` e `reports/`.

| Módulo | Responsabilidade |
|:---|:---|
| `src/deployment/segmentacao.py` | Lê os artefatos, valida, completa, transforma e classifica. Sem Streamlit — serve também a script e a rotina de carga |
| `src/deployment/app.py` | A interface. Só apresenta o que `segmentacao.py` devolve |

As quatro abas seguem o caminho de quem usa:

1. **Resultado do modelo** — os segmentos, o perfil de cada um e a decisão do 05;
2. **Classificar um registro** — o usuário informa o que souber e o restante vem do registro mais parecido da base; devolve o segmento, o perfil dele e a razão de fronteira;
3. **Classificação em lote** — CSV entra, lista classificada sai, com o motivo de cada linha rejeitada e o desvio (PSI) de cada atributo contra a linha de base;
4. **Procedência** — os arquivos lidos, quando foram gravados e as conferências do 06.

### O artefato

A aplicação lê o que os notebooks gravam; o 06 grava o que é dela.

| Arquivo | Notebook | Papel |
|:---|:-:|:---|
| `models/implantacao.json` | 06 | colunas, escalas, centros, nomes e perfil dos segmentos: tudo o que é do projeto |
| `models/preprocessador.joblib` | 06 | o pré-processador do 03, ajustado (conferido contra a saída do 03) |
| `models/referencia.csv` | 06 | a base tratada, que completa um registro informado pela metade |
| `models/linha_de_base.json` | 06 | a distribuição de cada atributo e a composição dos segmentos, para o monitoramento |
| `models/model_k_means.joblib` | 04-0 | o modelo vencedor, ajustado |
| `models/selecionado.json` | 04-0 | nome, parâmetros, número de segmentos e silhueta do vencedor |
| `reports/05-avaliacao.json` | 05 | a decisão formal e os critérios, mostrados na aplicação |
| `reports/06-implantacao.json` | 06 | as conferências, mostradas na aba *Procedência* |

!!! success "Conferido no notebook 06"
    A cada execução, o 06 confere que o pré-processamento reconstruído é idêntico à saída do 03 (sim), que o código da aplicação reproduz o espaço do modelo (sim) e quanto a atribuição concorda com `segmentos.csv` (100,0%). A aba *Procedência* da aplicação mostra as três. Se o 06 regravar os artefatos, a aplicação relê tudo sozinha.

### O grau de confiança

A **razão de fronteira** é a distância ao centro do segmento atribuído dividida pela distância ao segundo mais próximo. Perto de 1, o registro está entre dois segmentos. A aplicação a calcula para cada registro e marca para revisão (coluna `revisar`) os que passam do corte. Na base:

| Segmento | Registros | Razão mediana | Razão acima de 0,90 |
|:---|--:|--:|--:|
| **Uso A** | 120.054 | 0,485 | 8,3% |
| **Uso B** | 164.466 | 0,640 | 13,4% |
| **Uso C** | 150.552 | 0,597 | 11,6% |
| **Uso D** | 110.796 | 0,571 | 10,7% |
| **Uso E** | 98.764 | 0,608 | 10,9% |
| **Uso F** | 160.869 | 0,565 | 10,1% |
| **Uso G** | 88.701 | 0,646 | 11,5% |
| **Uso H** | 100.169 | 0,620 | 10,8% |
| **Base** | **994.371** | **0,592** | **11,0%** |

![Razão de fronteira por segmento](imagens/implantacao/fronteira.png)

Leitura: na base, **11,0%** dos registros (109.323) têm razão acima de 0,90 — é o volume que iria para revisão humana com este corte. O **Uso A** é o mais coeso (razão mediana 0,485); no **Uso B**, 13,4% dos registros estão perto da fronteira com outro segmento.

!!! note "Corte a calibrar"
    O corte decide quando a ação automática dispara. Ele precisa ser calibrado contra o volume que a equipe consegue revisar à mão — o valor do formulário de implantação é a referência de partida. Calibrar o corte é parte do plano abaixo.

## Plano de implantação

**A forma da entrega.** Uma aplicação Streamlit local (`uv run invoke app`) que classifica registros novos com o modelo aprovado na fase 5. Foi escolhida porque roda sem servidor nem serviço externo e lê direto os arquivos que os notebooks gravam: o que o notebook confere é o que a aplicação usa.

| Entrega | Consumidor | Meio | Frequência |
|:---|:---|:---|:---|
| Segmento de um registro novo | Operações / rebalanceamento | aplicação, aba *Classificar um registro* | sob demanda |
| Base classificada em lote | Operações (rotas dos caminhões), Marketing/CRM (estações-alvo) e Expansão (mapa de uso) | aplicação, aba *Classificação em lote* (CSV) | a cada carga |
| Lista de registros de fronteira para revisão | Analista de dados da operação | coluna `revisar` do lote classificado | a cada carga |
| Monitoramento de desvio (PSI) | Analista de dados da operação | aba *Classificação em lote* e notebook 06 | mensal |
| Relatório final | Diretorias de Operações, Marketing e Expansão | `reports/relatorio-final.md` | por versão |

```mermaid
flowchart LR
    A["base nova<br/>data/raw/"] --> B["notebooks 02 e 03<br/>a mesma receita"]
    B --> C["notebook 06<br/>artefatos em models/"]
    C --> D["aplicação<br/>uv run invoke app"]
    D --> E["consumidor<br/>Analista de dados da operação<br/>Diretorias de Operações, Marketing e Expansão<br/>Operações (rotas dos caminhões), Marketing/CRM (estações-alvo) e Expansão (mapa de uso)"]
```

**Atualização.** Execução manual: a cada base nova, rodar os notebooks 02 a 06 (`uv run invoke notebooks`). A aplicação relê os artefatos sozinha quando o 06 os regrava. Os artefatos ficam em `models/`.

### As janelas de entrada

A entrada em produção é em janelas, e nenhuma delas começa com a operação mudando de comportamento.

| Janela | Período | Escopo | Critério de aceite | Plano de retorno |
|:---|:---|:---|:---|:---|
| **1 · Sombra** | D+0 a D+30 | Todos os registros classificados; **nenhuma ação muda** | 100% dos registros classificados · corte de fronteira calibrado · zero rejeições sem motivo | Nada a desfazer: nenhuma ação foi tomada |
| **2 · Piloto dirigido** | D+31 a D+90 | Rebalanceamento dirigido pelos usos de deslocamento (manhã e fim da tarde em dia útil) nas 20 estações de maior saldo; campanha de assinatura só nas estações com mais casuais em usos de membro. Apenas fora da fronteira | métrica de negócio capturada · nenhum registro de fronteira com ação automática | Suspender a ação; a classificação continua em sombra |
| **3 · Operação plena** | D+91 em diante | Todos os segmentos com ação própria | gatilhos do monitoramento ativos · primeira leitura de desvio publicada | Voltar à janela 2 |

Pré-requisitos para abrir a janela 1:

- [x] a fase 5 aprovar o modelo — aprovado
- [x] a linha de base do monitoramento estar medida — medida pelo notebook 06
- [ ] cada segmento ter uma ação e uma métrica de negócio definidas com a área de negócio
- [ ] o corte de fronteira estar calibrado contra o volume que a equipe consegue revisar

## Monitoramento e manutenção

**O que se acompanha.** Num modelo supervisionado, chega o resultado real e se mede o erro. Aqui **não existe resposta certa** — ninguém vai dizer que o registro "era mesmo" de um segmento. O que se acompanha é a **entrada**, a **coesão** e a **composição**, contra a linha de base que o notebook 06 mediu na base de treino (`models/linha_de_base.json`).

| O que monitorar | Como | Periodicidade | Gatilho | Ação se desviar | Responsável | Linha de base |
|:---|:---|:---|:---|:---|:---|:---|
| Desvio de distribuição dos atributos (PSI) | aba Classificação em lote da aplicação: PSI de cada atributo contra models/linha_de_base.json | mensal | PSI ≥ 0,25 em qualquer atributo, ou ≥ 0,1 em três | investigar a origem; se o desvio for real, reciclar o modelo | Analista de dados da operação | zero por definição: a base de treino é a referência (models/linha_de_base.json) |
| Composição dos segmentos | a fatia de cada segmento nos registros classificados | mensal | variação ≥ 10 p.p. em qualquer segmento | revisar os perfis com a área de negócio | Analista de dados + Operações | Uso A 12,1% · Uso B 16,5% · Uso C 15,1% · Uso D 11,1% · Uso E 9,9% · Uso F 16,2% · Uso G 8,9% · Uso H 10,1% |
| Registros de fronteira | % de registros com razão de fronteira acima do corte (coluna revisar) | a cada carga | acima do volume que a equipe consegue revisar à mão | recalibrar o corte ou reciclar | Analista de dados da operação | 11,0% da base com razão ≥ 0,90 |
| Coesão dos segmentos (silhueta) | silhueta dos registros novos com os segmentos atribuídos | trimestral | queda de mais de 20% contra a linha de base, por dois trimestres seguidos | reciclar o modelo (seção Retreinamento) | Analista de dados da operação | 0,274 |
| Volume e integridade da carga | registros recebidos e rejeitados (linhas sem segmento, com o motivo) | a cada carga | queda > 30% no volume ou rejeição > 5% dos registros | verificar a origem dos dados | Engenharia de dados | 994.371 registros na base de treino |
| Efeito no negócio | a métrica de negócio de cada segmento, a dos critérios de sucesso | trimestral | meta não atingida em dois trimestres seguidos | revisar a ação, não o modelo: o agrupamento pode estar certo e a política, errada | Operações (estações vazias/cheias) e Marketing (conversão) | — |

??? note "O que costuma ser monitorado"
    - **execução**: a carga rodou, no horário previsto, sem erro;
    - **volumetria**: o volume recebido está dentro do esperado — queda brusca costuma ser
      falha de origem, não mudança de comportamento;
    - **qualidade**: percentual de nulos e cardinalidade das dimensões-chave estáveis;
    - **desempenho do modelo**, quando houver: as métricas se mantêm em produção;
    - **desvio de distribuição**: os dados de entrada continuam parecidos com os de treino.

**Quando falha.** Quando algo falha, quem é acionado: o analista de dados da operação, que avisa Operações e Marketing. Enquanto o problema não é resolvido, a classificação vigente permanece e as rotas de rebalanceamento voltam ao plano anterior; no lote, a linha com erro sai sem segmento e com o motivo, sem derrubar as outras.

### Retreinamento

**Quando.** Reciclar semestralmente, ou a cada 10% de registros novos, ou quando um gatilho do monitoramento disparar: reajustar o agrupamento com os dados acumulados e comparar a nova partição com a vigente pelo índice de Rand ajustado (ARI).

| Resultado da comparação (índice de Rand ajustado) | Interpretação | Decisão |
|:---|:---|:---|
| ARI ≥ 0,90 | A estrutura é a mesma | Reajustar os centros e manter os perfis |
| 0,75 ≤ ARI < 0,90 | A estrutura mudou de forma | Revisar os perfis antes de publicar |
| ARI < 0,75 | É outra segmentação | Nova varredura do 04-0 |

**Para reproduzir o treino:** rodar os notebooks 02 a 06 (`uv run invoke notebooks`). As escolhas ficam em `references/` (preparação, modelagem, avaliação e implantação), o vencedor e os parâmetros em `models/selecionado.json`.

## Relatório final

**Onde está.** O relatório que consolida todas as fases do projeto fica em `reports/relatorio-final.md`.

| Artefato | Local |
|:---|:---|
| Relatório final | `reports/relatorio-final.md` |
| Apresentação | `docs/apresentacoes/apresentacao-final.pdf` |
| Aplicação | `src/deployment/app.py` (`uv run invoke app`) |
| Registro da implantação | `reports/06-implantacao.json` |

## Revisão do projeto

Retrospectiva de fechamento — o que levar para o próximo projeto.

- **O que deu certo** — critérios declarados antes do resultado e uma aplicação que reconstrói o pré-processamento e confere que reproduz 100% dos segmentos.
- **O que poderia ter sido melhor** — juntar os dados de capacidade das docas desde o início; sem eles, a redistribuição ficou em saldo de viagens.
- **O que fazer diferente** — tratar identificadores de alta cardinalidade como tais no dicionário desde o começo, e usar o mês inteiro antes de concluir sobre dias da semana.

Depois do encerramento, Pablo Magalhães Holanda mantém a aplicação e o repositório, e Dalton Linconl Saraiva Damasceno Lima mantém o modelo e a regra de retreino; Operações e Marketing são os donos das ações. Os dados continuam vindo do portal público da Citi Bike (citibikenyc.com/system-data).

## Reprodução

```bash
uv run invoke notebooks     # a fase 6 é o notebook 06-implantacao
uv run invoke app           # a aplicação, em http://localhost:8501
```

No BEDA: tela **Implantação**, botão “Rodar a implantação”. O registro fica em `reports/06-implantacao.json`; as escolhas, em `references/implantacao.json`.
