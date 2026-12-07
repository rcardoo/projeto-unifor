"""Tarefas do projeto executadas com o invoke.

Liste as tarefas disponíveis com `uv run invoke --list`.
"""

from invoke import task


@task
def lab(c):
    """Abre o JupyterLab."""
    c.run("jupyter lab")


@task
def app(c):
    """Executa a aplicação Streamlit definida em src/deployment/app.py."""
    c.run("streamlit run src/deployment/app.py")


@task
def docs(c):
    """Serve a documentação localmente em http://127.0.0.1:8000."""
    c.run("mkdocs serve")


@task
def build(c):
    """Gera o site estático da documentação no diretório site/."""
    c.run("mkdocs build")


@task
def lint(c):
    """Verifica o código com o ruff (lint e formatação)."""
    c.run("ruff check src tasks.py")
    c.run("ruff format --check src tasks.py")


@task
def fmt(c):
    """Formata o código e aplica correções automáticas do ruff."""
    c.run("ruff format src tasks.py")
    c.run("ruff check --fix src tasks.py")


@task
def test(c):
    """Executa a suíte de testes com o pytest."""
    c.run("pytest")


@task
def notebooks(c):
    """Executa os notebooks na ordem e grava as versões com saída em reports/notebooks."""
    c.run("python -m src.utils.executar_notebooks")


@task
def limpar(c):
    """Remove os artefatos gerados, preservando a camada bruta em data/raw."""
    import glob
    import os
    import shutil

    alvos = [
        "data/processed/*.parquet",
        "models/*.joblib",
        "models/*.pkl",
        "reports/figures",
        "reports/tables",
        "reports/notebooks",
        "docs/imagens/evidencias",
        "site",
    ]
    for alvo in alvos:
        for caminho in glob.glob(alvo):
            if os.path.isdir(caminho):
                shutil.rmtree(caminho, ignore_errors=True)
            else:
                os.remove(caminho)
    print("Artefatos removidos. Reconstrua com: uv run invoke notebooks")


@task
def ingestao(c):
    """CRISP-DM 2.1 — Baixa e confere as fontes e grava o manifesto em data/raw."""
    c.run("python -m src.data.ingestao")
