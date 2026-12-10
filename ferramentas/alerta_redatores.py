#!/usr/bin/env python3
"""Alerta diário dos redatores (10/12/2026, regra do Thiago).

Ao meio-dia, a rotina manda um e-mail URGENTE para Neila, Cotrim e Jhonatan com os jogos de hoje que terão pós-jogo,
para eles distribuírem o horário. Este script só monta o texto (assunto + corpo); quem envia é a rotina, pelo Gmail.

Uso:
  python3 ferramentas/alerta_redatores.py            # jogos de hoje com clube paulista (horário de Brasília)
  python3 ferramentas/alerta_redatores.py --dia 2026-12-12
"""
import datetime
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BR = datetime.timezone(datetime.timedelta(hours=-3))
DESTINO = ["neila838@hotmail.com", "vinicioscotrim@tudosobrepaulista.com.br", "jotamoraes623@gmail.com"]


def main(a):
    dia = a[a.index("--dia") + 1] if "--dia" in a else datetime.datetime.now(BR).strftime("%Y-%m-%d")
    d = json.loads((RAIZ / "api" / "tsp.json").read_text(encoding="utf-8"))
    times = d.get("times", {})
    nomes = {c.get("chave"): c.get("nome") for c in d.get("competicoes", []) if isinstance(c, dict)}
    jogos = []
    for g in d.get("jogos", []):
        k = datetime.datetime.fromtimestamp(g["fixture"]["timestamp"], BR)
        if k.strftime("%Y-%m-%d") != dia or g["fixture"]["status"]["short"] in ("PST", "CANC"):
            continue
        h, w = g["teams"]["home"], g["teams"]["away"]
        sp = [t for t in (h, w) if (times.get(str(t["id"])) or {}).get("slug_tsp")]
        if not sp:
            continue
        hora = "horário a confirmar" if g.get("sem_hora") else k.strftime("%Hh%M")
        fim = "" if g.get("sem_hora") else (k + datetime.timedelta(minutes=110)).strftime("%Hh%M")
        jogos.append((k, f"- {hora} · {h['name']} x {w['name']} ({nomes.get(g['liga'], g['liga'])})"
                         + (f" → pós-jogo até 45 min depois do fim (fim previsto ~{fim})" if fim else " → pós-jogo assim que acabar")))
    jogos.sort()
    data_br = datetime.date.fromisoformat(dia).strftime("%d/%m")
    print("PARA: " + ", ".join(DESTINO))
    if not jogos:
        print(f"ASSUNTO: TSP {data_br}: hoje não há jogo de clube paulista na base")
        print("CORPO: (não enviar; sem jogos)")
        return
    print(f"ASSUNTO: 🚨 URGENTE TSP {data_br}: hoje tem pós-jogo de {len(jogos)} jogo(s), organizem o horário")
    print("CORPO:")
    print(f"Neila, Cotrim e Jhonatan, atenção especial hoje ({data_br}).\n\nHoje tem pós-jogo de:\n" + "\n".join(x for _, x in jogos))
    print("\nCombinem entre vocês quem fica com cada jogo e reservem o horário logo depois do apito final. "
          "O pós-jogo precisa estar no ar até 45 minutos depois do fim, com placar conferido em 2 fontes (ou 1 oficial) "
          "e foto permitida (print do lance na transmissão da FPF, foto do clube ou o card do jogo do TSP).\n\nObrigado!\nTSP")


if __name__ == "__main__":
    main(sys.argv[1:])
