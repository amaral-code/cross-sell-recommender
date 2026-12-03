"""Duas ofertas por cliente ativo, pelo modelo escolhido, com a regra confirmada quando há uma."""
import pandas as pd

from . import avaliar as A
from . import dados as D
from . import modelos as M
from . import pares as P


def regras_confirmadas() -> list[tuple]:
    """(tem, oferecer): a regra vale nos dois sentidos, menos oferecer plataforma."""
    d = P.conferir()[0]
    d = d[d["confirmado"]]
    cand = D.candidatos()
    return [(x, y) for a, b in zip(d["a"], d["b"], strict=True) for x, y in ((a, b), (b, a)) if y in cand]


def lista() -> pd.DataFrame:
    s = D.base()["contratos"]
    s = s[(s["start_date"] <= D.HOJE) & ~(s["end_date"] <= D.HOJE)]
    c, regras, modelo = D.cestas(D.HOJE + pd.Timedelta(days=1)), regras_confirmadas(), A.escolhido()
    preco = D.base()["produtos"].set_index("name")["monthly_price"]
    linhas = []
    for conta, g in s.groupby("account_id"):
        tem = set(g["produto"])
        ordem = M.ordenar(modelo, c, tem, D.base()["contas"].loc[conta, "company_size"])
        if not ordem:
            continue
        seg = ordem[1] if len(ordem) > 1 else ""
        aplicaveis = sorted({f"{x} > {y}" for x, y in regras if x in tem and y not in tem})
        linhas.append({"ID_NovaTech__c": conta, "Oferta_1": ordem[0], "Preco_1": preco[ordem[0]], "Oferta_2": seg,
                       "Preco_2": preco[seg] if seg else "", "Regras_confirmadas": "; ".join(aplicaveis),
                       "MRR_atual": g["mrr"].sum()})
    return pd.DataFrame(linhas).sort_values(["MRR_atual", "ID_NovaTech__c"], ascending=[False, True])
