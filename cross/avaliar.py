"""Backtest nas expansões, escolha do modelo e teste."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import dados as D
from . import modelos as M

ESCOLHIDO = Path(__file__).parents[1] / "docs" / "escolha.json"


def sorteio(n: int, k: int) -> dict:
    """Esperança exata para k comprados entre n candidatos, em ordem ao acaso: a melhor posição é o mínimo."""
    from math import comb
    pos = {i: comb(n - i, k - 1) / comb(n, k) for i in range(1, n - k + 2)}
    return {"mrr": sum(p / i for i, p in pos.items()), "acerto_1": pos[1], "acerto_2": pos[1] + pos.get(2, 0)}


def avaliar(periodo: tuple) -> pd.DataFrame:
    """Uma linha por expansão e modelo."""
    linhas = []
    for e in D.expansoes(*periodo):
        c = D.cestas(e["dia"])
        porte = D.base()["contas"].loc[e["conta"], "company_size"]
        for nome in M.MODELOS:
            ordem = M.ordenar(nome, c, e["tinha"], porte)
            pos = 1 + min(ordem.index(p) for p in e["comprou"])
            linhas.append({"conta": e["conta"], "dia": e["dia"], "modelo": nome, "mrr": 1 / pos,
                           "acerto_1": float(pos == 1), "acerto_2": float(pos <= 2)})
        linhas.append({"conta": e["conta"], "dia": e["dia"], "modelo": "sorteio"} | sorteio(len(ordem), len(e["comprou"])))
    return pd.DataFrame(linhas)


def resumo(r: pd.DataFrame) -> pd.DataFrame:
    return r.groupby("modelo")[["mrr", "acerto_1", "acerto_2"]].mean().sort_values("mrr", ascending=False)


def diferenca(r: pd.DataFrame, nome: str, contra: str = "popularidade", sorteios: int = 2000) -> tuple:
    """MRR de `nome` menos o de `contra`, com intervalo de 95% por bootstrap das contas."""
    t = r.pivot_table(index=["conta", "dia"], columns="modelo", values="mrr")
    d = t[nome] - t[contra]
    soma, n = d.groupby("conta").sum().to_numpy(), d.groupby("conta").size().to_numpy()
    ix = np.random.default_rng(18).integers(0, len(n), (sorteios, len(n)))
    b = soma[ix].sum(1) / n[ix].sum(1)
    return float(d.mean()), float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))


def escolher(r: pd.DataFrame) -> dict:
    s = resumo(r).drop(index="sorteio")
    melhor = s.index[0]
    dif = diferenca(r, melhor) if melhor != "popularidade" else (0.0, 0.0, 0.0)
    return {"melhor": melhor, "escolhido": melhor if dif[1] > 0 else "popularidade",
            "diferenca": [round(v, 3) for v in dif], "mrr": s["mrr"].round(3).to_dict(), "expansoes": len(r) // (len(M.MODELOS) + 1)}


def escolhido() -> str:
    return json.loads(ESCOLHIDO.read_text(encoding="utf-8"))["escolhido"]
