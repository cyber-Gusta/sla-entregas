# Rastreio de cargas e previsão de chegada

Com quantos minutos de erro conseguimos prever a chegada de uma carga durante a viagem? Este estudo acompanha um veículo virtual entre origem e destino, registra posições e compara dois métodos de previsão. Todos os dados são gerados localmente por simulação.

**[Abrir o arquivo do painel](index.html)** · **[Consultar a telemetria](telemetria.csv)**

Para interagir, baixe o projeto e abra `index.html` no navegador. Escolha uma viagem e mova o controle de posição para comparar a previsão com o tempo que o veículo ainda levou até o destino. O painel funciona offline.

## Resultados

| Método | Erro médio absoluto no teste |
| --- | ---: |
| Distância restante dividida pela velocidade média global do treino | 5,17 min |
| Tempo restante médio aprendido para cada rota e marco no treino | 3,38 min |

O histórico por posição reduziu o erro médio em 1,79 minuto nesta simulação. As velocidades típicas variam entre rotas e trechos, o que favorece o método por posição. Ele depende de viagens anteriores na mesma rota. Os resultados medem o comportamento do simulador e exigiriam validação com outra fonte para estimar desempenho em operação.

## Como reproduzir

Na pasta do projeto, execute `python simular.py` com Python 3.9 ou superior. O script usa a biblioteca padrão, fixa a semente em 42, gera novamente o CSV e monta o painel a partir de `painel.template.html`.

## Desenho do experimento

- Três rotas em um plano cartesiano inventado. Cada veículo percorre três trechos, com variação aleatória de velocidade e pausas ocasionais.
- 90 viagens com 31 marcos cada. As primeiras 72 formam o treino e as últimas 18 formam o teste, com seis viagens de teste por rota.
- A cada marco, o modelo consulta apenas a rota e a posição atual. O alvo observado é calculado depois da chegada. Cada viagem pertence integralmente a um único conjunto.
- O erro médio absoluto é a média das diferenças absolutas entre previsão e observação nos 30 marcos anteriores à chegada de cada viagem de teste. Cada marco recebe o mesmo peso.

## Colunas da telemetria

| Campos | Significado |
| --- | --- |
| viagem, rota, marco | Identificador fictício, nome da rota e posição sequencial de 0 a 30 |
| x_km, y_km | Coordenadas no plano simulado, em quilômetros |
| percorrido_km, restante_km | Distâncias ao longo do trajeto |
| decorrido_min, real_restante_min | Tempo desde a saída e tempo observado até a chegada |
| amostra | Treino ou teste |
| base_min, eta_min | Previsões de tempo restante da referência global e do modelo por posição, preenchidas no teste |
