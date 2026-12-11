"""Duas ofertas por cliente ativo, com a regra confirmada quando há uma, no sentido em que ela vale."""
import pandas as pd
from scipy.stats import fisher_exact

from . import dados as D
from . import modelos as M
from . import pares as P

# A escolha do protocolo (docs/escolha.json) ficou com a popularidade: com 65 expansões, a vantagem do item a item
# (+0,08 de MRR) cabia no ruído. Contra a chance verdadeira do gerador, nos 385 clientes da lista, a primeira oferta da
# popularidade tem 15,8% de chance e a do item a item, 27,0% (a melhor possível, 28,9%). A lista usa o item a item
# (desvio 1 em docs/decisoes.md); a escolha gravada não muda (experimentos/oferta_contra_a_verdade.py).
MODELO_DA_LISTA = "item a item"
P_DA_DIRECAO = 0.05


def direcao(x: str, y: str, ate: pd.Timestamp) -> float:
    """p unilateral (Fisher) de quem tem x comprar mais y numa expansão do que quem não tem, até `ate`."""
    e = [ev for ev in D.expansoes(pd.Timestamp("2000-01-01"), ate) if y not in ev["tinha"]]
    com = [y in ev["comprou"] for ev in e if x in ev["tinha"]]
    sem = [y in ev["comprou"] for ev in e if x not in ev["tinha"]]
    tabela = [[sum(com), len(com) - sum(com)], [sum(sem), len(sem) - sum(sem)]]
    return float(fisher_exact(tabela, alternative="greater")[1])


def regras_confirmadas() -> list[tuple]:
    """(tem, oferecer). O lift é simétrico, a afinidade não: entre dois add-ons, a regra só vale no sentido em que as
    expansões mostram efeito (p < P_DA_DIRECAO). De plataforma para add-on há um sentido só."""
    d = P.conferir()[0]
    d = d[d["confirmado"]]
    cand = D.candidatos()
    saida = []
    for a, b in zip(d["a"], d["b"], strict=True):
        sentidos = [(x, y) for x, y in ((a, b), (b, a)) if y in cand]
        if len(sentidos) == 2:
            sentidos = [(x, y) for x, y in sentidos if direcao(x, y, D.HOJE) < P_DA_DIRECAO]
        saida += sentidos
    return saida


def lista() -> pd.DataFrame:
    s = D.base()["contratos"]
    s = s[(s["start_date"] <= D.HOJE) & ~(s["end_date"] <= D.HOJE)]
    c, regras, modelo = D.cestas(D.HOJE + pd.Timedelta(days=1)), regras_confirmadas(), MODELO_DA_LISTA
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
