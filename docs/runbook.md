# Runbook

## Rodar

```bash
pytest -q                                      # 21 testes (cerca de 1 min)
python -m cross validar                        # refaz a escolha nas 65 expansões e confere docs/escolha.json
python -m cross relatorio                      # gráficos, docs/resultados.md e entregas/ofertas_por_cliente.csv
python experimentos/oferta_contra_a_verdade.py # os 5 modelos contra a chance verdadeira do gerador
```

## Todo mês

1. Gere a lista com o mês fechado: o que cada cliente tem muda a oferta.
2. Mostre ao vendedor a regra só no sentido em que ela vale (a coluna `Regras_confirmadas` já vem assim).
3. Registre se a oferta foi feita e se virou venda. Sem esse registro, não há como saber se a lista ajuda.

## Algo mudou

| Sintoma | O que fazer |
| --- | --- |
| Uma regra sumiu da lista | o p do sentido passou de 0,05 com as expansões novas; veja `direcao()` antes de forçar |
| Produto novo no catálogo | entra como candidato sozinho; as regras dele só aparecem depois de confirmadas em contas novas |
| `validar` mudou de escolha | o protocolo mudou de modelo; confira se a lista deve acompanhar |
