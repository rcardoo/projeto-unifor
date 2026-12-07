# Quadro PBL — os encontros

> Preenchido no início de cada encontro. É a evidência do raciocínio, não do resultado.
>
> **Regra do quadro:** uma hipótese só sai da coluna 2 quando houver evidência que a
> confirme (vira Fato) ou que a refute (vira nota de rodapé no relatório). Hipóteses
> derrubadas **não são apagadas**: são parte do resultado.

---

## Encontro 1 — Confronto com o problema

| FATOS | HIPÓTESES | QUESTÕES DE APRENDIZAGEM | PLANO DE AÇÃO |
|:---|:---|:---|:---|
| 1 milhão de viagens de maio/2023 com hora de início e fim, estações, coordenadas, tipo de bicicleta e se é membro ou casual | Existe um uso de deslocamento (pico manhã/tarde em dias úteis, viagens curtas e diretas) dominado por membros | Que variáveis de comportamento separam os tipos de uso sem usar o rótulo membro/casual? | Rodar a EDA (notebook 01) e medir hora, dia, duração e distância |
| Não há identificador de pessoa: a unidade possível é a viagem | Existe um uso de lazer (fim de semana e tarde, viagens longas, ida e volta à mesma estação, perto de parques) mais casual | Quantos grupos fazem sentido e como avaliar um agrupamento sem rótulo (silhouette, estabilidade)? | Criar variáveis derivadas na preparação (03) e testar K-Means com vários k na modelagem (04) |
| Há bicicletas clássicas e elétricas; elétricas podem ser devolvidas fora de estação | Parte dos casuais pedala como membro (pico, curto, direto): são candidatos à assinatura | Como transformar grupos de viagens em saídas e chegadas por estação e hora para o rebalanceamento? | Cruzar grupos com member_casual e estações na avaliação (05) e gerar as tabelas na implantação (06) |
| O rótulo member_casual existe, mas não é a pergunta | Regiões comerciais (Midtown) geram deslocamento; orla e parques geram lazer | Que limpeza a base precisa (durações inválidas, destino ausente)? | Definir as regras de limpeza no notebook 02 a partir do que a EDA mostrar |

**Socialização.** A pergunta do projeto é "que tipos de uso da bicicleta existem, e onde e quando cada um acontece?". A tarefa é agrupamento de viagens; member_casual só entra na interpretação.
