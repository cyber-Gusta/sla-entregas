"""Gera pedidos fictícios e apura o cumprimento do prazo por rota."""
import base64
import csv
import json
import random
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean

PASTA = Path(__file__).resolve().parent
META = 95
ROTAS = [("Metropolitana", 6, 0.09), ("Interior", 24, 0.16), ("Regional", 12, 0.05)]


def pedidos():
    rng = random.Random(42)
    inicio = datetime(2025, 10, 1)
    for i in range(360):
        rota, janela, chance = ROTAS[i % len(ROTAS)]
        saida = inicio + timedelta(days=i // 4, hours=rng.randrange(6, 17), minutes=rng.randrange(60))
        prazo = saida + timedelta(hours=janela)
        desvio = rng.randint(1, 180) if rng.random() < chance else -rng.randint(0, 95)
        entrega = prazo + timedelta(minutes=desvio)
        yield dict(pedido=f"E{i+1:04}", rota=rota, expedicao=saida.isoformat(timespec="minutes"),
                   prazo=prazo.isoformat(timespec="minutes"), entrega=entrega.isoformat(timespec="minutes"))


def apurar(rows):
    atrasos = []
    for r in rows:
        diferenca = datetime.fromisoformat(r["entrega"]) - datetime.fromisoformat(r["prazo"])
        if diferenca.total_seconds() > 0:
            atrasos.append(diferenca.total_seconds() / 60)
    total = len(rows)
    return total, len(atrasos), 100 * (total - len(atrasos)) / total, mean(atrasos) if atrasos else 0


def numero(valor):
    return f"{valor:.1f}".replace(".", ",")


def main():
    rows = list(pedidos())
    with (PASTA / "entregas.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    # Incorpora a mesma base no projeto Power BI para a atualização funcionar offline.
    caminho = PASTA / "SLA.SemanticModel" / "model.bim"
    modelo_bi = json.loads(caminho.read_text(encoding="utf-8"))
    fonte = modelo_bi["model"]["tables"][0]["partitions"][0]["source"]["expression"]
    indice = next(i for i, linha in enumerate(fonte) if linha.strip().startswith("Conteudo ="))
    conteudo = base64.b64encode((PASTA / "entregas.csv").read_bytes()).decode("ascii")
    fonte[indice] = f'    Conteudo = "{conteudo}",'
    caminho.write_text(json.dumps(modelo_bi, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    grupos = defaultdict(list)
    for r in rows:
        grupos[r["rota"]].append(r)
    total, atrasados, taxa, atraso = apurar(rows)
    linhas = []
    for rota, grupo in sorted(grupos.items(), key=lambda item: apurar(item[1])[2]):
        n, fora, pct, minutos = apurar(grupo)
        linhas.append(f"<tr><th>{rota}</th><td>{n}</td><td>{fora}</td><td>{numero(pct)}%</td>"
                      f"<td>{numero(pct-META)} p.p.</td><td>{numero(minutos)} min</td></tr>")
        print(rota, n, fora, numero(pct), numero(minutos))
    modelo = (PASTA / "painel.html.in").read_text(encoding="utf-8")
    dados = dict(total=str(total), fora=str(atrasados), taxa=numero(taxa), media=numero(atraso),
                 meta=str(META), tabela="\n".join(linhas))
    for chave, valor in dados.items():
        modelo = modelo.replace("{{" + chave + "}}", valor)
    (PASTA / "index.html").write_text(modelo, encoding="utf-8")
    print("Total", total, atrasados, numero(taxa), numero(atraso))


if __name__ == "__main__":
    main()
