"""Configuração central do projeto.

Concentra caminhos, semente aleatória, paleta e parâmetros que precisam ser
idênticos entre notebooks, scripts de pipeline e aplicação Streamlit. Nenhum
outro módulo deve montar caminho na mão.
"""

from __future__ import annotations

from pathlib import Path

# --------------------------------------------------------------------------- #
# Caminhos
# --------------------------------------------------------------------------- #

RAIZ = Path(__file__).resolve().parents[1]

DATA = RAIZ / "data"
DATA_RAW = DATA / "raw"
DATA_PROCESSED = DATA / "processed"
DATA_EXTERNAL = DATA / "external"

MODELS = RAIZ / "models"
REPORTS = RAIZ / "reports"
FIGURES = REPORTS / "figures"
TABLES = REPORTS / "tables"
REFERENCES = RAIZ / "references"
DOCS = RAIZ / "docs"

# As figuras são gravadas duas vezes: em `reports/figures/` (artefato exigido
# pela disciplina) e em `docs/imagens/evidencias/` (para o MkDocs, que só
# enxerga arquivos abaixo de `docs/`). Ver `src/utils/io.py`.
DOCS_EVIDENCIAS = DOCS / "imagens" / "evidencias"

# --------------------------------------------------------------------------- #
# Fonte dos dados
# --------------------------------------------------------------------------- #

#: Endereço de onde a base é baixada (deixe vazio se ela veio por outro meio).
URL_FONTE = ""
#: Nome do arquivo da base, como ele chega, dentro de data/raw.
NOME_ARQUIVO_BRUTO = "base.csv"
ARQUIVO_BRUTO = DATA_RAW / NOME_ARQUIVO_BRUTO

#: Base depois dos ajustes do notebook 02.
BASE_TRATADA = DATA_PROCESSED / "base_tratada.csv"
#: Base pronta para o modelo, saída do notebook 03.
BASE_PREPARADA = DATA_PROCESSED / "base_preparada.csv"

# --------------------------------------------------------------------------- #
# Reprodutibilidade
# --------------------------------------------------------------------------- #

#: Semente aleatória usada em toda amostragem, divisão e modelo.
SEMENTE = 42

# --------------------------------------------------------------------------- #
# Regras de negócio vindas do Canvas do Problema
# --------------------------------------------------------------------------- #

# Declare aqui os limites que o Canvas impõe ao modelo, antes de ver o resultado.
# Exemplo do professor: K_MAXIMO_NEGOCIO = 5 (a diretoria financia no máximo cinco ações).

# --------------------------------------------------------------------------- #
# Identidade visual (espelha docs/assets/css/brand.css)
# --------------------------------------------------------------------------- #

AZUL_PROFUNDO = "#1B4965"
AZUL_COBALTO = "#2A6F97"
AZUL_CLARO = "#62B6CB"
VERDE = "#74C69D"
AMARELO = "#F4D35E"
CORAL = "#EE6C4D"
ROXO = "#8E7DBE"
LARANJA = "#F49D6E"
ROSA = "#F2A6A6"
CINZA = "#8A9BA8"

PALETA = [AZUL_PROFUNDO, CORAL, VERDE, AMARELO, ROXO, AZUL_CLARO, LARANJA, ROSA]

#: Resolução das figuras gravadas.
DPI = 150


def garantir_diretorios() -> None:
    """Cria os diretórios de saída caso ainda não existam."""
    for caminho in (
        DATA_RAW,
        DATA_PROCESSED,
        DATA_EXTERNAL,
        MODELS,
        FIGURES,
        TABLES,
        REFERENCES,
        DOCS_EVIDENCIAS,
    ):
        caminho.mkdir(parents=True, exist_ok=True)
