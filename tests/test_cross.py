from functools import lru_cache
from itertools import combinations

import numpy as np
import pandas as pd
import pytest

from cross import avaliar as A
from cross import dados as D
from cross import lista as L
from cross import modelos as M
from cross import pares as P


@lru_cache
def resultado():
    return A.avaliar(D.TESTE)


def test_cada_conta_tem_uma_plataforma():
    assert (D.cestas(pd.Timestamp.max)[D.plataformas()].sum(axis=1) == 1).all()


@pytest.mark.parametrize("periodo,n", [(D.ESCOLHA, 65), (D.TESTE, 54)])
def test_expansao_compra_so_o_que_nao_tinha(periodo, n):
    e = D.expansoes(*periodo)
    assert len(e) == n
    assert all(x["comprou"] and x["tinha"] and not x["comprou"] & x["tinha"] and x["comprou"] <= set(D.candidatos()) for x in e)


def test_cesta_nao_ve_o_proprio_dia():
    for e in D.expansoes(*D.TESTE)[:10]:
        c = D.cestas(e["dia"]).loc[e["conta"]]
        assert set(c.index[c]) == e["tinha"]


def test_trocar_o_futuro_nao_muda_a_cesta():
    s = D.base()["contratos"].copy()
    antes = D.cestas(D.TESTE[0], s)
    s.loc[s["start_date"] >= D.TESTE[0], "produto"] = "Analytics"
    pd.testing.assert_frame_equal(antes, D.cestas(D.TESTE[0], s))


@pytest.mark.parametrize("nome", M.MODELOS)
def test_ordem_tem_todo_candidato_que_falta_e_so_ele(nome):
    tinha = {"NovaCRM Pro", "Analytics"}
    ordem = M.ordenar(nome, D.cestas(D.TESTE[0]), tinha, "51-200")
    assert sorted(ordem) == sorted(set(D.candidatos()) - tinha)


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_sorteio_bate_com_a_contagem(n):
    for k in range(1, n + 1):
        pos = [1 + min(c) for c in combinations(range(n), k)]
        s = A.sorteio(n, k)
        assert s["mrr"] == pytest.approx(np.mean([1 / p for p in pos]))
        assert s["acerto_1"] == pytest.approx(np.mean([p == 1 for p in pos]))
        assert s["acerto_2"] == pytest.approx(np.mean([p <= 2 for p in pos]))


def test_confianca_da_regra_na_ponta_do_lapis():
    c = D.cestas(D.TESTE[0])
    r = M.regras_de(c)
    r = r[(r["antecedents"] == {"NovaCRM Enterprise"}) & (r["consequents"] == {"Suporte Premium"})]
    e = c["NovaCRM Enterprise"]
    assert r["confidence"].item() == pytest.approx((e & c["Suporte Premium"]).sum() / e.sum())


def test_numeros_do_teste():
    m = A.resumo(resultado())["mrr"]
    assert m["popularidade"] == pytest.approx(0.615, abs=0.001)
    assert m["item a item"] == pytest.approx(0.603, abs=0.001)
    assert m["vizinhos"] == pytest.approx(0.699, abs=0.001)
    assert m["sorteio"] == pytest.approx(0.572, abs=0.001)


def test_escolha_fica_na_popularidade_se_o_intervalo_inclui_zero():
    assert A.escolhido() == "popularidade"
    r = pd.DataFrame([{"conta": i, "dia": 1, "modelo": m, "mrr": v, "acerto_1": 0, "acerto_2": 0}
                      for i in range(20) for m, v in (("popularidade", 0.2), ("regras", 0.9), ("sorteio", 0.5))])
    assert A.escolher(r)["escolhido"] == "regras"


def test_bh_na_ponta_do_lapis():
    assert P.bh(pd.Series([0.001, 0.02, 0.04, 0.9])).tolist() == [True, True, False, False]


def test_pares_do_readme():
    d, n, m = P.conferir()
    assert (n, m, len(d), d["achado"].sum(), d["confirmado"].sum()) == (366, 196, 25, 7, 4)


def test_lista():
    d = L.lista()
    assert d["ID_NovaTech__c"].is_unique and (d["Oferta_1"] != d["Oferta_2"]).all()
    s = D.base()["contratos"]
    tem = s.groupby("account_id")["produto"].agg(set)
    assert all(o not in tem[c] for c, o in zip(d["ID_NovaTech__c"], d["Oferta_1"], strict=True))
    fim = s.groupby("account_id")["end_date"].max()
    assert fim[d["ID_NovaTech__c"]].isna().all()


@pytest.mark.xfail(strict=True, reason="achado: a lista oferece pela popularidade e mostra regras ao contrário")
def test_lista_contra_a_verdade_do_gerador():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experimentos"))
    from oferta_contra_a_verdade import chance, clientes, direcao_das_regras
    x = clientes()
    d = L.lista().merge(x, left_on="ID_NovaTech__c", right_index=True)
    # a primeira oferta tem de ter chance verdadeira média de pelo menos 25% (a melhor possível é 28,9%)
    assert np.mean([chance(o, t) for o, t in zip(d["Oferta_1"], d["tem"], strict=True)]) >= 0.25
    assert direcao_das_regras()["ao_contrario"] == 0
