# Resultados

Gerado por `python -m cross relatorio`. Modelo escolhido: **popularidade**.

## Escolha: 65 expansões

| modelo | mrr | acerto_1 | acerto_2 | dif_popularidade | ic_min | ic_max |
| --- | --- | --- | --- | --- | --- | --- |
| item a item | 0,661 | 0,415 | 0,785 | 0,082 | -0,014 | 0,178 |
| logística | 0,654 | 0,431 | 0,692 | 0,075 | -0,019 | 0,167 |
| regras | 0,610 | 0,369 | 0,646 | 0,031 | -0,031 | 0,089 |
| sorteio | 0,597 | 0,356 | 0,635 | 0,018 | -0,050 | 0,083 |
| popularidade | 0,579 | 0,323 | 0,615 | 0,000 | 0,000 | 0,000 |
| vizinhos | 0,576 | 0,308 | 0,646 | -0,003 | -0,062 | 0,058 |

## Teste: 54 expansões

| modelo | mrr | acerto_1 | acerto_2 | dif_popularidade | ic_min | ic_max |
| --- | --- | --- | --- | --- | --- | --- |
| vizinhos | 0,699 | 0,500 | 0,722 | 0,083 | 0,003 | 0,170 |
| regras | 0,685 | 0,481 | 0,704 | 0,069 | -0,005 | 0,146 |
| logística | 0,683 | 0,500 | 0,704 | 0,068 | -0,066 | 0,195 |
| popularidade | 0,615 | 0,352 | 0,685 | 0,000 | 0,000 | 0,000 |
| item a item | 0,603 | 0,389 | 0,611 | -0,012 | -0,132 | 0,106 |
| sorteio | 0,572 | 0,322 | 0,585 | -0,043 | -0,129 | 0,038 |

## Pares

366 contas até nov/2025 e 196 novas. Achados 7 de 25 pares; confirmados 4.

| a | b | contas | conf | lift | contas_novo | conf_novo | lift_novo | p_novo | confirmado |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NovaCRM Enterprise | Suporte Premium | 69 | 0,831 | 2,791 | 31 | 0,795 | 3,541 | 0,000 | sim |
| Analytics | Assistente IA | 47 | 0,495 | 2,480 | 25 | 0,532 | 2,425 | 0,000 | sim |
| Automação de Marketing | API e Integrações | 44 | 0,571 | 2,202 | 15 | 0,385 | 1,753 | 0,007 | sim |
| NovaCRM Enterprise | API e Integrações | 44 | 0,530 | 2,042 | 16 | 0,410 | 1,870 | 0,002 | sim |
| API e Integrações | Suporte Premium | 47 | 0,495 | 1,661 | 14 | 0,326 | 1,450 | 0,059 | não |
| Assistente IA | Automação de Marketing | 24 | 0,329 | 1,563 | 8 | 0,186 | 0,935 | 0,668 | não |
| Automação de Marketing | Suporte Premium | 35 | 0,455 | 1,526 | 8 | 0,205 | 0,914 | 0,698 | não |

## Lista

385 clientes ativos com oferta, ordenada pelo item a item (desvio 1 em docs/decisoes.md); 121 com regra confirmada, no sentido em que ela vale.
