#!/usr/bin/env python3
"""Quadro de pós-jogos (13/12/2026, regra do Thiago).

Gera api/posjogos.json com os jogos de clubes paulistas (A1 até a base, feminino e nacionais) do mês, com prazo do pós-jogo:
fim estimado do jogo + 30 minutos. O plugin TSP Relatório (1.11.0+) mostra o quadro no painel dos redatores, que pegam o pós.

Uso: python3 ferramentas/posjogos.py   (o `tsp.py calcular` já chama no fim)
"""
import datetime
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BR = datetime.timezone(datetime.timedelta(hours=-3))
GRANDES = {"palmeiras", "corinthians", "saopaulo", "santos"}
ORDEM = ["4 grandes", "Feminino", "Paulistão A1", "Paulistão A2", "Paulistão A3", "Paulistão A4", "Base", "Nacional e internacional", "Outros"]
DURACAO = 115   # minutos do início ao apito final (2 tempos + intervalo + acréscimos), estimativa
DURACAO_BASE = 100
PRAZO = 30      # minutos depois do fim para o pós-jogo sair


def bloco(liga, slugs):
    if liga.startswith("fem_"):
        return "Feminino"
    if liga.startswith("base_"):
        return "Base"
    if GRANDES & set(slugs):
        return "4 grandes"
    for k, n in (("paulistao_a1", "Paulistão A1"), ("paulistao_a2", "Paulistão A2"), ("paulistao_a3", "Paulistão A3"), ("paulistao_a4", "Paulistão A4")):
        if liga.startswith(k):
            return n
    if liga in ("serie_a", "serie_b", "serie_c", "serie_d", "copa_do_brasil", "libertadores", "sul_americana", "intercontinental", "copa_paulista"):
        return "Nacional e internacional"
    return "Outros"


def gerar():
    d = json.loads((RAIZ / "api" / "tsp.json").read_text(encoding="utf-8"))
    times = d.get("times", {})
    comps = {c["chave"]: c for c in d.get("competicoes", [])}
    hoje = datetime.datetime.now(BR)
    ini = (hoje.replace(day=1, hour=0, minute=0, second=0, microsecond=0) - datetime.timedelta(days=7)).timestamp()
    fim = (hoje + datetime.timedelta(days=40)).timestamp()
    out = []
    for g in d.get("jogos", []):
        c = comps.get(g["liga"], {})
        if c.get("status") == "historico":
            continue
        ts = g["fixture"]["timestamp"]
        if not (ini <= ts <= fim):
            continue
        st = g["fixture"]["status"]["short"]
        if st in ("CANC", "PST", "SUSP"):
            continue
        h, a = g["teams"]["home"], g["teams"]["away"]
        sh, sa = (times.get(str(h["id"])) or {}).get("slug_tsp", ""), (times.get(str(a["id"])) or {}).get("slug_tsp", "")
        if not (sh or sa):
            continue
        dur = DURACAO_BASE if g["liga"].startswith("base_") else DURACAO
        out.append({
            "id": g["fixture"]["id"], "inicio": ts, "sem_hora": bool(g.get("sem_hora")),
            "fim_estimado": ts + dur * 60, "prazo": ts + (dur + PRAZO) * 60,
            "liga": g["liga"], "competicao": c.get("nome", g["liga"]), "rodada": g["league"].get("round", ""),
            "bloco": bloco(g["liga"], [sh, sa]),
            "casa": h["name"], "fora": a["name"], "slug_casa": sh, "slug_fora": sa,
            "estadio": g["fixture"]["venue"].get("name", ""), "status": st,
            "placar": f"{g['goals']['home']} x {g['goals']['away']}" if g["goals"]["home"] is not None else "",
        })
    out.sort(key=lambda x: (x["inicio"], ORDEM.index(x["bloco"])))
    (RAIZ / "api" / "posjogos.json").write_text(json.dumps({
        "gerado": hoje.strftime("%Y-%m-%d %H:%M"), "regra": "prazo = fim estimado do jogo + 30 min; bônus R$ 0,50 no prazo",
        "ordem_blocos": ORDEM, "jogos": out}, ensure_ascii=False, indent=0), encoding="utf-8")
    return len(out)


if __name__ == "__main__":
    print(f"OK: api/posjogos.json com {gerar()} jogos")
