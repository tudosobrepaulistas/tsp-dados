#!/usr/bin/env python3
"""Categorias de base da FPF (2026) -> api/base_fpf.json, que o tema usa nas abas Sub-11 a Sub-20 dos blocos de base da home.

Fonte: jogos oficiais da FPF (serviço da página futebolpaulista.com.br/Competicoes/Tabela.aspx), baixados no navegador
em 19/12/2026 e resumidos em dados/fpf_base/resumo_2026.json (um item por competição).
"camp" = melhor campanha somando todas as fases (pontos, vitórias, saldo, gols); "ult" = jogos da última fase.
Campeão: final em 2 jogos = placar somado; 1 jogo = vencedor. Empate (pênaltis não vêm na tabela) ou jogo sem placar = sem campeão.
Uso: python3 ferramentas/fpf_base.py
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ESC = "https://api.fpf.org.br/filiacao/v1/entidades/CLUBE/{}/escudo"
FONTE = "https://futebolpaulista.com.br/Competicoes/Tabela.aspx"
ORDEM = ["Sub-11", "Sub-12", "Sub-13", "Sub-14", "Sub-15", "Sub-17", "Sub-20", "Sub-23"]


def campeao(c):
    ult = c["ult"]
    if not ult or not c["fase_ult"].strip().upper().startswith("FINAL") or len(ult) > 2:
        return None
    if any(j[2] is None or j[3] is None for j in ult):
        return None
    if len(ult) == 1:
        j = ult[0]
        return j[1] if j[2] > j[3] else (j[4] if j[3] > j[2] else None)
    a, b = ult[0][1], ult[0][4]
    ga = ult[0][2] + (ult[1][3] if ult[1][4] == a else ult[1][2])
    gb = ult[0][3] + (ult[1][2] if ult[1][1] == b else ult[1][3])
    return a if ga > gb else (b if gb > ga else None)


def gerar():
    res = json.load(open(RAIZ / "dados" / "fpf_base" / "resumo_2026.json"))
    out = {"temporada": 2026, "fonte": FONTE, "m": {}, "f": {}}
    for c in res:
        enc = c["enc"] or 1
        item = {
            "nome": c["nome"], "jogos": c["n"], "encerrados": c["enc"], "times": c["times"], "gols": c["gols"],
            "media": round(c["gols"] / enc, 2), "mandante": round(100 * c["mv"] / enc), "empate": round(100 * c["em"] / enc),
            "visitante": round(100 * c["vv"] / enc), "inicio": c["ini"], "fim": c["fim"],
            "campeao": campeao(c),
            "final": [{"d": j[0], "c": j[1], "gc": j[2], "gf": j[3], "f": j[4], "cid": j[5], "ec": ESC.format(j[6]) if j[6] else "", "ef": ESC.format(j[7]) if j[7] else ""}
                      for j in c["ult"]] if c["fase_ult"].strip().upper().startswith("FINAL") else [],
            "campanhas": [{"t": x[0], "p": x[1], "j": x[2], "v": x[3], "e": x[4], "d": x[5], "gp": x[6], "gc": x[7], "esc": ESC.format(x[8]) if x[8] else ""} for x in c["camp"]],
            "goleadas": [{"d": g[0], "c": g[1], "gc": g[2], "gf": g[3], "f": g[4]} for g in c["gol"]],
            "festival": "Festival" in c["nome"] or "Torneio" in c["nome"],
        }
        out[c["sx"]].setdefault(c["cat"], []).append(item)
    for sx in ("m", "f"):
        out[sx] = {k: sorted(out[sx][k], key=lambda i: (i["festival"], -i["jogos"])) for k in ORDEM if k in out[sx]}
    json.dump(out, open(RAIZ / "api" / "base_fpf.json", "w"), ensure_ascii=False, separators=(",", ":"))
    return out


if __name__ == "__main__":
    o = gerar()
    for sx in ("m", "f"):
        for k, v in o[sx].items():
            print(sx, k, [(i["nome"], i["campeao"]) for i in v if not i["festival"]])
