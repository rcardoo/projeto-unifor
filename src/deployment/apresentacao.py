"""Slides da apresentação final, em PDF, a partir do que as fases do projeto gravaram.

Gerado pelo BEDA. Rode com:  uv run python -m src.deployment.apresentacao

Lê o que os notebooks e os formulários deixaram no projeto (pyproject.toml, references/,
models/selecionado.json, reports/05-avaliacao.json, reports/06-implantacao.json, docs/tabelas e
docs/imagens) e monta um slide por assunto: problema, dados, modelagem, segmentos, critérios,
impacto financeiro, descobertas, implantação e próximos passos. Um slide cujo dado ainda não existe
fica de fora. O PDF vai para docs/apresentacoes/apresentacao-final.pdf, onde o template guarda as
apresentações.

Para mudar um texto, mude a fonte dele (o formulário ou o notebook) e gere de novo; para mudar o
visual, edite as constantes de cor e tamanho abaixo. Se você editar este arquivo e apagar a linha
"Gerado pelo BEDA", o app deixa de sobrescrevê-lo.
"""

from __future__ import annotations

import csv
import json
import re
import textwrap
import tomllib
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "apresentacoes" / "apresentacao-final.pdf"

# Visual: 16:9, fundo branco, texto quase preto e um azul de destaque
LARGURA, ALTURA = 13.333, 7.5
TEXTO, SUAVE, LINHA, DESTAQUE = "#37352f", "#5e5d59", "#e9e9e7", "#1a73d1"
VERDE, VERMELHO, FUNDO_CAIXA = "#3d7757", "#c13f3a", "#f7f7f5"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "text.color": TEXTO,
        "axes.edgecolor": LINHA,
        "text.parse_math": False,
    }
)  # "US$" é texto, não fórmula


# --------------------------------------------------------------------------- #
# Leitura do projeto
# --------------------------------------------------------------------------- #


def ler_json(rel: str) -> dict:
    try:
        return json.loads((RAIZ / rel).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def ler_csv(rel: str) -> list[dict]:
    arq = RAIZ / rel
    if not arq.exists():
        return []
    with open(arq, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def forma_csv(rel: str) -> tuple[int, int] | None:
    arq = RAIZ / rel
    if not rel or not arq.exists():
        return None
    with open(arq, encoding="utf-8-sig", newline="") as f:
        leitor = csv.reader(f, delimiter=";")
        cab = next(leitor, [])
        return sum(1 for _ in leitor), len(cab)


def limpo(texto) -> str:
    """Tira a marcação de Markdown (negrito, código, links, citações) para caber num slide."""
    s = str(texto or "")
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = s.replace("**", "").replace("`", "")
    s = re.sub(r"^\s*>\s?", "", s, flags=re.M)
    return re.sub(r"[ \t]+", " ", s).strip()


def numero(v, casas: int = 0) -> str:
    try:
        s = f"{float(v):,.{casas}f}"
    except (TypeError, ValueError):
        return str(v)
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def pct(v, casas: int = 1) -> str:
    try:
        return numero(float(v) * 100, casas) + "%"
    except (TypeError, ValueError):
        return "—"


# --------------------------------------------------------------------------- #
# Desenho
# --------------------------------------------------------------------------- #


class Deck:
    def __init__(self, titulo: str):
        self.titulo = titulo
        self.paginas: list = []

    def slide(self, titulo: str, sub: str = ""):
        fig = plt.figure(figsize=(LARGURA, ALTURA), facecolor="white")
        fig.text(0.06, 0.885, titulo, fontsize=26, fontweight="bold", va="bottom")
        if sub:
            fig.text(0.06, 0.845, sub, fontsize=13, color=SUAVE, va="top")
        fig.add_artist(plt.Line2D([0.06, 0.94], [0.06, 0.06], color=LINHA, lw=1))
        fig.text(0.06, 0.03, self.titulo, fontsize=9, color=SUAVE)
        self.paginas.append(fig)
        fig.text(0.94, 0.03, str(len(self.paginas)), fontsize=9, color=SUAVE, ha="right")
        return fig

    def salvar(self, destino: Path) -> None:
        destino.parent.mkdir(parents=True, exist_ok=True)
        with PdfPages(destino) as pdf:
            info = pdf.infodict()
            info["Title"] = f"{self.titulo} · apresentação final"
            for fig in self.paginas:
                pdf.savefig(fig)
                plt.close(fig)


def passo(tamanho: float, entre: float = 1.45) -> float:
    """Altura de uma linha de texto, em fração da altura do slide."""
    return tamanho * entre / (ALTURA * 72)


def paragrafo(
    fig,
    x: float,
    y: float,
    texto: str,
    largura: int = 70,
    tamanho: float = 14,
    cor: str = TEXTO,
    entre: float = 1.45,
    max_linhas: int = 14,
) -> float:
    """Escreve o texto quebrado em linhas e devolve o y logo abaixo dele."""
    linhas: list[str] = []
    for bloco in limpo(texto).split("\n"):
        linhas += textwrap.wrap(bloco, largura) or [""]
    if len(linhas) > max_linhas:
        linhas = linhas[:max_linhas]
        linhas[-1] = linhas[-1].rstrip(" .,;") + "…"
    p = passo(tamanho, entre)
    for i, linha in enumerate(linhas):
        fig.text(x, y - i * p, linha, fontsize=tamanho, color=cor, va="top")
    return y - len(linhas) * p


def topicos(
    fig,
    x: float,
    y: float,
    itens: list[str],
    largura: int = 62,
    tamanho: float = 14,
    max_itens: int = 6,
) -> float:
    for item in itens[:max_itens]:
        fig.text(x, y, "•", fontsize=tamanho, color=DESTAQUE, va="top")
        y = paragrafo(fig, x + 0.022, y, item, largura, tamanho, max_linhas=3) - 0.018
    return y


def numero_grande(fig, x: float, y: float, valor: str, rotulo: str, cor: str = TEXTO) -> None:
    fig.text(x, y, valor, fontsize=34, fontweight="bold", color=cor, va="top")
    fig.text(x, y - 0.1, rotulo, fontsize=12, color=SUAVE, va="top")


def tabela(
    fig,
    x: float,
    y: float,
    largura: float,
    cab: list[str],
    linhas: list[list[str]],
    pesos: list[float] | None = None,
    tamanho: float = 12,
    altura_linha: float = 0.062,
    cores: list[list[str | None]] | None = None,
) -> float:
    pesos = pesos or [1] * len(cab)
    total = sum(pesos)
    xs = [x]
    for p in pesos[:-1]:
        xs.append(xs[-1] + largura * p / total)
    for xi, c in zip(xs, cab):
        fig.text(xi, y, c, fontsize=tamanho - 1, color=SUAVE, fontweight="bold", va="top")
    y -= altura_linha * 0.75
    fig.add_artist(plt.Line2D([x, x + largura], [y, y], color=LINHA, lw=1))
    for i, linha in enumerate(linhas):
        y -= altura_linha * 0.22
        for j, (xi, v) in enumerate(zip(xs, linha)):
            cor = cores[i][j] if cores and cores[i][j] else TEXTO
            fig.text(
                xi,
                y,
                textwrap.shorten(str(v), 48, placeholder="…"),
                fontsize=tamanho,
                color=cor,
                va="top",
            )
        y -= altura_linha * 0.78
        fig.add_artist(plt.Line2D([x, x + largura], [y, y], color=LINHA, lw=0.6))
    return y


def imagem(fig, rel: str, retangulo: list[float]) -> bool:
    arq = RAIZ / rel
    if not arq.exists():
        return False
    ax = fig.add_axes(retangulo)
    ax.imshow(plt.imread(arq))
    ax.axis("off")
    return True


def caixa(fig, x: float, y: float, w: float, h: float, cor: str = FUNDO_CAIXA) -> None:
    from matplotlib.patches import FancyBboxPatch

    fig.add_artist(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=0.012",
            transform=fig.transFigure,
            facecolor=cor,
            edgecolor=LINHA,
            lw=0.8,
        )
    )


# --------------------------------------------------------------------------- #
# Os slides
# --------------------------------------------------------------------------- #


def main() -> Path:
    try:
        projeto = tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8")).get(
            "project", {}
        )
    except (OSError, ValueError):
        projeto = {}
    relatorio = ler_json("references/relatorio.json")
    titulo = relatorio.get("titulo") or projeto.get("name") or RAIZ.name
    deck = Deck(titulo)

    ingestao = ler_json("references/ingestao.json")
    preparacao = ler_json("references/preparacao.json")
    modelagem = ler_json("references/modelagem.json")
    selecionado = ler_json("models/selecionado.json")
    avaliacao = ler_json("reports/05-avaliacao.json")
    implantacao = ler_json("references/implantacao.json")
    registro_06 = ler_json("reports/06-implantacao.json")

    # 1. Capa
    fig = plt.figure(figsize=(LARGURA, ALTURA), facecolor="white")
    deck.paginas.append(fig)
    fig.add_artist(plt.Line2D([0.06, 0.06], [0.42, 0.72], color=DESTAQUE, lw=5))
    fig.text(0.085, 0.72, titulo, fontsize=40, fontweight="bold", va="top")
    paragrafo(
        fig,
        0.085,
        0.6,
        projeto.get("description", ""),
        largura=70,
        tamanho=17,
        cor=SUAVE,
        max_linhas=4,
    )
    autores = ", ".join(a.get("name", "") for a in projeto.get("authors", []) if a.get("name"))
    rodape = " · ".join(
        x for x in [autores, date.today().strftime("%d/%m/%Y"), "Projeto CRISP-DM"] if x
    )
    fig.text(0.085, 0.3, rodape, fontsize=13, color=SUAVE)

    # 2. O problema
    if relatorio.get("problema"):
        fig = deck.slide("O problema", relatorio.get("organizacao") or "")
        y = paragrafo(
            fig,
            0.06,
            0.78,
            relatorio["problema"],
            largura=110,
            tamanho=13,
            max_linhas=9 if relatorio.get("acao") else 16,
        )
        if relatorio.get("acao"):
            fig.text(
                0.06,
                y - 0.025,
                "O que muda com a resposta",
                fontsize=14,
                fontweight="bold",
                va="top",
            )
            paragrafo(
                fig,
                0.06,
                y - 0.075,
                relatorio["acao"],
                largura=120,
                tamanho=12,
                cor=SUAVE,
                max_linhas=max(2, int((y - 0.075 - 0.09) / passo(12))),
            )

    # 3. Os dados
    fontes = ingestao.get("fontes") or []
    tratada = forma_csv(preparacao.get("entrada", ""))
    if fontes or tratada or selecionado:
        fig = deck.slide("Os dados", "Da base original à matriz que o modelo recebe")
        blocos = []
        if fontes:
            f0 = fontes[0]
            blocos.append(
                (
                    numero(f0.get("linhas")),
                    f"registros na base original · {numero(f0.get('colunas'))} colunas",
                )
            )
        if tratada:
            blocos.append(
                (numero(tratada[0]), f"registros depois da limpeza · {numero(tratada[1])} colunas")
            )
        if selecionado.get("colunas"):
            blocos.append(
                (numero(selecionado["colunas"]), "colunas na matriz do modelo (com o one-hot)")
            )
        for i, (valor, rotulo) in enumerate(blocos):
            caixa(fig, 0.06 + i * 0.3, 0.46, 0.27, 0.27)
            numero_grande(fig, 0.08 + i * 0.3, 0.68, valor, rotulo)
        if fontes:
            f0 = fontes[0]
            ref = " · ".join(
                x for x in [f0.get("arquivo"), f0.get("periodo"), f0.get("referencia")] if x
            )
            fig.text(0.06, 0.38, "Fonte", fontsize=13, fontweight="bold", va="top")
            paragrafo(fig, 0.06, 0.33, ref, largura=120, tamanho=12, cor=SUAVE, max_linhas=4)

    # 4. Como chegamos aos segmentos
    if selecionado:
        fig = deck.slide(
            "Como chegamos aos segmentos",
            "Vários algoritmos, a mesma régua: vence a maior silhueta entre as partições operáveis",
        )
        n_alg = len(modelagem.get("algoritmos") or [])
        itens = []
        if selecionado.get("configuracoes"):
            itens.append(
                f"{numero(selecionado['configuracoes'])} configurações de {n_alg or 'vários'} algoritmos testadas; "
                f"{numero(selecionado.get('aprovadas', 0))} passaram na regra de admissão."
            )
        if modelagem.get("faixa"):
            f = modelagem["faixa"]
            itens.append(
                f"Regra de admissão: de {f[0]} a {f[1]} grupos, maior grupo até {pct(modelagem.get('maior_grupo'), 0)} "
                f"da base e ruído até {pct(modelagem.get('ruido'), 0)}."
            )
        if selecionado.get("sem_aprovacao"):
            itens.append(
                "Ficaram sem configuração aprovada: "
                + ", ".join(selecionado["sem_aprovacao"])
                + "."
            )
        itens.append(
            f"Vencedor: {selecionado.get('modelo')} com {selecionado.get('grupos')} segmentos "
            f"(silhueta {numero(selecionado.get('silhueta'), 3)})."
        )
        topicos(fig, 0.06, 0.76, itens, largura=52, tamanho=14)
        imagem(fig, "docs/imagens/modelagem/cluster-segmentos.png", [0.52, 0.1, 0.43, 0.68])

    # 5. Os segmentos
    perfil = ler_csv("docs/tabelas/avaliacao/perfil.csv")
    if perfil:
        fig = deck.slide("Os segmentos", "Cada segmento descrito em unidades de negócio")
        # Um segmento por coluna: os nomes das medidas são longos e cabem melhor nas linhas
        chave = list(perfil[0].keys())[0]
        medidas = [c for c in perfil[0] if c != chave][:9]
        segs = [r[chave] for r in perfil][:6]
        tabela(
            fig,
            0.06,
            0.76,
            0.88,
            ["", *segs],
            [[m, *[r[m] for r in perfil[:6]]] for m in medidas],
            pesos=[2.4] + [1] * len(segs),
            tamanho=12,
            altura_linha=0.064,
        )

    # 6. Critérios de sucesso
    criterios = avaliacao.get("criterios") or []
    if criterios:
        aprovado = bool(avaliacao.get("aprovado"))
        fig = deck.slide("Os critérios de sucesso", "Combinados com o negócio antes de modelar")
        linhas, cores = [], []
        for c in criterios:
            atende = c.get("atende") in (True, "True")
            critico = c.get("crítico") in (True, "True")
            linhas.append(
                [
                    c.get("critério", ""),
                    c.get("meta", ""),
                    c.get("obtido", ""),
                    "atende" if atende else "não atende",
                    "sim" if critico else "não",
                ]
            )
            cores.append([None, None, None, VERDE if atende else VERMELHO, None])
        y = tabela(
            fig,
            0.06,
            0.76,
            0.88,
            ["Critério", "Meta", "Obtido", "Resultado", "Crítico"],
            linhas,
            pesos=[2.2, 1.6, 1.3, 1, 0.6],
            cores=cores,
        )
        cor = VERDE if aprovado else VERMELHO
        caixa(fig, 0.06, y - 0.15, 0.88, 0.1, cor="#edf3ec" if aprovado else "#fdebec")
        decisao = (
            "Aprovado: segue para a " + str(avaliacao.get("proxima_acao") or "implantação").lower()
            if aprovado
            else "Não aprovado: " + str(avaliacao.get("proxima_acao") or "volta ao negócio")
        )
        fig.text(0.08, y - 0.1, decisao, fontsize=15, fontweight="bold", color=cor, va="center")
        if avaliacao.get("justificativa"):
            paragrafo(
                fig,
                0.06,
                y - 0.18,
                avaliacao["justificativa"],
                largura=130,
                tamanho=11,
                cor=SUAVE,
                max_linhas=2,
            )

    # 7. Impacto financeiro
    fin = avaliacao.get("financeiro") or {}
    cenarios = fin.get("cenarios") or []
    if cenarios:
        moeda = fin.get("moeda", "")
        fig = deck.slide(
            "Impacto financeiro",
            f"Premissas: taxa de {pct(fin.get('taxa'))} sobre "
            f"{fin.get('coluna', 'o valor')}, implantação de {moeda} {numero(fin.get('implantacao'))} "
            f"e {moeda} {numero(fin.get('anual'))} por ano",
        )
        linhas = [
            [
                c["cenario"],
                pct(c.get("ganho")),
                f"{moeda} {numero(c.get('receita_extra'))}",
                f"{moeda} {numero(c.get('resultado_ano1'))}",
                f"{numero(c['payback_meses'], 1)} meses"
                if c.get("payback_meses")
                else "sem payback",
            ]
            for c in cenarios
        ]
        cores = [
            [None, None, None, VERDE if (c.get("resultado_ano1") or 0) >= 0 else VERMELHO, None]
            for c in cenarios
        ]
        tabela(
            fig,
            0.06,
            0.76,
            0.44,
            ["Cenário", "Ganho", "Receita extra/ano", "Resultado ano 1", "Payback"],
            linhas,
            pesos=[1.1, 0.7, 1.5, 1.5, 1.1],
            tamanho=11,
            cores=cores,
        )
        imagem(fig, "docs/imagens/avaliacao/cenarios.png", [0.53, 0.1, 0.42, 0.68])

    # 8. O que descobrimos
    descobertas = avaliacao.get("descobertas") or [
        i.get("insight", "") for i in relatorio.get("insights") or []
    ]
    if descobertas:
        fig = deck.slide("O que descobrimos")
        topicos(fig, 0.06, 0.78, descobertas, largura=110, tamanho=15, max_itens=6)

    # 9. Como vai ser usado
    if implantacao:
        fig = deck.slide("Como vai ser usado", "Implantação e monitoramento")
        y = paragrafo(
            fig, 0.06, 0.78, implantacao.get("forma", ""), largura=60, tamanho=13, max_linhas=6
        )
        exemplos = registro_06.get("exemplos") or []
        if exemplos:
            fig.text(
                0.06,
                y - 0.03,
                "Registros novos de exemplo",
                fontsize=13,
                fontweight="bold",
                va="top",
            )
            y = tabela(
                fig,
                0.06,
                y - 0.09,
                0.42,
                ["Exemplo", "Segmento"],
                [[e.get("exemplo", ""), e.get("segmento", "")] for e in exemplos[:4]],
                pesos=[2.2, 1],
                tamanho=11,
            )
        janelas = implantacao.get("janelas") or []
        if janelas:
            fig.text(0.53, 0.78, "Entrada em produção", fontsize=13, fontweight="bold", va="top")
            yy = 0.72
            for j in janelas[:3]:
                caixa(fig, 0.53, yy - 0.15, 0.41, 0.14)
                fig.text(
                    0.55,
                    yy - 0.025,
                    f"{j.get('janela')} · {j.get('periodo')}",
                    fontsize=12,
                    fontweight="bold",
                    va="top",
                )
                paragrafo(
                    fig,
                    0.55,
                    yy - 0.065,
                    j.get("escopo", ""),
                    largura=55,
                    tamanho=11,
                    cor=SUAVE,
                    max_linhas=2,
                )
                yy -= 0.17
        indicadores = [i.get("indicador", "") for i in implantacao.get("monitoramento") or []]
        if indicadores and y > 0.25:
            fig.text(0.06, y - 0.04, "Monitoramento", fontsize=13, fontweight="bold", va="top")
            paragrafo(
                fig,
                0.06,
                y - 0.09,
                " · ".join(indicadores[:5]),
                largura=62,
                tamanho=11,
                cor=SUAVE,
                max_linhas=3,
            )

    # 10. Limitações e próximos passos
    limites = (avaliacao.get("limitacoes") or [])[:3]
    proximos = list(relatorio.get("proximos") or []) + [
        f"{a.get('criterio')}: {a.get('acao')}" for a in avaliacao.get("acoes") or []
    ]
    if limites or proximos:
        fig = deck.slide("Limitações e próximos passos")
        if limites:
            fig.text(0.06, 0.78, "Limitações", fontsize=15, fontweight="bold", va="top")
            topicos(fig, 0.06, 0.72, limites, largura=48, tamanho=12, max_itens=3)
        if proximos:
            fig.text(0.53, 0.78, "Próximos passos", fontsize=15, fontweight="bold", va="top")
            topicos(fig, 0.53, 0.72, proximos, largura=48, tamanho=12, max_itens=4)

    deck.salvar(SAIDA)
    print(f"{len(deck.paginas)} slides gravados em {SAIDA.relative_to(RAIZ).as_posix()}")
    return SAIDA


if __name__ == "__main__":
    main()
