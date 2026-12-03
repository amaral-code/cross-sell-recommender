# Recomendação de cross-sell · NovaTech

[![CI](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/release.yml)

[English below](#english)

Qual produto o vendedor deve oferecer a seguir para cada conta? Regras de associação e filtragem colaborativa, julgadas nas expansões que aconteceram. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 18 da série.

## Problema

"Quem compra X compra Y" é fácil de achar numa base inteira. Difícil é saber se a regra se repete em cliente novo e se ela acerta a próxima compra.

## Solução

| Etapa | O que foi feito |
| --- | --- |
| Protocolo | métrica, modelos e regra de escolha [commitados antes de rodar](docs/protocolo.md) |
| Treino | em cada expansão, só o que as contas tinham até a véspera |
| Modelos | popularidade, regras (mlxtend), item a item, vizinhos e logística |
| Escolha | 65 expansões, jun/2024 a nov/2025; [commitada](docs/escolha.json) antes do teste |
| Teste | 54 expansões, dez/2025 a nov/2026 |
| Regras | 25 pares testados até nov/2025 e conferidos em 196 contas novas |

## Resultado

**1. Quatro regras se repetem em contas novas.** Dos 25 pares, 7 pareciam reais e 4 se confirmaram:

| Par | Lift até nov/2025 | Lift nas contas novas |
| --- | ---: | ---: |
| Enterprise + Suporte Premium | 2,79 | **3,54** |
| Analytics + Assistente IA | 2,48 | **2,42** |
| Automação de Marketing + API e Integrações | 2,20 | **1,75** |
| Enterprise + API e Integrações | 2,04 | **1,87** |

Em número: 80% das contas novas com Enterprise levaram Suporte Premium.

![Pares](imagens/2-pares.png)

**2. Nenhum modelo provou que escolhe melhor a próxima oferta.** O item a item venceu a escolha, mas a diferença para a popularidade cabia no ruído (+0,08; intervalo de -0,01 a 0,18). A regra do protocolo mandou ficar com a popularidade.

| MRR | Escolha | Teste |
| --- | ---: | ---: |
| item a item | **0,66** | 0,60 |
| logística | 0,65 | 0,68 |
| regras | 0,61 | 0,68 |
| sorteio | 0,60 | 0,57 |
| **popularidade (escolhida)** | 0,58 | **0,62** |
| vizinhos | 0,58 | **0,70** |

No teste, **o campeão da escolha ficou abaixo da popularidade, e um dos piores ficou em primeiro**. A vantagem dos vizinhos (+0,08; de 0,003 a 0,17) é a melhor de quatro comparações sem correção: não é motivo para trocar.

![Escolha e teste](imagens/1-escolha-e-teste.png)

**3. A popularidade também não se separa do sorteio** (+0,04; de -0,04 a 0,13). Com até 5 candidatos, o acaso já acerta o primeiro em 32%, e a popularidade em 35%.

**4. Lista para o CRM:** 385 clientes ativos com até duas ofertas, preço e a regra confirmada quando há (194 deles), em [`entregas/ofertas_por_cliente.csv`](entregas/ofertas_por_cliente.csv), com `ID_NovaTech__c`. Não foi carregada no Salesforce.

## Recomendações

1. **Usar as 4 regras confirmadas na primeira venda,** montando a proposta. É onde elas foram confirmadas.
2. **Não vender a ordem da lista como previsão.** Na expansão, ela empata com o sorteio.
3. **Testar com vendedores** (metade com a regra, metade sem), como no [projeto 13](https://github.com/amaral-code/ab-testing-campaigns), antes de automatizar.

## Limites

- **O teste não é cego:** a afinidade Analytics com Assistente IA está no README do gerador, e o [projeto 09](https://github.com/amaral-code/sql-revops-analytics) já tinha publicado Enterprise com Suporte Premium. O código que sorteia os produtos não foi relido, mas é desta mesma série.
- **65 e 54 expansões é pouco.** Uma vantagem moderada pode existir e não aparecer.
- **Up-sell de plataforma não pode ser aprendido:** nenhuma conta trocou de plataforma.
- **Juntos não é por causa:** Suporte Premium com Enterprise pode ser só efeito do porte da empresa.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI | push e pull request | ruff, testes, escolha refeita e lista refeita idêntica |
| Release | tag `v*` | refaz a lista e publica a release |
| Dependabot | todo mês | pull request de dependências, testado pelo CI |

## Como usar

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python -m cross validar              # refaz a escolha
python -m cross relatorio            # gráficos, resultados e a lista
```

---

## English

Cross-sell recommendation for NovaTech, a fictional B2B SaaS (synthetic data): association rules and simple collaborative filtering, judged on the expansions that actually happened. Project 18 of a series.

**Result.** Of 25 product pairs, 7 looked real up to Nov 2025 and 4 held on 196 new accounts (Enterprise + Premium Support, lift 3.54; Analytics + AI Assistant, 2.42; Marketing Automation + API, 1.75; Enterprise + API, 1.87). For ranking the next offer no model proved better: item-to-item won selection (MRR 0.66 vs 0.58 for popularity) but the gap fitted the noise, so the pre-committed rule kept popularity. On the 54 test expansions the selection winner fell below popularity (0.60 vs 0.62) and one of the worst came first (neighbours, 0.70). Popularity itself is not separable from random order (0.57). **The test was not blind**, and the protocol says so.

## Licença · License

MIT
