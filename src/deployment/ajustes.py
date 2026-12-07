"""Regras de limpeza aplicadas também aos registros novos.

Gerado pelo BEDA a partir do formulário de regras de limpeza (references/regras-limpeza.json): só as
regras ativas marcadas com "Aplicar também a registros novos na aplicação". São as mesmas do notebook 02,
na mesma ordem; a aplicação as usa quando recebe um arquivo no formato da base bruta. Para mudar uma
regra, use o formulário: este arquivo é regravado a cada gravação.
"""

from __future__ import annotations

import numpy as np  # noqa: F401 — as regras escritas à mão podem usar
import pandas as pd


class ErroAjuste(ValueError):
    """Uma regra de limpeza falhou nos registros novos."""


def _ajuste_1(df: pd.DataFrame) -> pd.DataFrame:
    # started_at em data
    df["started_at"] = pd.to_datetime(
        df["started_at"],
        errors="coerce",
        format="mixed",
        dayfirst=df["started_at"].astype(str).str.match(r"\d{4}").mean() < 0.5,
    )
    return df


def _ajuste_2(df: pd.DataFrame) -> pd.DataFrame:
    # ended_at em data
    df["ended_at"] = pd.to_datetime(
        df["ended_at"],
        errors="coerce",
        format="mixed",
        dayfirst=df["ended_at"].astype(str).str.match(r"\d{4}").mean() < 0.5,
    )
    return df


def _ajuste_3(df: pd.DataFrame) -> pd.DataFrame:
    # Remover viagens sem origem ou sem destino
    mascara = df["end_lat"].isna() | df["start_lat"].isna() | df["end_station_id"].isna()
    df = df[~mascara]
    return df


def _ajuste_4(df: pd.DataFrame) -> pd.DataFrame:
    # Duração da viagem em minutos
    df["duracao_min"] = (df["ended_at"] - df["started_at"]).dt.total_seconds() / 60
    return df


def _ajuste_5(df: pd.DataFrame) -> pd.DataFrame:
    # Remover viagens inválidas ou fora do período
    mascara = (
        (df["duracao_min"] < 1) | (df["duracao_min"] > 180) | (df["started_at"] < "2023-05-01")
    )
    df = df[~mascara]
    return df


def _ajuste_6(df: pd.DataFrame) -> pd.DataFrame:
    # Variáveis de uso: quando, quanto e como

    # QUANDO: hora e dia da semana da retirada
    df["hora"] = df["started_at"].dt.hour
    df["dia_semana"] = df["started_at"].dt.dayofweek  # 0 = segunda ... 6 = domingo
    df["fim_de_semana"] = (df["dia_semana"] >= 5).astype(int)
    # a hora é cíclica (23h fica ao lado de 0h): seno e cosseno no círculo de 24 h
    hora_decimal = df["hora"] + df["started_at"].dt.minute / 60
    df["hora_sin"] = np.sin(2 * np.pi * hora_decimal / 24)
    df["hora_cos"] = np.cos(2 * np.pi * hora_decimal / 24)

    # QUANTO: distância em linha reta (haversine) entre retirada e devolução, em km
    la1, lo1, la2, lo2 = (
        np.radians(df[c]) for c in ["start_lat", "start_lng", "end_lat", "end_lng"]
    )
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    df["distancia_km"] = 2 * 6371 * np.arcsin(np.sqrt(a))

    # COMO: devolvida na mesma estação (passeio de ida e volta), velocidade média e tipo de bicicleta
    df["ida_e_volta"] = (df["start_station_name"] == df["end_station_name"]).astype(int)
    df["velocidade_kmh"] = (df["distancia_km"] / (df["duracao_min"] / 60)).clip(upper=40)
    df["eletrica"] = (df["rideable_type"] == "electric_bike").astype(int)

    # duração e distância têm cauda longa à direita: o log evita que poucas viagens longas dominem a distância do k-means
    df["log_duracao"] = np.log(df["duracao_min"])
    df["log_distancia"] = np.log1p(df["distancia_km"])
    return df


REGRAS = [
    ("started_at em data", _ajuste_1),
    ("ended_at em data", _ajuste_2),
    ("Remover viagens sem origem ou sem destino", _ajuste_3),
    ("Duração da viagem em minutos", _ajuste_4),
    ("Remover viagens inválidas ou fora do período", _ajuste_5),
    ("Variáveis de uso: quando, quanto e como", _ajuste_6),
]


def ajustar(df: pd.DataFrame, progresso=None) -> pd.DataFrame:
    """Aplica as regras, na ordem do notebook 02. A regra que falha diz o nome e o motivo.

    `progresso(fracao, texto)`, se informado, é chamado antes de cada regra.
    """
    df = df.copy()
    for n, (titulo, regra) in enumerate(REGRAS):
        if progresso:
            progresso(n / len(REGRAS), f"Regra de limpeza {n + 1} de {len(REGRAS)}: {titulo}")
        try:
            df = regra(df)
        except Exception as erro:  # noqa: BLE001 — qualquer falha vira uma mensagem com o nome da regra
            raise ErroAjuste(
                f"A regra de limpeza “{titulo}” falhou nos registros novos ({type(erro).__name__}: {erro}). "
                "Se ela só vale para a base de treino, desmarque “Aplicar também a registros novos na "
                "aplicação” no formulário de limpeza."
            ) from None
    return df
