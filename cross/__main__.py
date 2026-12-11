"""python -m cross validar | relatorio"""
import json
import sys
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from . import avaliar as A
from . import dados as D
from . import lista as L
from . import modelos as M
from . import pares as P

RAIZ = Path(__file__).parents[1]
AZUL, CINZA, VERMELHO = "#2A6FDB", "#9AA5B1", "#C8372D"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10})


def _v(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def _md(d: pd.DataFrame, casas: int = 3) -> str:
    def fmt(v):
        return _v(v, casas) if isinstance(v, float) else {True: "sim", False: "não"}.get(v, str(v)) if isinstance(v, bool) else str(v)
    linhas = ["| " + " | ".join(map(str, d.columns)) + " |", "| " + " | ".join("---" for _ in d.columns) + " |"]
    return "\n".join(linhas + ["| " + " | ".join(map(fmt, r)) + " |" for r in d.itertuples(index=False, name=None)])


def validar():
    novo = A.escolher(A.avaliar(D.ESCOLHA))
    assert novo == json.loads(A.ESCOLHIDO.read_text(encoding="utf-8")), novo
    print("a escolha refeita é a mesma:", novo["escolhido"])


def _troca(a, b):
    fig, ax = plt.subplots(figsize=(8, 4.4))
    # rótulos da direita afastados para não se sobrepor; a linha segue no valor exato
    y, ult = {}, -1.0
    for m in b.sort_values().index:
        ult = y[m] = max(b[m], ult + 0.009)
    for m in b.index:
        cor = {"popularidade": AZUL, "item a item": VERMELHO, "vizinhos": VERMELHO}.get(m, CINZA)
        ax.plot([0, 1], [a[m], b[m]], marker="o", color=cor, lw=2, ls="--" if m == "sorteio" else "-")
        ax.text(1.03, y[m], f"{m} {_v(b[m])}", va="center", color=cor)
        ax.text(-0.03, a[m], _v(a[m]), va="center", ha="right", color=cor)
    ax.set_xticks([0, 1], ["escolha\n(jun/2024 a nov/2025)", "teste\n(dez/2025 a nov/2026)"])
    ax.set(xlim=(-0.2, 1.5), ylabel="posição recíproca média (MRR)")
    ax.set_title("O melhor da escolha perdeu no teste, e um dos piores ganhou", loc="left", weight="bold")
    fig.savefig(RAIZ / "imagens" / "1-escolha-e-teste.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def _pares(d):
    d = d[d["achado"]].sort_values("lift")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    nomes = [f"{a} + {b}" for a, b in zip(d["a"], d["b"], strict=True)]
    for i, (x, n, ok) in enumerate(zip(d["lift"], d["lift_novo"], d["confirmado"], strict=True)):
        cor = AZUL if ok else VERMELHO
        ax.plot([x, n], [i, i], color=cor, lw=1.5)
        ax.scatter([x], [i], color=CINZA, zorder=3)
        ax.scatter([n], [i], color=cor, zorder=3)
    ax.axvline(1, color="#333", lw=1, ls=":")
    ax.set_yticks(range(len(d)), nomes)
    ax.set_xlabel("lift: cinza até nov/2025; azul confirmado e vermelho não confirmado nas contas novas")
    ax.set_title(f"{d['confirmado'].sum()} dos {len(d)} pares se repetem nas contas do ano seguinte", loc="left", weight="bold")
    fig.savefig(RAIZ / "imagens" / "2-pares.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def relatorio():
    esc, tes = A.avaliar(D.ESCOLHA), A.avaliar(D.TESTE)
    s = [f"# Resultados\n\nGerado por `python -m cross relatorio`. Modelo escolhido: **{A.escolhido()}**.\n"]
    for nome, r in (("Escolha", esc), ("Teste", tes)):
        t = A.resumo(r)
        dif = pd.DataFrame({m: A.diferenca(r, m) for m in t.index}, index=["dif_popularidade", "ic_min", "ic_max"]).T
        s.append(f"## {nome}: {r.groupby(['conta', 'dia']).ngroups} expansões\n\n"
                 + _md(t.join(dif).rename_axis("modelo").reset_index()) + "\n")
    d, n, m = P.conferir()
    achados = d[d["achado"]].sort_values("lift", ascending=False)
    s.append(f"## Pares\n\n{n} contas até nov/2025 e {m} novas. Achados {len(achados)} de {len(d)} pares; "
             f"confirmados {achados['confirmado'].sum()}.\n\n"
             + _md(achados[["a", "b", "contas", "conf", "lift", "contas_novo", "conf_novo", "lift_novo", "p_novo", "confirmado"]]) + "\n")
    lista = L.lista()
    s.append(f"## Lista\n\n{len(lista)} clientes ativos com oferta, ordenada pelo {L.MODELO_DA_LISTA} (desvio 1 em docs/decisoes.md); "
             f"{(lista['Regras_confirmadas'] != '').sum()} com regra confirmada, no sentido em que ela vale.\n")
    for p in ("docs", "imagens", "entregas"):
        (RAIZ / p).mkdir(exist_ok=True)
    (RAIZ / "docs" / "resultados.md").write_text("\n".join(s), encoding="utf-8", newline="\n")
    lista.to_csv(RAIZ / "entregas" / "ofertas_por_cliente.csv", index=False, lineterminator="\n")
    _troca(A.resumo(esc)["mrr"], A.resumo(tes)["mrr"])
    _pares(d)


if __name__ == "__main__":
    assert set(M.MODELOS) and len(sys.argv) == 2, __doc__
    {"validar": validar, "relatorio": relatorio}[sys.argv[1]]()
