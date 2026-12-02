# SLA de entregas

**Em quais rotas as entregas chegam depois do prazo prometido?** Estudo de logística com 360 pedidos fictícios expedidos entre outubro e dezembro de 2025. A meta do cenário é entregar pelo menos 95% dos pedidos no prazo.

**315 entregas no prazo · 45 atrasadas · SLA realizado de 87,5%**

![Página Cumprimento do prazo no Power BI com SLA de 87,5%, 45 entregas atrasadas e atraso médio de 87 minutos](docs/sla-power-bi.png)

| Rota | Entregas | Atrasadas | No prazo | Atraso médio entre as atrasadas |
| --- | ---: | ---: | ---: | ---: |
| Interior | 120 | 21 | 82,5% | 82,0 min |
| Metropolitana | 120 | 17 | 85,8% | 86,2 min |
| Regional | 120 | 7 | 94,2% | 104,0 min |

A rota Interior concentra 21 das 45 quebras de prazo e seria a primeira a investigar para melhorar o indicador geral. Na Regional, os atrasos são menos frequentes, mas duram mais em média. Para atingir a meta com o mesmo volume, pelo menos 342 pedidos precisariam chegar no prazo, 27 a mais que o observado.

## Relatório no Power BI

![Resumo do SLA realizado por rota em comparação com a meta de 95%](docs/sla-por-rota.svg)

Baixe o repositório completo, extraia a pasta, abra [SLA.pbip](SLA.pbip) no Power BI Desktop e selecione **Página Inicial → Atualizar**. A consulta Power Query carrega o CSV incorporado ao modelo. Mantenha as pastas do projeto juntas.

- **Cumprimento do prazo** reúne filtros de rota e mês de expedição, cartões de SLA, atrasos e atraso médio, evolução mensal com a linha de meta e comparação por rota.
- **Análise dos pedidos** permite filtrar as entregas atrasadas e consultar o prazo prometido, o horário realizado e os minutos de atraso de cada pedido.

## Como o indicador funciona

Cada linha de [entregas.csv](entregas.csv) representa um pedido concluído, com rota, expedição, prazo prometido e horário de entrega. Os prazos são definidos na expedição. A simulação usa um único horário local e janelas em horas corridas.

- **SLA realizado** é o percentual de pedidos entregues até o horário prometido, incluindo entregas exatamente no limite.
- **Atraso médio** considera apenas os minutos excedentes dos pedidos atrasados.
- **Diferença para a meta** é o SLA realizado menos 95%, em pontos percentuais.

## Explorar e reproduzir

Baixe o projeto e abra [index.html](index.html) no navegador para consultar o painel offline. Execute `python gerar.py` com Python 3.9 ou superior para reconstruir a base fictícia e o painel com a mesma semente. O projeto usa a biblioteca padrão e não exige credenciais.
