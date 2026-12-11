# Cross-sell recommendation · NovaTech

[![CI](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/cross-sell-recommender/actions/workflows/release.yml)

[Português](README.md)

What should a seller offer each account next? This project tests association rules and simple collaborative filtering against the expansions that actually happened. The data is synthetic, from the [generator](https://github.com/amaral-code/novatech-data-generator) (01), and NovaTech is fictional. This is project 18 of the series.

## Explain it in 1 minute

1. **Problem:** "who buys X buys Y" is easy to find. The hard part is knowing whether the rule holds on new customers and predicts the next purchase.
2. **Decision:**
   - a protocol committed before any rule was computed;
   - pairs checked on new accounts;
   - the list ranks with item-to-item and shows each rule only in the direction where it holds.
3. **Engineering:**
   - each expansion sees only what the account owned the day before;
   - 5 models, with selection and test split in time;
   - a one-sided Fisher exact test for rule direction.
4. **Proof:**
   - 4 of 25 pairs held on 196 new accounts. They are exactly the generator's 4 affinities.
   - The list's first offer has a 27.0% true chance of purchase. The best possible is 28.9%.
5. **What went wrong:**
   - With 65 expansions, the protocol kept popularity. Against the generator's true probabilities, popularity's first offer has only a 15.8% chance.
   - Lift is symmetric. The list showed 93 rules backwards, for example "AI Assistant > Analytics".

## Where it fits

```mermaid
flowchart LR
    G["01 generator<br/>contracts, expansions"] --> P["pairs<br/>4 of 25 confirmed"]
    G --> M["5 models"]
    P --> L["CRM list<br/>385 customers"]
    M --> L
```

## What ran where

| Piece | Tool | Where |
| --- | --- | --- |
| Association rules | mlxtend FP-Growth | local and CI |
| Ranking models | pandas, scikit-learn | local and CI |
| Rule direction | SciPy Fisher exact | local and CI |
| Ground truth | `experimentos/oferta_contra_a_verdade.py` | local |
| Release | GitHub Actions on tag | GitHub |

## Results

| Pair | Lift up to Nov 2025 | Lift on new accounts |
| --- | ---: | ---: |
| Enterprise + Premium Support | 2.79 | 3.54 |
| Analytics + AI Assistant | 2.48 | 2.42 |
| Marketing Automation + API | 2.20 | 1.75 |
| Enterprise + API | 2.04 | 1.87 |

| Model | True chance of offer 1 | Best offer for |
| --- | ---: | ---: |
| popularity (protocol's choice) | 15.8% | 91 of 385 |
| **item-to-item (used in the list)** | **27.0%** | **294 of 385** |
| best possible | 28.9% | 385 |

On the 54 test expansions, no model separated from popularity: the test was too small to see this gap.

## Failures and findings

| What happened | How it showed | What changed |
| --- | --- | --- |
| Selection winner fell below popularity on test | protocol test | published as is |
| Popularity offered a 15.8% chance vs 27.0% | generator truth; xfail test before the fix | list uses item-to-item |
| 93 of 235 rule mentions backwards | generator affinities are directional | Fisher test; 142 mentions, all correct |

## Limits

- **The test was not blind.** The generator's README mentions one affinity.
- **Together is not because.** Enterprise with Premium Support may just reflect company size.
- **Platform up-sell cannot be learned.** No account changed platform.

## How to use

```bash
pip install -r requirements.txt
pytest -q                            # 21 tests
python -m cross validar
python -m cross relatorio
python experimentos/oferta_contra_a_verdade.py
```

Runbook: [docs/runbook.md](docs/runbook.md).

## License

MIT
