"""A lista oferece o que o cliente mais provavelmente compra?

O teste do protocolo tem só 54 expansões, e nenhum modelo se separou da popularidade. O gerador (projeto 01) sabe a
chance verdadeira de cada add-on numa expansão: base do add-on mais a afinidade de cada produto que o cliente já tem
(`novatech.opportunities.ADDON_BASE` e `AFFINITY`). Para os clientes ativos da lista do CRM, mede:
- a chance verdadeira da primeira oferta de cada modelo do protocolo, contra a melhor oferta possível;
- quantas das regras mostradas ao vendedor estão na direção em que a afinidade existe.

    python experimentos/oferta_contra_a_verdade.py      # grava resultados/oferta_contra_a_verdade.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from novatech.opportunities import ADDON_BASE, AFFINITY

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from cross import dados as D  # noqa: E402
from cross import lista as L  # noqa: E402
from cross import modelos as M  # noqa: E402


def chance(addon: str, tem: set) -> float:
    return min(ADDON_BASE[addon] + sum(v for (a, b), v in AFFINITY.items() if b == addon and a in tem), 0.95)


def clientes() -> pd.DataFrame:
    s = D.base()["contratos"]
    s = s[(s["start_date"] <= D.HOJE) & ~(s["end_date"] <= D.HOJE)]
    tem = s.groupby("account_id")["produto"].agg(set)
    porte = D.base()["contas"]["company_size"]
    return pd.DataFrame({"tem": tem, "porte": porte.reindex(tem.index)})


def primeira_oferta() -> pd.DataFrame:
    x, c, cand = clientes(), D.cestas(D.HOJE + pd.Timedelta(days=1)), D.candidatos()
    linhas = []
    for nome in M.MODELOS:
        p = []
        for tem, porte in zip(x["tem"], x["porte"], strict=True):
            ordem = M.ordenar(nome, c, tem, porte)
            if ordem:
                melhor = max(chance(a, tem) for a in cand if a not in tem)
                p.append((chance(ordem[0], tem), melhor))
        p = np.array(p)
        linhas.append({"modelo": nome, "clientes": len(p), "chance_da_oferta_1": round(float(p[:, 0].mean()), 3),
                       "melhor_possivel": round(float(p[:, 1].mean()), 3),
                       "acerta_a_melhor": int(np.isclose(p[:, 0], p[:, 1]).sum())})
    return pd.DataFrame(linhas)


def direcao_das_regras() -> dict:
    plantadas = set(AFFINITY)
    reg = L.lista()["Regras_confirmadas"].fillna("").str.split("; ").explode()
    pares = reg[reg != ""].str.split(" > ").map(tuple)
    return {"mencoes": len(pares), "na_direcao_plantada": int(pares.isin(plantadas).sum()),
            "ao_contrario": int((~pares.isin(plantadas)).sum())}


if __name__ == "__main__":
    r = primeira_oferta()
    print(r.to_string(index=False))
    print(direcao_das_regras())
    (RAIZ / "resultados").mkdir(exist_ok=True)
    r.assign(**{k: v for k, v in direcao_das_regras().items()}).to_csv(
        RAIZ / "resultados" / "oferta_contra_a_verdade.csv", index=False, lineterminator="\n")
