"""Aplicação de consulta do modelo: classificar registros novos e acompanhar o desvio.

Gerado pelo BEDA a partir do formulário de implantação. Execute com `uv run invoke app` ou
`uv run streamlit run src/deployment/app.py`. Roda inteiramente local: lê o que os notebooks gravam em
models/, data/processed/, reports/ e docs/tabelas/.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src.deployment.segmentacao import REGRAS_LIMPEZA, ErroRegistro, Segmentador  # noqa: E402

TITULO = "Tipos de uso da Citi Bike"


@st.cache_resource
def carregar(marca: float) -> Segmentador:  # a marca muda quando o 06 regrava os artefatos
    return Segmentador(RAIZ)


def br(valor: float, casas: int = 3) -> str:
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def ler_json(caminho: Path) -> dict | None:
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def main() -> None:
    st.set_page_config(page_title=TITULO, layout="wide")
    st.title(TITULO)
    info_arq = RAIZ / "models" / "implantacao.json"
    if not info_arq.exists():
        st.error(
            "Rode o notebook 06 primeiro: ele grava models/implantacao.json e o pré-processador."
        )
        return
    seg = carregar(info_arq.stat().st_mtime)
    info = seg.info
    st.caption(
        f"Modelo: **{info['modelo']['modelo']}** · {len(seg.nomes)} segmentos · atribuição por "
        f"{'predict do modelo' if seg.usa_predict else 'centro mais próximo'}"
    )

    aba_resultado, aba_um, aba_lote, aba_proc = st.tabs(
        ["Resultado do modelo", "Classificar um registro", "Classificação em lote", "Procedência"]
    )

    with aba_resultado:
        perfil = pd.DataFrame(info["perfil"]).T
        st.subheader("Os segmentos")
        st.dataframe(perfil)
        avaliacao = ler_json(RAIZ / "reports" / "05-avaliacao.json")
        if avaliacao:
            st.subheader("Avaliação (notebook 05)")
            st.write(
                ("✅ Aprovado" if avaliacao["aprovado"] else "❌ Não aprovado")
                + f" para implantação · próxima ação: "
                f"**{avaliacao['proxima_acao']}**"
            )
            st.dataframe(
                pd.DataFrame(avaliacao["criterios"]).drop(
                    columns=["id", "objetivo"], errors="ignore"
                ),
                hide_index=True,
            )

    with aba_um:
        st.write(
            "Informe o que souber. O que ficar em branco vem do registro **mais parecido** da base."
        )
        registro = {}
        colunas = st.columns(2)
        for i, coluna in enumerate(info["entrada"]):
            with colunas[i % 2]:
                if coluna in seg.datas:
                    registro[coluna] = st.text_input(coluna, value="", placeholder="dd/mm/aaaa")
                elif seg.numerica.get(coluna, False):
                    texto = st.text_input(
                        coluna, value="", placeholder=f"mediana {seg.base[coluna].median():g}"
                    )
                    registro[coluna] = texto
                else:
                    registro[coluna] = st.selectbox(
                        coluna,
                        ["", *seg.opcoes(coluna)],
                        format_func=lambda v: str(v) if v != "" else "(não sei)",
                    )
        if st.button("Classificar", type="primary"):
            try:
                r = seg.segmentar([registro]).iloc[0]
                st.success(
                    f"**{r['segmento']}** · razão de fronteira {br(r['razao_fronteira'])}"
                    + (" — entre dois segmentos: revisão humana" if r["revisar"] else "")
                )
                if r["segmento"] in info["perfil"]:
                    st.dataframe(pd.DataFrame({r["segmento"]: info["perfil"][r["segmento"]]}))
                with st.expander("O registro completo usado"):
                    st.dataframe(r.astype(str).to_frame("valor"))
            except ErroRegistro as erro:
                st.error(str(erro))

    with aba_lote:
        st.write(
            f"Envie um CSV (separador `;` ou `,`) com as colunas da base tratada que o modelo usa: "
            f"{', '.join(f'`{c}`' for c in seg.base.columns)}. Cada linha recebe um segmento; a linha com erro "
            "sai sem segmento e com o motivo."
            + (
                " Um arquivo no formato da base bruta passa antes pelas regras de limpeza marcadas para "
                "registros novos."
                if REGRAS_LIMPEZA
                else ""
            )
        )
        arquivo = st.file_uploader("CSV", type=["csv"])
        if arquivo is not None:
            primeira = (
                arquivo.getvalue()[:4096].decode("utf-8", errors="ignore").splitlines()[0]
                if arquivo.size
                else ""
            )
            separador = max([";", ",", "\t"], key=primeira.count)
            with st.spinner(f"Lendo {arquivo.name}…"):
                tabela = pd.read_csv(arquivo, sep=separador, low_memory=False)
            try:
                barra = st.progress(
                    0.0, text=f"Classificando {len(tabela):,} linhas…".replace(",", ".")
                )
                saida = seg.segmentar_lote(
                    tabela,
                    progresso=lambda fracao, texto: barra.progress(
                        fracao, text=f"{texto} · {fracao:.0%}"
                    ),
                )
                barra.empty()
            except ErroRegistro as erro:
                barra.empty()
                st.error(str(erro))
                st.stop()
            if seg.ultimo_ajuste:
                a = seg.ultimo_ajuste
                st.info(
                    f"O arquivo veio no formato da base bruta: passou por {a['regras']} regras de limpeza "
                    f"({a['antes']:,} → {a['depois']:,} linhas) antes de ser classificado.".replace(
                        ",", "."
                    )
                )
            ok = saida["segmento"].notna()
            st.write(
                f"{ok.sum():,} de {len(saida):,} linhas classificadas · ".replace(",", ".")
                + f"{int(saida['revisar'].fillna(False).sum()):,} para revisão".replace(",", ".")
            )
            if (~ok).any():
                st.warning(
                    "Linhas sem segmento, por motivo: "
                    + "; ".join(
                        f"{m} ({n})"
                        for m, n in saida.loc[~ok, "motivo"].value_counts().head(5).items()
                    )
                )
            mostrar = saida.head(1000)
            st.dataframe(mostrar)
            if len(saida) > len(mostrar):
                st.caption(
                    f"Mostrando as primeiras {len(mostrar)} linhas; o arquivo baixado tem todas."
                )
            st.download_button(
                "Baixar o resultado",
                saida.to_csv(sep=";", index=False).encode("utf-8"),
                file_name="classificados.csv",
                mime="text/csv",
            )
            st.subheader("Desvio contra a linha de base (PSI)")
            if len(saida) < 200:
                st.info(
                    f"Com {len(saida)} linhas, o PSI oscila só pelo sorteio: leia como indicativo. "
                    "Para o monitoramento, use lotes de algumas centenas de linhas."
                )
            psi = seg.psi(saida)
            st.dataframe(
                psi.to_frame().assign(
                    situacao=lambda d: pd.cut(
                        d["psi"], [-1, 0.1, 0.25, 99], labels=["estável", "atenção", "desvio"]
                    )
                )
            )

    with aba_proc:
        conferencia = ler_json(RAIZ / "reports" / "06-implantacao.json") or {}
        c = conferencia.get("conferencias", {})
        st.write(
            f"Pré-processamento reconstruído igual à saída do 03: **{'sim' if c.get('preprocessamento') else 'não'}** · "
            f"concordância com segmentos.csv: **{br(100 * c.get('concordancia', 0), 1)}%**"
        )
        arquivos = [
            "models/implantacao.json",
            "models/preprocessador.joblib",
            f"models/{info['modelo']['arquivo']}",
            "models/linha_de_base.json",
            info["base"],
            "data/processed/segmentos.csv",
            "reports/05-avaliacao.json",
        ]
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "arquivo": a,
                        "gravado em": datetime.fromtimestamp((RAIZ / a).stat().st_mtime).strftime(
                            "%d/%m/%Y %H:%M"
                        )
                        if (RAIZ / a).exists()
                        else "não existe",
                    }
                    for a in arquivos
                ]
            ),
            hide_index=True,
        )


if __name__ == "__main__":
    main()
