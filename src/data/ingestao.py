"""CRISP-DM 2.1 — Coleta dos dados iniciais.

Gerado pelo BEDA a partir de references/ingestao.json: para mudar as fontes, use o
formulário de ingestão do BEDA (ou edite o FONTES abaixo e tire esta marca, para o app não sobrescrever).

Para cada fonte de FONTES:

* se ela tem endereço e o arquivo ainda não está em disco, baixa (``--forcar`` baixa de novo). O arquivo é
  gravado **como a fonte o publica**, byte a byte: é a prova de origem, e nada o altera depois;
* confere o hash SHA-256 fixado e as dimensões esperadas. Se não baterem, a origem mudou: a carga falha, para
  que o fato seja registrado antes de seguir;
* registra a carga em ``data/raw/manifesto_carga.json``: origem, data do download, tamanho, hash e dimensões.

A operação é **idempotente**: rodar de novo não baixa nem duplica nada. Nenhum valor é corrigido aqui; isso é
trabalho dos notebooks 02 e 03.

Uso::

    uv run invoke ingestao               # ou: uv run python -m src.data.ingestao
    uv run python -m src.data.ingestao --forcar
"""

from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
MANIFESTO = RAIZ / "data" / "raw" / "manifesto_carga.json"

FONTES = [
    {
        "arquivo": "data/raw/202305-citibike-tripdata_1.csv",
        "url": "",
        "referencia": "Citi Bike / Lyft (2023). Citi Bike System Data, viagens de maio de 2023 (202305-citibike-tripdata). https://citibikenyc.com/system-data",
        "licenca": "Citi Bike Data License Agreement: uso livre com citação",
        "periodo": "maio de 2023",
        "linhas": 1000000,
        "colunas": 13,
        "sha256": "2238d0e9408f1615d8a4267d98261089611f1b1a05ade217e9070db94c799233",
        "leitura": {"formato": "csv", "sep": ","},
    },
]


# A mesma leitura dos notebooks do projeto (o BEDA detecta separador, decimal e codificação).
def codigo_leitura(caminho, leitura, de="../"):
    import json as _j

    alvo = _j.dumps(de + caminho)
    f = leitura.get("formato", "csv")
    cod = leitura.get("encoding") or "utf-8"
    enc = "" if cod == "utf-8" else ", encoding=" + _j.dumps(cod)
    if f == "parquet":
        return "pd.read_parquet(" + alvo + ")"
    if f == "feather":
        return "pd.read_feather(" + alvo + ")"
    if f == "excel":
        aba = leitura.get("aba")
        return "pd.read_excel(" + alvo + (", sheet_name=" + _j.dumps(aba) if aba else "") + ")"
    if f == "jsonl":
        return "pd.read_json(" + alvo + ", lines=True" + enc + ")"
    if f == "json":
        if leitura.get("chave"):
            return (
                "pd.json_normalize(pd.read_json("
                + alvo
                + ', typ="series"'
                + enc
                + ")["
                + _j.dumps(leitura["chave"])
                + "])"
            )
        if leitura.get("aninhado"):
            return "pd.json_normalize(pd.read_json(" + alvo + ', typ="series"' + enc + ").tolist())"
        return "pd.read_json(" + alvo + enc + ")"
    if f == "xml":
        return "pd.read_xml(" + alvo + ")"
    if f == "stata":
        return "pd.read_stata(" + alvo + ")"
    if f == "sas":
        return "pd.read_sas(" + alvo + ', encoding="latin-1")'
    if f == "spss":
        return "pd.read_spss(" + alvo + ")"
    partes = [alvo]
    if leitura.get("sep", ",") != ",":
        partes.append("sep=" + _j.dumps(leitura["sep"]))
    if leitura.get("decimal"):
        partes.append("decimal=" + _j.dumps(leitura["decimal"]))
    if cod != "utf-8":
        partes.append("encoding=" + _j.dumps(cod))
    return "pd.read_csv(" + ", ".join(partes) + ")"


def ler(fonte: dict, caminho: Path) -> pd.DataFrame:
    """Lê a fonte do jeito que os notebooks leem. Sem leitura detectada, o pandas descobre o separador."""
    leitura = fonte.get("leitura")
    if not leitura:
        nome = caminho.name.lower()
        if nome.endswith((".csv", ".txt", ".tsv", ".csv.gz", ".txt.gz", ".tsv.gz", ".csv.zip")):
            return pd.read_csv(caminho, sep=None, engine="python")
        leitura = {"formato": "csv"}
    relativo = caminho.relative_to(RAIZ).as_posix()
    return eval(
        codigo_leitura(relativo, leitura, de=str(RAIZ).replace("\\", "/") + "/"), {"pd": pd}
    )


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as arq:
        for bloco in iter(lambda: arq.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def baixar(url: str, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (ingestao de dados)"})
    with urllib.request.urlopen(pedido, timeout=300) as resposta, open(destino, "wb") as saida:
        for bloco in iter(lambda: resposta.read(1 << 20), b""):
            saida.write(bloco)


class FonteMudou(ValueError):
    """A fonte não bate com o que foi fixado. Guarda como ela está agora, para o manifesto e o BEDA."""

    def __init__(self, mensagem: str, hash_atual: str, forma: tuple[int, int]):
        super().__init__(mensagem)
        self.atual = {"sha256": hash_atual, "linhas": int(forma[0]), "colunas": int(forma[1])}


def conferir(fonte: dict, caminho: Path) -> tuple[str, pd.DataFrame]:
    """O hash e as dimensões contra o que o formulário fixou. Levanta FonteMudou se a fonte mudou."""
    hash_atual = sha256(caminho)
    dados = ler(fonte, caminho)
    if fonte["sha256"] and hash_atual != fonte["sha256"]:
        raise FonteMudou(
            f"o conteúdo mudou (hash {hash_atual[:12]}…, esperado {fonte['sha256'][:12]}…).",
            hash_atual,
            dados.shape,
        )
    esperado = (fonte["linhas"] or dados.shape[0], fonte["colunas"] or dados.shape[1])
    if dados.shape != esperado:
        raise FonteMudou(
            f"dimensões inesperadas {dados.shape}, esperado {esperado}.", hash_atual, dados.shape
        )
    return hash_atual, dados


def carregar(fonte: dict, anterior: dict, forcar: bool = False) -> dict:
    """Baixa (se preciso) e confere uma fonte. Devolve a entrada do manifesto; levanta erro se a origem mudou."""
    caminho = RAIZ / fonte["arquivo"]
    agora = datetime.now(UTC).isoformat(timespec="seconds")
    baixou = fonte["url"] and (forcar or not caminho.exists())
    if baixou:
        # Baixa ao lado, com outro nome, e só troca depois de conferir: se a fonte mudou (ou o download parou no
        # meio), o arquivo anterior continua sendo a camada bruta.
        novo = caminho.with_name(".baixando-" + caminho.name)
        manteve = " O arquivo anterior foi mantido." if caminho.exists() else ""
        try:
            baixar(fonte["url"], novo)
        except Exception as erro:
            novo.unlink(missing_ok=True)
            raise RuntimeError(
                f"não foi possível baixar de {fonte['url']}: {erro}.{manteve}"
            ) from erro
        try:
            hash_atual, dados = conferir(fonte, novo)
        except Exception as erro:
            novo.unlink(missing_ok=True)
            raise ValueError(
                f"a versão baixada não passou na conferência: {erro} A fonte mudou — registre o fato. "
                "Para aceitar a versão nova, ajuste o hash ou as dimensões no formulário e baixe de novo."
                + manteve
            ) from erro
        novo.replace(caminho)
    else:
        if not caminho.exists():
            raise FileNotFoundError(
                "o arquivo não existe. A fonte não tem endereço: coloque o arquivo nessa pasta "
                "(ou envie pela tela Bases de dados do BEDA)."
            )
        try:
            hash_atual, dados = conferir(fonte, caminho)
        except ValueError as erro:
            raise ValueError(
                f"{erro} A fonte mudou — registre o fato antes de prosseguir."
            ) from erro
    # Sem download novo e com o mesmo conteúdo, a data da carga continua sendo a da carga que houve.
    mesma = anterior.get("sha256") == hash_atual
    carregado_em = agora if baixou or not mesma else anterior.get("carregado_em", agora)
    return {
        "arquivo": fonte["arquivo"],
        "origem": fonte["url"] or "enviado à mão",
        "referencia": fonte["referencia"],
        "licenca": fonte["licenca"],
        "periodo": fonte["periodo"],
        "carregado_em": carregado_em,
        "conferido_em": agora,
        "bytes": caminho.stat().st_size,
        "sha256": hash_atual,
        "linhas": int(dados.shape[0]),
        "colunas": int(dados.shape[1]),
        "situacao": "ok",
    }


def executar(forcar: bool = False) -> dict:
    try:
        anteriores = {
            e["arquivo"]: e
            for e in json.loads(MANIFESTO.read_text(encoding="utf-8")).get("fontes", [])
        }
    except (OSError, ValueError, KeyError, TypeError):
        anteriores = {}
    entradas, falhas = [], []
    for fonte in FONTES:
        anterior = anteriores.get(fonte["arquivo"], {})
        try:
            entrada = carregar(fonte, anterior, forcar)
            print(
                f"✔ {fonte['arquivo']}: {entrada['linhas']:,} × {entrada['colunas']} · sha256 {entrada['sha256'][:12]}…".replace(
                    ",", "."
                )
            )
        except Exception as erro:  # uma fonte com problema não esconde as outras
            entrada = {
                **{k: v for k, v in anterior.items() if k not in ("erro", "atual")},
                "arquivo": fonte["arquivo"],
                "origem": fonte["url"] or "enviado à mão",
                "situacao": "erro",
                "erro": str(erro),
                "conferido_em": datetime.now(UTC).isoformat(timespec="seconds"),
            }
            atual = getattr(erro, "atual", None) or getattr(erro.__cause__, "atual", None)
            if atual:
                entrada["atual"] = (
                    atual  # como a fonte está agora: o que fixar para aceitar a versão nova
                )
            falhas.append(fonte["arquivo"])
            print(f"✘ {fonte['arquivo']}: {erro}")
        entradas.append(entrada)
    MANIFESTO.parent.mkdir(parents=True, exist_ok=True)
    manifesto = {"gerado_por": "src/data/ingestao.py", "fontes": entradas}
    MANIFESTO.write_text(
        json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Manifesto da carga: {MANIFESTO.relative_to(RAIZ).as_posix()}")
    if falhas:
        raise SystemExit(
            f"A ingestão falhou em {len(falhas)} de {len(FONTES)} fontes: {', '.join(falhas)}"
        )
    return manifesto


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(
            errors="replace", line_buffering=True
        )  # sem UTF-8 no terminal, um ✔ não derruba a carga
    executar(forcar="--forcar" in sys.argv[1:])
