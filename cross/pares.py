"""Pares de produtos: achados até nov/2025 e conferidos nas contas novas do ano seguinte."""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

from . import dados as D


def primeira_compra() -> pd.DataFrame:
    """Só o que veio na primeira compra, para não misturar com a expansão."""
    s = D.base()["contratos"]
    s = s[s["start_date"] == s.groupby("account_id")["start_date"].transform("min")]
    return s


def _cesta(s: pd.DataFrame) -> pd.DataFrame:
    return D.cestas(pd.Timestamp.max, s)


def lados() -> list[tuple]:
    pl = D.plataformas()
    return [(a, b) for a, b in combinations(D.produtos(), 2) if not (a in pl and b in pl)]


def testar(c: pd.DataFrame, lado: str) -> pd.DataFrame:
    linhas = []
    for a, b in lados():
        t = [[(c[a] & c[b]).sum(), (c[a] & ~c[b]).sum()], [(~c[a] & c[b]).sum(), (~c[a] & ~c[b]).sum()]]
        juntos = t[0][0] / len(c)
        linhas.append({"a": a, "b": b, "contas": int(t[0][0]), "conf": t[0][0] / max(1, c[a].sum()),
                       "lift": juntos / (c[a].mean() * c[b].mean()), "p": fisher_exact(t, alternative=lado).pvalue})
    return pd.DataFrame(linhas)


def bh(p: pd.Series, q: float = 0.05) -> pd.Series:
    o = p.sort_values()
    ok = np.flatnonzero((o <= q * np.arange(1, len(o) + 1) / len(o)).to_numpy())
    return p <= (o.iloc[ok[-1]] if len(ok) else -1)


def conferir() -> tuple[pd.DataFrame, int, int]:
    s = primeira_compra()
    nova = s["start_date"] >= D.TESTE[0]
    # até nov/2025 entra tudo o que a conta comprou, como no protocolo
    tudo = D.base()["contratos"]
    antigas = s.loc[~nova, "account_id"]
    treino = D.cestas(D.TESTE[0], tudo[tudo["account_id"].isin(antigas)])
    teste = _cesta(s[nova & (s["start_date"] <= D.TESTE[1])])
    d = testar(treino, "two-sided")
    d["achado"] = bh(d["p"]) & (d["lift"] > 1)
    f = testar(teste, "greater").add_suffix("_novo")
    d = pd.concat([d, f[["contas_novo", "conf_novo", "lift_novo", "p_novo"]]], axis=1)
    d["confirmado"] = d["achado"] & (d["lift_novo"] > 1) & (d["p_novo"] < 0.05)
    return d, len(treino), len(teste)
