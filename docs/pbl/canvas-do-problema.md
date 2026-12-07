# Canvas do Problema

> Preenchido no Encontro 1 e revisado a cada encontro. É o artefato de rastreabilidade
> entre o pedido de quem demanda o projeto e o que a equipe efetivamente fez.

**Equipe:** Equipe Mobilidade · **Trilha:** Mobilidade urbana: tipos de uso da bicicleta compartilhada (Citi Bike, NYC) ·
**Versão:** 1.0 · **Data:** 07/12/2026

---

## 1 · Contexto de negócio

A operadora do sistema de bicicletas compartilhadas de Nova York (Citi Bike) mantém cerca de 2 mil estações e dezenas de milhares de bicicletas, clássicas e elétricas. Quem decide: a equipe de Operações/Rebalanceamento (para onde vão os caminhões que movem bicicletas entre estações), o Marketing/CRM (ofertas de assinatura para usuários casuais) e o Planejamento/Expansão (onde abrir ou ampliar estações).

## 2 · A dor

Hoje a operadora trata todas as viagens como iguais. Na prática há usos muito diferentes (ida ao trabalho no pico, passeio de fim de semana no parque, trajeto curto de última milha, viagem turística de casual), e cada um esvazia ou lota estações em horários diferentes. Sofrem o usuário que encontra a estação vazia ou cheia, a equipe de rebalanceamento que manda caminhões sem saber o padrão, e o Marketing, que oferece assinatura a todo casual por igual.

## 3 · Objetivo de negócio

Responder: que tipos de uso da bicicleta existem, e onde e quando cada um acontece? Com isso a operadora decide (1) a rota e o horário dos caminhões de redistribuição por tipo de uso e estação, (2) quais usuários casuais que já se comportam como membros recebem oferta de assinatura e (3) que tipo de região gera que tipo de uso, para priorizar estações novas.

## 4 · Critério de sucesso do negócio

| Métrica | Meta |
|:---|:---|
| Estações vazias ou cheias nos horários de pico | reduzir 15% em 3 meses após usar os perfis no plano de rebalanceamento |
| Conversão de casuais em membros | +5% de conversão na campanha dirigida, em 2 meses, contra a campanha geral |
| Uso das estações novas | estações abertas pelo mapa de uso com viagens/dia acima da mediana em 6 meses |

## 5 · Meta de mineração

Agrupamento (não supervisionado) de viagens por comportamento: hora e dia da semana, duração, distância, velocidade, ida e volta à mesma estação e tipo de bicicleta. O rótulo member_casual fica FORA do modelo: ele é usado só depois, para perfilar os grupos e achar casuais com comportamento de membro. IDs (ride_id, nomes e códigos de estação) e coordenadas brutas também ficam fora do agrupamento; as estações e coordenadas servem para mapear onde cada tipo de uso acontece.

## 6 · Critério de sucesso técnico

| Critério | Valor | Peso |
|:---|:---|:---|
| Silhouette do agrupamento final | >= 0,25 | crítico |
| Menor grupo (participação nas viagens) | >= 3% das viagens | crítico |
| Estabilidade (ARI entre reamostras) | ARI >= 0,80 | crítico |
| Grupos interpretáveis (cada um nomeado por hora, duração e trajeto) | todos os grupos | desejável |

Um critério crítico reprovado barra a implantação.

## 7 · Entidade de análise

Uma viagem (ride_id): a saída de uma bicicleta de uma estação até a devolução. É a unidade em que o tipo de uso aparece (hora, duração, trajeto). Não usamos o usuário porque a base não traz identificador de pessoa, nem a estação como linha, porque uma mesma estação recebe vários tipos de uso; a estação entra depois, agregando as viagens de cada grupo.

## 8 · Fonte e volume dos dados

| Item | Valor |
|:---|:---|
| Origem | Citi Bike System Data (Lyft), arquivo público mensal de viagens |
| Acesso | Download do CSV em s3.amazonaws.com/tripdata (202305-citibike-tripdata_1.csv) |
| Volume | 1.000.000 linhas × 13 colunas · 187 MB |
| Período | Maio de 2023 (primeira parte do mês publicada) |
| Permissões | Citi Bike Data License Agreement: uso livre com citação da fonte |
| Dado pessoal | Não há identificação de pessoa. Origem/destino e horário juntos podem ser sensíveis; o resultado é publicado só agregado por estação e grupo. |

## 9 · Perguntas orientadas a dados (SMART)

1. Quantos tipos de uso distintos aparecem nas viagens de maio/2023, e qual a participação de cada um no total de viagens?
2. Em que horas e dias da semana, e em quais estações, cada tipo de uso se concentra (top 10 estações de saída e chegada por grupo)?
3. Que percentual das viagens de usuários casuais cai em grupos dominados por membros, e em quais estações esses casuais estão?

## 10 · Restrições e riscos

| Tipo | Descrição |
|:---|:---|
| **Orçamentária** | Frota de caminhões de rebalanceamento limitada: a saída precisa priorizar poucas estações por turno |
| **Legal** | Licença de dados da Citi Bike exige citação; sem dado pessoal identificável |
| **Ética** | Não usar os grupos para tratar regiões de forma desigual sem olhar renda e acesso; casual não é sinônimo de turista |
| **Temporal** | Só um mês (maio): o padrão de inverno e de férias pode ser outro |
| **Qualidade** | Estações finais ausentes em algumas viagens, durações negativas ou de dias, coordenadas de elétricas com poucas casas decimais |
| **Metodológica** | member_casual não pode entrar no agrupamento (seria vazamento de rótulo); duração e distância têm caudas longas e precisam de log ou corte |

## 11 · Ação esperada com o resultado

Operações recebe, por grupo, as estações e horários que mais esvaziam ou lotam, para montar as rotas dos caminhões; Marketing recebe a lista de estações onde casuais têm comportamento de membro, para a campanha de assinatura; Expansão recebe o mapa de que tipo de uso cada região gera.

---

## Revisões do Canvas

| Encontro | O que mudou | Motivo |
|:-:|:---|:---|
| 1 | Versão inicial | Definição da pergunta: tipos de uso, onde e quando |
| 2 | Modelagem: só k-means completo, k de 4 a 8 (critérios de sucesso mantidos) | Na 1ª iteração o mini batch k-means (6 usos) reprovou a estabilidade (ARI 0,548 < 0,80, crítico) |

Um Canvas que não muda entre encontros é sinal de que ninguém o consultou.
