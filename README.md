# Recomendação de cross-sell · NovaTech

[![CI](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/release.yml)

[English](README.en.md)

Qual produto o vendedor deve oferecer a seguir para cada conta? Regras de associação e filtragem colaborativa, julgadas nas expansões que aconteceram. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 18 da série.

## Como explicar em 1 minuto

1. **Problema:** o vendedor precisa saber o que oferecer a cada conta. Achar "quem compra X compra Y" é fácil. Difícil é saber se a regra vale em cliente novo e se acerta a próxima compra.
2. **Decisão:** protocolo commitado antes de qualquer regra; pares conferidos em contas novas; a lista usa o item a item e mostra cada regra só no sentido em que ela vale. Alternativas e custo em [docs/decisoes.md](docs/decisoes.md).
3. **Engenharia:** cada expansão vê só o que a conta tinha na véspera; 5 modelos (popularidade, regras com mlxtend, item a item, vizinhos, logística); escolha e teste separados no tempo; teste exato de Fisher para o sentido da regra.
4. **Prova:** 4 de 25 pares se confirmam em 196 contas novas, e são as 4 afinidades do gerador. Na lista, a primeira oferta tem 27,0% de chance verdadeira de compra; a melhor possível é 28,9%.
5. **O que deu errado:** com 65 expansões, a regra do protocolo ficou com a popularidade, que contra a verdade oferece só 15,8%. E o lift é simétrico: a lista mostrava 93 regras ao contrário, como "Assistente IA > Analytics".

## Onde ele entra

```mermaid
flowchart LR
    G["01 gerador<br/>contratos e expansões"] --> P["pares<br/>25 testados, 4 confirmados"]
    G --> M["5 modelos<br/>escolha e teste no tempo"]
    P --> L["lista para o CRM<br/>385 clientes, 2 ofertas"]
    M --> L
    L -. regra de 1ª venda .-> V["proposta do vendedor"]
```

## O que rodou e onde

| Peça | Ferramenta | Onde roda | Por quê |
| --- | --- | --- | --- |
| Regras de associação | mlxtend (FP-Growth) | local e CI | pares com lift, suporte e confiança |
| Modelos de ranking | pandas, scikit-learn (logística, vizinhos) | local e CI | comparar com a popularidade |
| Sentido da regra | SciPy (Fisher unilateral) | local e CI | o lift não diz o sentido |
| Escolha | `python -m cross validar` | CI, a cada push | a escolha refeita tem de bater com `escolha.json` |
| Verdade do gerador | `experimentos/oferta_contra_a_verdade.py` | local | chance real de cada oferta |
| Release | GitHub Actions na tag | GitHub | a lista refeita vai como anexo |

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
| Regras | 25 pares testados até nov/2025 e conferidos em 196 contas novas; sentido pelo teste de Fisher |
| Lista | item a item, com as regras no sentido em que valem |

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

**4. Contra a verdade, o item a item oferece melhor.** O gerador sabe a chance de compra de cada add-on. Nos 385 clientes da lista ([experimento](experimentos/oferta_contra_a_verdade.py)):

| Modelo | Chance da oferta 1 | Melhor oferta em |
| --- | ---: | ---: |
| popularidade (escolha do protocolo) | 15,8% | 91 |
| regras | 22,4% | 143 |
| vizinhos | 23,5% | 191 |
| logística | 26,1% | 272 |
| **item a item (usado na lista)** | **27,0%** | **294** |
| melhor possível | 28,9% | 385 |

O teste de 54 expansões não tinha tamanho para ver essa diferença. A escolha gravada não mudou; a troca está só na lista e registrada como [desvio](docs/decisoes.md#desvios).

**5. Lista para o CRM:** 385 clientes ativos com até duas ofertas, preço e a regra confirmada quando há (121 deles), em [`entregas/ofertas_por_cliente.csv`](entregas/ofertas_por_cliente.csv), com `ID_NovaTech__c`. Cada regra aparece só no sentido em que vale: Analytics > Assistente IA (p = 0,003), e não o contrário (p = 0,40). Não foi carregada no Salesforce.

## Recomendações

1. **Usar as 4 regras confirmadas na primeira venda,** montando a proposta. É onde elas foram confirmadas.
2. **Não vender a ordem da lista como previsão.** Na expansão, ela empata com o sorteio.
3. **Testar com vendedores** (metade com a regra, metade sem), como no [projeto 13](https://github.com/amaral-code/ab-testing-campaigns), antes de automatizar.

## Falhas e achados

| O que aconteceu | Como apareceu | O que mudou |
| --- | --- | --- |
| O campeão da escolha ficou abaixo da popularidade no teste | teste de 54 expansões, no protocolo | publicado como está: nenhum modelo provou ser melhor |
| A popularidade oferecia 15,8% de chance, contra 27,0% do item a item | verdade do gerador, 11/12; teste xfail antes do conserto | a lista usa o item a item |
| 93 de 235 regras na lista estavam ao contrário | a afinidade do gerador tem sentido, o lift não | Fisher unilateral; ficaram 142 menções, todas no sentido certo |

## Limites

- **O teste não é cego:** a afinidade Analytics com Assistente IA está no README do gerador, e o [projeto 09](https://github.com/amaral-code/sql-revops-analytics) já tinha publicado Enterprise com Suporte Premium. O código que sorteia os produtos não foi relido, mas é desta mesma série.
- **65 e 54 expansões é pouco.** A vantagem do item a item existe (pela verdade do gerador) e o teste não a viu. Uma empresa não tem o gerador: precisaria do teste com vendedores.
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
pytest -q                            # 21 testes
python -m cross validar              # refaz a escolha
python -m cross relatorio            # gráficos, resultados e a lista
python experimentos/oferta_contra_a_verdade.py
```

Rotina mensal e sintomas: [docs/runbook.md](docs/runbook.md).

## Licença

MIT
