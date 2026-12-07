"""Classifica registros novos nos segmentos do modelo.

Gerado pelo BEDA a partir do formulário de implantação. Lê o que o notebook 06 grava em models/
(implantacao.json, preprocessador.joblib e o modelo do 04-0) e a base tratada, que serve para completar
um registro informado pela metade. O notebook 06 e a aplicação (app.py) usam este mesmo código.
"""

from __future__ import annotations

import inspect
import json
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

warnings.filterwarnings("ignore")  # avisos de versão do scikit-learn ao reler o modelo

try:  # as regras de limpeza que valem também para os registros novos (ajustes.py, gravado junto)
    from .ajustes import REGRAS as REGRAS_LIMPEZA
    from .ajustes import ErroAjuste, ajustar
except ImportError:
    try:
        from ajustes import REGRAS as REGRAS_LIMPEZA
        from ajustes import ErroAjuste, ajustar
    except ImportError:
        REGRAS_LIMPEZA, ErroAjuste, ajustar = [], ValueError, None

RAIZ = Path(__file__).resolve().parents[2]


class ErroRegistro(ValueError):
    """Registro que não pode ser classificado, com o motivo."""


class Segmentador:
    def __init__(self, raiz: Path | str = RAIZ):
        self.raiz = Path(raiz)
        modelos = self.raiz / "models"
        self.info = json.loads((modelos / "implantacao.json").read_text(encoding="utf-8"))
        self.preprocessador = joblib.load(
            modelos / "preprocessador.joblib"
        )  # o do 03, refeito no 06
        try:
            self.modelo = joblib.load(
                modelos / self.info["modelo"]["arquivo"]
            )  # o vencedor do 04-0
        except Exception:  # noqa: BLE001 — k-medianas e k-medoides só carregam onde a classe existe
            self.modelo = None
        self.usa_predict = bool(self.info["usar_predict"]) and hasattr(self.modelo, "predict")
        base = pd.read_csv(self.raiz / self.info["base"], sep=";")
        base.columns = [str(c) for c in base.columns]
        self.base = base[self.info["colunas"]]  # só as colunas que o pré-processamento recebe
        self.numerica = {
            c: pd.api.types.is_numeric_dtype(self.base[c])
            and c not in self.info["ordinais"]
            and c not in self.info["nominais"]
            for c in self.base.columns
        }
        self.datas = set(self.info["datas"])  # datas: qualquer data válida, não só as da base
        self.amplitude = (
            self.base.max(numeric_only=True) - self.base.min(numeric_only=True)
        ).replace(0, 1)
        self.centroides = np.array(self.info["centroides"], dtype=float)
        self.rotulos = list(self.info["rotulos"])
        self.nomes = {int(k): v for k, v in self.info["nomes"].items()}
        self.ultimo_ajuste: dict | None = None  # o que ajustar_bruta fez no último lote

    # ------------------------------------------------------------------ entrada
    def opcoes(self, coluna: str) -> list:
        """Os valores válidos de uma coluna categórica (a escala, se for ordinal)."""
        if coluna in self.info["niveis"]:
            return list(self.info["niveis"][coluna])
        return sorted(self.base[coluna].dropna().unique().tolist(), key=str)

    def validar(self, registro: dict) -> dict:
        """Confere colunas e valores; devolve o registro com os números já convertidos."""
        limpo = {}
        for coluna, valor in registro.items():
            if (
                valor is None
                or (isinstance(valor, float) and np.isnan(valor))
                or str(valor).strip() == ""
            ):
                continue  # não informado: vem do registro mais parecido
            if coluna not in self.base.columns:
                raise ErroRegistro(
                    f"A coluna {coluna!r} não entra no modelo. Válidas: {list(self.base.columns)}"
                )
            if coluna in self.datas:
                if pd.isna(
                    pd.to_datetime(
                        str(valor), errors="coerce", dayfirst=not str(valor)[:4].isdigit()
                    )
                ):
                    raise ErroRegistro(f"{coluna}: {valor!r} não é uma data (use dd/mm/aaaa)")
                limpo[coluna] = str(valor)
            elif self.numerica[coluna]:
                try:
                    limpo[coluna] = float(str(valor).replace(",", "."))
                except ValueError:
                    raise ErroRegistro(f"{coluna}: {valor!r} não é um número") from None
            else:
                validos = {str(v): v for v in self.opcoes(coluna)}
                achado = validos.get(str(valor))
                if achado is None:  # 3.0 lido de um CSV vale o nível 3
                    try:
                        achado = next(
                            (
                                v
                                for v in validos.values()
                                if isinstance(v, (int, float, np.number))
                                and float(v) == float(str(valor).replace(",", "."))
                            ),
                            None,
                        )
                    except ValueError:
                        achado = None
                if achado is None:
                    raise ErroRegistro(
                        f"{coluna}: {valor!r} não existe na base. Válidos: {list(validos)[:30]}"
                    )
                limpo[coluna] = achado
        return limpo

    def mais_parecido(self, registro: dict) -> pd.Series:
        """O registro da base com as mesmas categorias informadas e os números mais próximos."""
        candidatos = self.base
        for coluna, valor in registro.items():
            if not self.numerica[coluna] and coluna not in self.datas:
                serie = candidatos[coluna]
                if pd.api.types.is_numeric_dtype(serie) and isinstance(
                    valor, (int, float, np.number)
                ):
                    candidatos = candidatos[
                        serie == valor
                    ]  # escala numérica: 3 e 3.0 são o mesmo nível
                else:
                    candidatos = candidatos[serie.astype(str) == str(valor)]
        if candidatos.empty:
            raise ErroRegistro(f"Nenhum registro da base combina estas categorias: {registro}")
        informadas = [c for c in registro if self.numerica[c]]
        if not informadas:
            return candidatos.iloc[0]
        diferenca = (
            (candidatos[informadas] - pd.Series(registro)[informadas].astype(float)).abs()
            / self.amplitude[informadas]
        ).sum(axis=1)
        return candidatos.loc[diferenca.idxmin()]

    def completar(self, registros: list[dict]) -> pd.DataFrame:
        """Cada registro, completado pelo mais parecido da base, com os tipos da base."""
        linhas = []
        for r in registros:
            r = self.validar(r)
            linhas.append({**self.mais_parecido(r).to_dict(), **r})
        dados = pd.DataFrame(linhas, columns=self.base.columns)
        for coluna, tipo in self.base.dtypes.items():
            try:
                dados[coluna] = dados[coluna].astype(tipo)
            except (ValueError, TypeError):
                pass
        return dados

    # ------------------------------------------------------------------ transformação
    def transformar(self, dados: pd.DataFrame) -> np.ndarray:
        """As mesmas regras do notebook 03, e as colunas que o 04-0 usou."""
        dados = dados.copy()
        for coluna in self.info["datas"]:  # datas viram ano e mês, como no 03
            texto = dados[coluna].astype(str)
            datas = pd.to_datetime(
                texto,
                errors="coerce",
                format="mixed",
                dayfirst=texto.str.match(r"\d{4}").mean() < 0.5,
            )
            dados[f"{coluna}_ano"], dados[f"{coluna}_mes"] = datas.dt.year, datas.dt.month
        for coluna in self.info["numericas"]:
            if pd.api.types.is_bool_dtype(dados[coluna]):
                dados[coluna] = dados[coluna].astype(int)
        for coluna, niveis in self.info["niveis"].items():  # ordinais: a posição na escala
            codigos = pd.Categorical(dados[coluna], categories=niveis, ordered=True).codes
            if (codigos < 0).any():
                raise ErroRegistro(f"{coluna}: valor fora da escala. Use um destes: {niveis}")
            dados[coluna] = codigos
        nominais = self.info["nominais"]
        dados[nominais] = dados[nominais].astype(str)
        X = self.preprocessador.transform(dados)
        return X[self.info["colunas_modelo"]].to_numpy(dtype=float)

    # ------------------------------------------------------------------ atribuição
    def atribuir(self, X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Rótulo, distância a cada centro e a razão de fronteira de cada linha."""
        distancias = cdist(X, self.centroides, self.info["metrica"])  # a mesma régua do modelo
        if self.usa_predict:
            rotulos = np.asarray(self.modelo.predict(X))
        else:
            rotulos = np.array(self.rotulos)[distancias.argmin(axis=1)]
        posicao = np.array(
            [
                self.rotulos.index(r) if r in self.rotulos else distancias[i].argmin()
                for i, r in enumerate(rotulos)
            ]
        )
        propria = distancias[np.arange(len(X)), posicao]
        outras = distancias.copy()
        outras[np.arange(len(X)), posicao] = np.inf
        razao = propria / np.maximum(outras.min(axis=1), 1e-12)  # perto de 1: entre dois segmentos
        return rotulos, distancias, razao

    def segmentar(self, registros: list[dict]) -> pd.DataFrame:
        """Classifica uma lista de registros (dicionários com as colunas da base tratada)."""
        dados = self.completar(registros)
        rotulos, _, razao = self.atribuir(self.transformar(dados))
        return dados.assign(
            segmento=[self.nomes.get(int(r), "Sem segmento") for r in rotulos],
            razao_fronteira=np.round(razao, 3),
            revisar=razao >= self.info["corte_fronteira"],
        )

    def parece_bruta(self, tabela: pd.DataFrame) -> bool:
        """O arquivo tem ao menos metade das colunas do dicionário (a base bruta) e falta coluna do modelo."""
        recebidas = {str(c) for c in tabela.columns}
        if set(self.base.columns) <= recebidas:
            return False
        dicionario = self.raiz / "data" / "processed" / "dicionario.csv"
        if not dicionario.exists():
            return False
        brutas = set(pd.read_csv(dicionario, sep=";")["variavel"].astype(str))
        return len(brutas & recebidas) >= max(2, len(brutas) // 2)

    def ajustar_bruta(self, tabela: pd.DataFrame, progresso=None) -> pd.DataFrame:
        """Passa o arquivo no formato da base bruta pelas regras de limpeza marcadas para registros novos."""
        self.ultimo_ajuste = None
        if ajustar is None or not REGRAS_LIMPEZA or not self.parece_bruta(tabela):
            return tabela
        antes = len(tabela)
        try:
            if progresso and "progresso" in inspect.signature(ajustar).parameters:
                tabela = ajustar(tabela, progresso=progresso)
            else:
                tabela = ajustar(tabela)
        except ErroAjuste as erro:
            raise ErroRegistro(str(erro)) from None
        self.ultimo_ajuste = {"regras": len(REGRAS_LIMPEZA), "antes": antes, "depois": len(tabela)}
        return tabela

    def conferir_colunas(self, tabela: pd.DataFrame) -> None:
        """Recusa o arquivo que não traz nenhuma coluna do modelo, em vez de classificar tudo às cegas."""
        recebidas = [str(c) for c in tabela.columns]
        if any(c in recebidas for c in self.base.columns):
            return
        motivo = (
            f"O arquivo não tem nenhuma coluna que o modelo usa. Esperadas: {list(self.base.columns)}; "
            f"recebidas: {recebidas[:15]}."
        )
        if self.parece_bruta(tabela):
            motivo += (
                " Ele parece a base bruta: o modelo classifica registros da base tratada, que sai das "
                "regras de limpeza (notebook 02). Marque no formulário de limpeza as regras que valem "
                "também para registros novos, ou passe o arquivo pelo notebook 02 antes de classificar."
            )
        raise ErroRegistro(motivo)

    def segmentar_lote(
        self, tabela: pd.DataFrame, bloco: int = 50_000, progresso=None
    ) -> pd.DataFrame:
        """Classifica a tabela inteira: a linha com erro sai sem segmento e com o motivo, sem derrubar o lote.

        As linhas com todas as colunas do modelo vão direto, em blocos; só as incompletas são completadas
        pelo registro mais parecido da base, uma a uma. `progresso(fracao, texto)`, se informado, recebe o
        andamento de 0 a 1 (para uma barra de progresso na aplicação).
        """

        def etapa(inicio: float, fim: float):
            if progresso is None:
                return lambda fracao, texto: None
            return lambda fracao, texto: progresso(
                min(1.0, inicio + (fim - inicio) * fracao), texto
            )

        tabela.columns = [str(c) for c in tabela.columns]
        bruta = ajustar is not None and REGRAS_LIMPEZA and self.parece_bruta(tabela)
        corte = 0.3 if bruta else 0.0  # parte da barra que fica com as regras de limpeza
        tabela = self.ajustar_bruta(tabela, etapa(0.0, corte)).reset_index(drop=True)
        self.conferir_colunas(tabela)
        colunas = [c for c in self.base.columns if c in tabela.columns]
        motivo = pd.Series("", index=tabela.index, dtype=object)
        completos, incompletos = {}, {}
        avisar = etapa(corte, corte + (0.85 - corte) * 0.7)
        total, passo = len(tabela), max(1, len(tabela) // 100)
        for n, (i, registro) in enumerate(zip(tabela.index, tabela[colunas].to_dict("records"))):
            if n % passo == 0:
                avisar(
                    n / max(total, 1), f"Conferindo as linhas: {n:,} de {total:,}".replace(",", ".")
                )
            try:
                limpo = self.validar(registro)
            except ErroRegistro as erro:
                motivo[i] = str(erro)
                continue
            if not limpo:
                motivo[i] = "linha sem valor em nenhuma coluna do modelo"
            elif len(limpo) == len(self.base.columns):
                completos[i] = limpo
            else:
                incompletos[i] = limpo
        dados = pd.DataFrame.from_dict(completos, orient="index", columns=self.base.columns)
        avisar = etapa(corte + (0.85 - corte) * 0.7, 0.85)
        faltam, passo = len(incompletos), max(1, len(incompletos) // 50)
        for n, (i, limpo) in enumerate(incompletos.items()):
            if n % passo == 0:
                avisar(
                    n / faltam,
                    f"Completando linhas incompletas: {n:,} de {faltam:,}".replace(",", "."),
                )
            try:
                dados.loc[i] = self.completar([limpo]).iloc[0]
            except ErroRegistro as erro:
                motivo[i] = str(erro)
        dados = dados.sort_index()
        for coluna, tipo in self.base.dtypes.items():
            try:
                dados[coluna] = dados[coluna].astype(tipo)
            except (ValueError, TypeError):
                pass
        segmento = pd.Series(None, index=tabela.index, dtype=object)
        razao = pd.Series(np.nan, index=tabela.index)
        avisar = etapa(0.85, 1.0)
        for inicio in range(0, len(dados), bloco):
            avisar(
                inicio / max(len(dados), 1),
                f"Atribuindo os segmentos: {inicio:,} de {len(dados):,}".replace(",", "."),
            )
            parte = dados.iloc[inicio : inicio + bloco]
            try:
                rotulos, _, r = self.atribuir(self.transformar(parte))
            except (ErroRegistro, ValueError) as erro:
                motivo[parte.index] = str(erro)
                continue
            segmento[parte.index] = [self.nomes.get(int(x), "Sem segmento") for x in rotulos]
            razao[parte.index] = np.round(r, 3)
        revisar = (razao >= self.info["corte_fronteira"]).where(razao.notna())
        avisar(1.0, "Pronto")
        return tabela.assign(
            segmento=segmento, razao_fronteira=razao, revisar=revisar, motivo=motivo
        )

    # ------------------------------------------------------------------ monitoramento
    def psi(self, tabela: pd.DataFrame) -> pd.Series:
        """Desvio de cada atributo contra a linha de base do 06 (PSI): ≥ 0,1 atenção, ≥ 0,25 desvio.

        Com poucas linhas (menos de ~200), o PSI oscila só pelo sorteio: uma faixa vazia já soma perto de 0,7.
        """
        base = json.loads((self.raiz / "models" / "linha_de_base.json").read_text(encoding="utf-8"))
        resultado = {}
        for coluna, ref in base["atributos"].items():
            if coluna not in tabela.columns:
                continue
            serie = tabela[coluna].dropna()
            if serie.empty:
                continue
            if ref["tipo"] == "numerica":
                cortes = [-np.inf, *ref["cortes"], np.inf]
                atual = (
                    pd.cut(pd.to_numeric(serie, errors="coerce").dropna(), cortes)
                    .value_counts(normalize=True, sort=False)
                    .to_numpy()
                )
                esperado = np.array(ref["proporcoes"])
            else:
                cats = list(ref["proporcoes"])
                atual = (
                    serie.astype(str)
                    .value_counts(normalize=True)
                    .reindex(cats, fill_value=0)
                    .to_numpy()
                )
                esperado = np.array([ref["proporcoes"][c] for c in cats])
            atual, esperado = np.clip(atual, 1e-3, None), np.clip(esperado, 1e-3, None)
            resultado[coluna] = float(((atual - esperado) * np.log(atual / esperado)).sum())
        return pd.Series(resultado, name="psi").sort_values(ascending=False)
