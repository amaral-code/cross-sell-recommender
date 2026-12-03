# Protocolo da avaliação

Commitado **antes** de calcular qualquer regra ou rodar qualquer modelo. O que mudar depois vai para "Desvios".

## O que está sendo previsto

Um cliente ativo compra mais produtos (oportunidade de expansão ganha). Com o que ele tinha até a véspera, **qual
dos produtos que ele ainda não tem** deve ser oferecido primeiro? A recomendação é julgada só nas expansões, que é
quando o vendedor a usaria.

| Item | Decisão |
| --- | --- |
| Candidatos | os 5 produtos que não são plataforma, menos os que o cliente já tem |
| Treino | a cada expansão, todas as contas com o que tinham até o dia anterior, inclusive as que cancelaram |
| Escolha | expansões de jun/2024 a nov/2025 |
| Teste | expansões de dez/2025 a nov/2026, abertas uma vez, depois de commitar a escolha |
| Métrica | posição recíproca média (MRR) do primeiro produto comprado na lista; acerto em 1 e em 2 como apoio |
| Referências | sorteio (esperança exata) e popularidade (fração das contas que têm o produto) |
| Regras | mlxtend, FP-Growth com suporte mínimo de 3% e lift acima de 1; vale a maior confiança entre as regras cujo lado esquerdo o cliente tem; sem regra, a popularidade |
| Item a item | filtragem colaborativa: cosseno entre produtos, somado sobre o que o cliente tem |
| Vizinhos | 30 contas de maior cosseno; média do que elas têm |
| Logística | uma por produto: tem ou não, pelos outros produtos e pelo porte; C = 1, sem busca |
| Empate de nota | desfeito pela popularidade |
| Regra de escolha | maior MRR na escolha. Se o intervalo de 95% da diferença contra a popularidade (bootstrap por conta, 2.000) incluir zero, **fica a popularidade** |

## As regras de associação valem fora do período?

Os 28 pares de produtos são testados nas contas com primeira compra até nov/2025 (exato de Fisher, correção de
Benjamini-Hochberg a 5%). Os pares acima do acaso, com lift maior que 1, são conferidos de novo na **primeira compra**
das contas de dez/2025 a nov/2026: confirma se o lift continua acima de 1 e o Fisher unilateral dá p < 0,05.
Pares entre plataformas ficam fora, porque cada conta tem exatamente uma: sobram 25.

## O que já era conhecido

- As contagens de expansão por trimestre, o número de produtos por compra, que toda conta tem uma plataforma e que
  **ninguém trocou de plataforma**: por isso up-sell de plataforma não pode ser aprendido aqui.
- O README do gerador avisa que há afinidades, "como Analytics com Assistente IA", e o projeto 09 publicou que 82,8%
  de quem tem Enterprise tem Suporte Premium, sobre a base inteira. Os dois pares não são descoberta cega.
- A função do gerador que sorteia os produtos **não foi relida** para este projeto. Ela foi escrita nesta mesma série,
  então não dá para chamar o teste de cego.
- São cerca de 50 expansões no teste. Só diferenças grandes podem aparecer.

## Desvios

Nenhum até este commit.
