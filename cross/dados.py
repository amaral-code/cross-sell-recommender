"""Cestas por conta e as expansões, com o que o cliente tinha até a véspera."""
from functools import lru_cache

import pandas as pd
from novatech.config import Config
from novatech.generate import generate

ESCOLHA = (pd.Timestamp("2024-06-01"), pd.Timestamp("2025-11-30"))
TESTE = (pd.Timestamp("2025-12-01"), pd.Timestamp("2026-11-30"))
HOJE = pd.Timestamp("2026-11-30")


@lru_cache(maxsize=1)
def base() -> dict:
    d = generate(Config())
    s = d["subscriptions"].merge(d["opportunities"][["opportunity_id", "type"]], on="opportunity_id")
    s["produto"] = s["product_id"].map(d["products"].set_index("product_id")["name"])
    return {"contratos": s, "produtos": d["products"], "contas": d["accounts"].set_index("account_id")}


def produtos() -> list[str]:
    return base()["produtos"]["name"].tolist()


def plataformas() -> list[str]:
    p = base()["produtos"]
    return p.loc[p["category"] == "plataforma", "name"].tolist()


def candidatos() -> list[str]:
    return [p for p in produtos() if p not in plataformas()]


def cestas(ate: pd.Timestamp, contratos: pd.DataFrame | None = None) -> pd.DataFrame:
    """Conta x produto (verdadeiro/falso) com os contratos iniciados antes de `ate`."""
    s = base()["contratos"] if contratos is None else contratos
    s = s[s["start_date"] < ate]
    return pd.crosstab(s["account_id"], s["produto"]).reindex(columns=produtos(), fill_value=0).astype(bool)


def expansoes(inicio: pd.Timestamp, fim: pd.Timestamp) -> list[dict]:
    """Uma por compra: conta, dia, o que já tinha e o que comprou."""
    s = base()["contratos"]
    e = s[(s["type"] == "expansao") & s["start_date"].between(inicio, fim)]
    saida = []
    for (conta, dia), g in e.groupby(["account_id", "start_date"]):
        antes = s[(s["account_id"] == conta) & (s["start_date"] < dia)]
        saida.append({"conta": conta, "dia": dia, "tinha": set(antes["produto"]), "comprou": set(g["produto"])})
    return sorted(saida, key=lambda x: (x["dia"], x["conta"]))
