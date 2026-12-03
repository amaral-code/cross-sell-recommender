"""Cada modelo recebe as cestas de treino, o porte das contas e o cliente; devolve uma nota por candidato."""
import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import association_rules, fpgrowth
from sklearn.linear_model import LogisticRegression

from . import dados as D

PORTES = ["1-10", "11-50", "51-200", "201-1000", "1000+"]


def popularidade(c: pd.DataFrame, tinha: set, porte: str) -> pd.Series:
    return c[D.candidatos()].mean()


def regras_de(c: pd.DataFrame) -> pd.DataFrame:
    f = fpgrowth(c, min_support=0.03, use_colnames=True)
    r = association_rules(f, metric="lift", min_threshold=1.0)
    return r[(r["lift"] > 1) & (r["consequents"].map(len) == 1)]


def regras(c: pd.DataFrame, tinha: set, porte: str) -> pd.Series:
    r = regras_de(c)
    r = r[r["antecedents"].map(lambda a: a <= tinha)]
    return r.groupby(r["consequents"].map(lambda x: next(iter(x))))["confidence"].max().reindex(D.candidatos()).fillna(
        popularidade(c, tinha, porte))


def item_a_item(c: pd.DataFrame, tinha: set, porte: str) -> pd.Series:
    x = c.to_numpy(float)
    norma = np.sqrt((x**2).sum(0))
    cos = pd.DataFrame(x.T @ x / np.outer(norma, norma).clip(1e-12), index=c.columns, columns=c.columns)
    return cos.loc[D.candidatos(), sorted(tinha)].sum(axis=1)


def vizinhos(c: pd.DataFrame, tinha: set, porte: str, k: int = 30) -> pd.Series:
    x = c.to_numpy(float)
    eu = np.array([p in tinha for p in c.columns], float)
    cos = (x @ eu) / np.sqrt(x.sum(1) * eu.sum()).clip(1e-12)
    perto = np.argsort(-cos.round(12), kind="stable")[:k]
    return c.iloc[perto][D.candidatos()].mean()


def logistica(c: pd.DataFrame, tinha: set, porte: str) -> pd.Series:
    portes = D.base()["contas"]["company_size"].reindex(c.index)
    x = pd.concat([c.astype(float)] + [(portes == p).astype(float).rename(p) for p in PORTES], axis=1)
    eu = pd.Series([float(p in tinha or p == porte) for p in x.columns], index=x.columns)
    nota = {}
    for p in D.candidatos():
        if p in tinha:
            nota[p] = 0.0
            continue
        m = LogisticRegression(C=1.0, max_iter=2000).fit(x.drop(columns=p), c[p])
        nota[p] = m.predict_proba(eu.drop(p).to_frame().T)[0, 1]
    return pd.Series(nota)


MODELOS = {"popularidade": popularidade, "regras": regras, "item a item": item_a_item, "vizinhos": vizinhos,
           "logística": logistica}


def ordenar(nome: str, c: pd.DataFrame, tinha: set, porte: str) -> list[str]:
    """Do mais ao menos indicado, sem o que o cliente já tem; empate vai pela popularidade e depois pelo nome."""
    d = pd.DataFrame({"nota": MODELOS[nome](c, tinha, porte).round(12), "pop": popularidade(c, tinha, porte)})
    d = d[~d.index.isin(tinha)].rename_axis("produto").reset_index()
    return d.sort_values(["nota", "pop", "produto"], ascending=[False, False, True])["produto"].tolist()
