"""Gera telemetria sintética, avalia o ETA e exporta a demonstração offline."""
import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean

PASTA = Path(__file__).resolve().parent
# Pontos em um plano cartesiano imaginário, em quilômetros.
ROTAS = {
    "Azul": ([(0, 0), (8, 6), (18, 6), (26, 12)], (30, 44, 28)),
    "Verde": ([(0, 0), (12, 5), (21, 17), (37, 17)], (52, 34, 48)),
    "Coral": ([(0, 0), (6, 8), (6, 20), (18, 25)], (23, 28, 38)),
}


def simular(numero, rng):
    rota = list(ROTAS)[numero % len(ROTAS)]
    pontos, velocidades = ROTAS[rota]
    total = sum(math.dist(a, b) for a, b in zip(pontos, pontos[1:]))
    ritmo = rng.uniform(0.82, 1.16)
    distancia = tempo = 0
    linhas = []
    for trecho, (a, b) in enumerate(zip(pontos, pontos[1:])):
        passo = math.dist(a, b) / 10
        for i in range(10):
            linhas.append(dict(viagem=f"V{numero:03}", rota=rota, marco=10*trecho+i,
                               x_km=round(a[0]+(b[0]-a[0])*i/10, 2),
                               y_km=round(a[1]+(b[1]-a[1])*i/10, 2),
                               percorrido_km=round(distancia, 3),
                               restante_km=round(total-distancia, 3),
                               decorrido_min=round(tempo, 2)))
            velocidade = velocidades[trecho] * ritmo * rng.uniform(0.8, 1.2)
            tempo += 60 * passo / velocidade
            if rng.random() < 0.06:
                tempo += rng.uniform(1, 4)
            distancia += passo
    linhas.append(dict(viagem=f"V{numero:03}", rota=rota, marco=30,
                       x_km=pontos[-1][0], y_km=pontos[-1][1],
                       percorrido_km=round(total, 3), restante_km=0,
                       decorrido_min=round(tempo, 2)))
    for linha in linhas:
        linha["real_restante_min"] = round(linhas[-1]["decorrido_min"] - linha["decorrido_min"], 2)
    return linhas


def main():
    rng = random.Random(42)
    viagens = [simular(i, rng) for i in range(90)]
    treino, teste = viagens[:72], viagens[72:]
    minutos_por_km = (sum(v[-1]["decorrido_min"] for v in treino)
                      / sum(v[-1]["percorrido_km"] for v in treino))
    historico = defaultdict(list)
    for viagem in treino:
        for ponto in viagem:
            historico[ponto["rota"], ponto["marco"]].append(ponto["real_restante_min"])
    erros = defaultdict(list)
    for viagem in teste:
        for p in viagem:
            p["base_min"] = round(p["restante_km"] * minutos_por_km, 2)
            p["eta_min"] = round(mean(historico[p["rota"], p["marco"]]), 2)
            if p["marco"] < 30:
                for metodo in ("base_min", "eta_min"):
                    erros[metodo].append(abs(p[metodo] - p["real_restante_min"]))
    with (PASTA / "telemetria.csv").open("w", encoding="utf-8", newline="") as arquivo:
        campos = [*treino[0][0], "amostra", "base_min", "eta_min"]
        writer = csv.DictWriter(arquivo, fieldnames=campos)
        writer.writeheader()
        for nome, grupo in (("treino", treino), ("teste", teste)):
            for viagem in grupo:
                writer.writerows(dict(p, amostra=nome) for p in viagem)
    modelo = (PASTA / "painel.template.html").read_text(encoding="utf-8")
    pagina = modelo.replace("__VIAGENS__", json.dumps(teste, separators=(",", ":")))
    for metodo, valores in erros.items():
        resultado = f"{mean(valores):.2f}".replace(".", ",")
        pagina = pagina.replace("__" + metodo + "__", resultado)
        print(f"{metodo}: MAE = {resultado} min")
    (PASTA / "index.html").write_text(pagina, encoding="utf-8")


if __name__ == "__main__":
    main()
