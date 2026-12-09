# Entendimento de negócio
## Marcos negociais

### Cronograma

| Fase CRISP-DM | Período | Responsáveis | Entregas |
|:---|:---|:---|:---|
| Preparação do ambiente e entendimento do negócio | até 24/11/2026 | toda a equipe | Canvas do Problema, quadro PBL, critérios de sucesso, ambiente e repositório |
| Entendimento dos dados (coleta, descrição, EDA e qualidade) | 25/11 a 27/11/2026 | José Ricardo Teixera Lages Sampaio · Gustavo de Oliveira Rocha | dicionário de dados, notebooks 00 e 01, 11 insights |
| Preparação dos dados | 30/11 a 01/12/2026 | José Ricardo Teixera Lages Sampaio · Gustavo de Oliveira Rocha | regras de limpeza e notebooks 02 e 03 |
| Modelagem | 02/12 a 03/12/2026 | Dalton Linconl Saraiva Damasceno Lima | notebooks 04 (2 iterações) e modelo k-means |
| Avaliação | 04/12 a 05/12/2026 | Dalton Linconl Saraiva Damasceno Lima | notebook 05, critérios e decisão de implantar |
| Implantação, relatório final e apresentação | 06/12 a 07/12/2026 | Pablo Magalhães Holanda (com toda a equipe no relatório e nos slides) | notebook 06, aplicação Streamlit, relatório final, slides e PDF do site |

A análise exploratória levou três dias (25 a 27/11); a partir de 30/11, cada fase levou cerca de dois dias. A iteração da modelagem (a 1ª reprovou na estabilidade) coube dentro do período da modelagem e da avaliação.

### Entregas por fase

???+ abstract "Fase 1: Preparação do ambiente"
    - [x] Criar repositório no GitHub
    - [x] Instalar ferramentas do projeto


???+ abstract "Fase 2: Entendimento de negócio"
    - [x] Elaborar projeto inicial
    - [x] Produzir relatório mineração dos dados

???+ abstract "Fase 3: Entendimento dos dados"
    - [x] Gerar conjunto de dados
    - [x] Produzir relatório qualidade dos dados
    - [x] Realizar descrição dos dados
    - [x] Realizar análise exploratória
    - [x] Produzir relatório do entendimento dos dados

???+ abstract "Fase 4: Preparação dos dados"
    - [x] Gerar script de limpeza dos dados
    - [x] Gerar conjunto de dados processado
    - [x] Produzir relatório preparação dos dados

???+ abstract "Fase 5: Modelagem"
    - [x] Gerar desenho do experimento da modelagem
    - [x] Gerar script da modelagem
    - [x] Produzir relatório com os resultados

???+ abstract "Fase 6: Avaliação"
    - [x] Produzir relatório da avaliação dos resultados
    - [x] Produzir relatório das próximas etapas

???+ abstract "Fase 7: Implementação"
    - [x] Gerar desenho da implementação
    - [x] Desenvolver script da implementação
    - [x] Produzir relatório de monitoramento e manutenção dos modelos
    - [x] Produzir relatório final contendo todas as fases anteriores

## Avaliar a situação
A avaliação da situação de um projeto de ciência de dados é crucial para garantir o sucesso do projeto e maximizar o retorno sobre o investimento. Aqui estão algumas razões pelas quais é importante avaliar a situação de um projeto de ciência de dados:

- Recursos
- Requisitos do projeto
- Riscos
- Análise custo-benefício

Em resumo, a avaliação da situação de um projeto de ciência de dados é uma etapa crítica no processo de tomada de decisão e pode ajudar a maximizar o sucesso e o retorno sobre o investimento. Por isso, é importante dedicar tempo e esforços adequados para avaliar a situação do projeto antes de iniciá-lo.

### Recursos
Os recursos de um projeto de ciência de dados incluem uma combinação de recursos humanos, tecnológicos e financeiros. Recursos humanos incluem equipes de especialistas em ciência de dados, tecnologia da informação e negócios, que trabalham juntos para garantir o sucesso do projeto. Recursos tecnológicos incluem softwares de análise de dados, armazenamento de dados, infraestrutura de computação em nuvem e ferramentas de visualização de dados. Recursos financeiros incluem orçamentos para compra de tecnologia, contratação de equipes e gastos operacionais. É importante alocar adequadamente estes recursos para garantir o sucesso do projeto e maximizar o retorno sobre o investimento.

#### Equipe técnica
Um time técnico é responsável por garantir a eficiência e a qualidade de projetos de tecnologia da informação. Composto por profissionais como analistas de negócios, analistas de requisitos, arquitetos de dados, engenheiros de dados, analistas de business intelligence e cientistas de dados, o time trabalha em conjunto para compreender as necessidades dos negócios, coletar e armazenar dados relevantes, e transformá-los em insights valiosos para a tomada de decisões. Eles são essenciais para garantir a eficiência e a eficácia dos projetos de tecnologia da informação e ajudam a garantir que as soluções sejam alinhadas às estratégias de negócios. Abaixo segue o time com os repectivos nomes e funções:

|Nome|Matrícula|Papel no projeto|E-mail|
|:---|:--------|:---------------|:-----|
|José Ricardo Teixera Lages Sampaio|2651200|Exploração e tratamento dos dados (EDA, qualidade e limpeza)|josericardo.barras18@gmail.com|
|Gustavo de Oliveira Rocha|2650874|Exploração e tratamento dos dados (EDA, qualidade e limpeza)|não informado|
|Dalton Linconl Saraiva Damasceno Lima|2650529|Treinamento e avaliação do modelo|daltonlinconl19@hotmail.com|
|Pablo Magalhães Holanda|2650484|Implementação (aplicação, monitoramento e entrega)|pablomagalhes@gmail.com|

#### Esecialistas de negócio
Especialistas de negócios são indivíduos altamente qualificados que têm um conhecimento profundo da indústria e das operações de negócios da área. Eles trabalham em colaboração com equipes de tecnologia de dados para identificar oportunidades de melhoria em processos e tomar decisões informadas com base em dados. Eles também ajudam a definir objetivos e métricas claras para o projeto de dados, garantindo que ele esteja alinhado à estratégia de negócios geral da área. A presença de especialistas de negócios é crucial em projetos de dados, pois eles ajudam a garantir que os resultados sejam valiosos e relevantes para a empresa. Abaixo segue o time de especialistas para esse projeto:

Para o projeto, os especialistas são a equipe de Operações (rebalanceamento), o Marketing (assinaturas) e a área de Expansão, que recebem as respostas e validam se os tipos de uso fazem sentido no dia a dia.

Como o projeto é acadêmico e usa dados públicos, não há especialistas nomeados da operadora: cada área é um destinatário das respostas, e a equipe faz o papel de validar se os resultados fazem sentido para ela.

|Área|O que decide com o projeto|Entrega que recebe|
|:---|:-------------------------|:-----------------|
|Operações / Rebalanceamento|Rota e horário dos caminhões|Saldo de bicicletas por estação no pico da manhã e da tarde|
|Marketing / CRM|Para quem oferecer assinatura|Estações onde casuais já usam como membros|
|Planejamento / Expansão|Onde abrir estações|Mapa do uso predominante por região|

#### Equipe de infraestrutura
A equipe de infraestrutura é responsável por fornecer a base tecnológica necessária para o sucesso de um projeto de ciência de dados. Eles gerenciam os recursos de computação, armazenamento e rede para suportar a coleta, processamento e análise de grandes quantidades de dados. Além disso, eles também fornecem segurança e backup dos dados, garantindo que eles estejam protegidos contra possíveis falhas ou ameaças. A equipe de infraestrutura é uma parte crucial do projeto de ciência de dados, pois sem uma infraestrutura robusta e confiável, a equipe de ciência de dados não poderá realizar suas tarefas e entregar resultados significativos.

Não há equipe de infraestrutura separada: o projeto roda nas máquinas da equipe, e a implementação cuida do ambiente e da publicação.

|Recurso|Responsável|Detalhe|
|:------|:----------|:------|
|Ambiente Python (uv, Python 3.12) e aplicação Streamlit|Pablo Magalhães Holanda|roda localmente; `uv sync` recria o ambiente|
|Repositório e versões (GitHub, Git LFS para as bases)|Pablo Magalhães Holanda|[rcardoo/projeto-unifor](https://github.com/rcardoo/projeto-unifor)|
|Computação|toda a equipe|notebook pessoal; a modelagem com 1 milhão de viagens roda em minutos, sem nuvem|

#### Recursos financeiros
O projeto usa só dados públicos e ferramentas abertas (Python e bibliotecas livres) numa máquina local. O custo é o tempo da equipe; não há licença nem infraestrutura paga.

### Requisitos do projeto
A análise de requisitos é uma etapa iterativa e pode exigir várias revisões para garantir que todos os requisitos sejam cobertos e validados pelos stakeholders. Além disso, é importante manter uma comunicação clara e frequente com todas as partes interessadas para garantir que todos os requisitos sejam identificados e considerados no projeto.

#### Necessidades de negócio
Saber que tipos de uso existem e onde e quando cada um acontece, para (1) rotear os caminhões de redistribuição, (2) oferecer assinatura aos casuais que já usam como membros e (3) escolher onde abrir estações.

#### Requisitos funcionais
- Classificar cada viagem em um tipo de uso e reclassificar viagens novas (notebook 06 e aplicação).
- Entregar, por tipo de uso, as estações e horários de maior saída e chegada.
- Entregar o saldo de bicicletas por estação no pico da manhã e da tarde.
- Entregar a lista de estações onde casuais têm comportamento de membro e o mapa de uso por região.

#### Requisitos técnicos
No que tange ao campo ciência de dados dentro de projetos que envolvem essa área, almeja-se extrair insights significativos sobre os dados do projeto, para os interessados das áreas de negócio, utilizando-se uma abordagem multidisciplinar que combina princípios e práticas das áreas de matemática, estatística, inteligência artificial e engenharia da computação.

|Ferramenta            | Descrição                            |
|:---------------------|:--------------------------------     |
|:simple-github: Gitlab|Gerenciar o controle de versões.      |
|:simple-uv: uv|Para gerenciamento de libs do projeto.|
|:simple-python: uv python|Controle de versões do python.        |
|:simple-jupyter:Jupyter notebook|Ambiente para escrever os scripts necessários.|
|:fontawesome-solid-list-check: Python|Realizar as atividades de ETL, análise exploratória dos dados e construção de modelos preditivos, bem como atividades relacionadas.|
|:material-bookshelf: Bibliotecas|Pandas, numpy Scrapy, Selenium, requests, scikit-learn, Matplotlib, Seaborn, Plotly, Folium.|

#### Requisitos de dados
Viagens individuais da Citi Bike com início, fim, estações, coordenadas e tipo de usuário. Para a redistribuição ficar completa: capacidade e ocupação das docas (feed GBFS).

### Riscos
Os projetos de ciência de dados apresentam alguns riscos que devem ser considerados e gerenciados para garantir o sucesso do projeto. Alguns dos riscos mais comuns incluem:

- Qualidade dos dados: A qualidade dos dados é uma preocupação crítica na ciência de dados, pois dados ruins podem levar a resultados errados ou imprecisos.
- Complexidade do projeto: Projetos de ciência de dados podem ser complexos e exigir recursos avançados, o que pode levar a problemas de escalabilidade e desafios técnicos.
- Segurança dos dados: É importante proteger os dados sensíveis e garantir a privacidade dos indivíduos, o que pode ser desafiador em projetos de ciência de dados.
- Falha de adesão ao projeto: O fracasso na adesão ao projeto pode resultar em baixa qualidade dos dados, atrasos no cronograma e custos excessivos.
- Inconsistência de dados: Diferentes fontes de dados podem fornecer informações inconsistentes, o que pode levar a resultados imprecisos ou equivocados.

É importante identificar e gerenciar estes riscos com antecedência para garantir o sucesso do projeto de ciência de dados.

### Análise custo-benefício
O custo é baixo (dados públicos, ferramentas livres). O benefício é operacional: caminhões enviados aonde o saldo é negativo no horário certo, uma campanha de assinatura focada em ~39% das viagens de casuais, que já se parecem com as de membros, e um critério objetivo para escolher as próximas estações.

## Mineração de dados
A mineração parte do arquivo bruto de viagens, cria as variáveis de uso (quando e quanto), agrupa as viagens com k-means em 8 tipos de uso e cruza o resultado com as estações e o rótulo `member_casual`, que fica reservado para a interpretação.

Após as transformações, os dados são armazenados no Data Warehouse corporativo para que outros profissionais envolvidos no projeto possam consumir os dados e atuar nas respectivas especialidades:

- Business intelligence
- Analytics
- Ciência de dados
- Governança dos dados

Todo processo da coleta de dados é influenciado por questões éticas, como a privacidade e a segurança dos dados. A área de governança de dados tem o foco em garantir que sejam cumpridas as leis e regulamentos aplicáveis, incluindo a proteção de dados pessoais, e que os dados coletados sejam usados ​​de maneira responsável e respeitosa.

Em resumo, essa é uma etapa crítica no processo de mineração de dados e requer planejamento cuidadoso e atenção aos detalhes para garantir resultados precisos e confiáveis. Os especialistas do negócio devem selecionar cuidadosamente as fontes de dados e garantir que as práticas de coleta de dados sejam éticas e adequadas às leis e regulamentos aplicáveis.
