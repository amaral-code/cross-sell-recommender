# Decisões

## O que foi decidido

| Decisão | Motivo |
| --- | --- |
| Protocolo commitado antes de qualquer regra ([protocolo.md](protocolo.md)) | métrica, modelos e regra de escolha fixados antes de ver resultado |
| Em cada expansão, o modelo só vê o que as contas tinham até a véspera | é como a oferta seria feita de verdade |
| Pares conferidos em contas novas | uma regra achada na base inteira pode ser acaso |
| Escolha pela regra do protocolo: só troca da popularidade com ganho além do erro | evitar trocar por ruído |
| **A lista usa o item a item** (desvio 1) | contra a verdade do gerador, a popularidade oferece a melhor opção a 91 de 385 clientes |
| **Regra só no sentido em que vale** (desvio 2) | o lift é simétrico, a afinidade não |

## Alternativas e custo

| Pergunta | Escolhido | Alternativas | O que custou a escolha |
| --- | --- | --- | --- |
| Modelo da lista | item a item | popularidade (a escolha do protocolo); logística (26,1%); vizinhos (23,5%); regras (22,4%) | A troca se apoia na verdade do gerador, que uma empresa não tem. Na vida real, pediria o teste com vendedores da recomendação 3 |
| Regra de escolha | ganho além do erro padrão | ficar com o campeão da escolha; juntar escolha e teste | Com 65 expansões, a regra conservadora não tinha poder: deixou a oferta com 15,8% de chance, quando o campeão tinha 27,0% |
| Sentido da regra | Fisher unilateral nas expansões, p < 0,05 | os dois sentidos (como era); confiança da regra (mlxtend) | Com 137 expansões, um sentido fraco pode sumir. A confiança engana: ela é maior no sentido errado, porque Analytics é mais comum que Assistente IA |
| Métrica | MRR da próxima compra | precisão no topo; receita esperada | O MRR não pesa o preço; uma oferta cara e certa vale mais que uma barata |

## Desvios

1. **A lista usa o item a item, e não a popularidade.** O teste de 54 expansões não separou nenhum modelo da
   popularidade, e a regra do protocolo ficou com ela. O gerador sabe a chance verdadeira de cada add-on numa expansão
   (a base do add-on mais a afinidade do que o cliente já tem). Nos 385 clientes da lista
   ([experimento](../experimentos/oferta_contra_a_verdade.py)):

   | Modelo | Chance da oferta 1 | Melhor oferta em |
   | --- | ---: | ---: |
   | popularidade (escolha do protocolo) | 15,8% | 91 |
   | regras | 22,4% | 143 |
   | vizinhos | 23,5% | 191 |
   | logística | 26,1% | 272 |
   | **item a item (campeão da escolha)** | **27,0%** | **294** |
   | melhor possível | 28,9% | 385 |

   A escolha gravada em `escolha.json` não mudou: o desvio está só na lista. O achado foi commitado como teste xfail
   antes do conserto.
2. **As regras saíam nos dois sentidos.** As 4 regras confirmadas são exatamente as 4 afinidades do gerador. Mas ter
   Analytics aumenta a compra de Assistente IA, e não o contrário. A lista mostrava "Assistente IA > Analytics" e "API >
   Automação": 93 de 235 menções. Agora, entre dois add-ons, a regra só entra no sentido em que as 137 expansões da
   história mostram efeito (Fisher, p < 0,05): Analytics > Assistente IA p = 0,003, o contrário 0,40; Automação > API
   p = 0,013, o contrário 0,18. Ficaram 142 menções, todas no sentido plantado.
