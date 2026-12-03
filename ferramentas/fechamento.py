"""Fechamento de temporada (03/12/2026, pedido do Thiago): rankings para documentar um campeonato de pontos corridos encerrado.

Uso: python3 ferramentas/fechamento.py serie_a [--slug brasileiro-serie-a] [--nome "Brasileirão Série A 2026"]

Grava em dados/competicoes.json → guia.secoes da competição (a página /campeonato/<slug>/ mostra; tema 1.20.0+).
Depois: tsp.py calcular, validar, commit e push.

O que sai:
- Da tabela final (números oficiais, não é recorte): classificação, ataque, defesa, saldo, vitórias/empates/derrotas,
  aproveitamento, números gerais, campanha dos paulistas.
- Dos jogos (só quando a base tem TODOS os jogos da temporada, cada um com fonte): ambas marcam, jogos sem sofrer gol,
  mandante x visitante, maiores goleadas. Com jogo faltando, essas seções saem como "Em atualização" (regra 16: nada
  calculado pela base é apresentado como total sem estar completo).
- Cartões: não são calculados aqui (a base não registra cartões); entram só com fonte, pelo arquivo
  dados/fechamento/<chave>.json {"secoes_extra": [...]}.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "ferramentas"))
import tsp  # noqa: E402


def opc(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def main(a):
    chave = a[0]
    comps = json.loads((RAIZ / "dados" / "competicoes.json").read_text(encoding="utf-8"))
    comp = next(c for c in comps["competicoes"] if c["chave"] == chave)
    slug = opc(a, "--slug", (comp.get("guia") or {}).get("slug_site", ""))
    nome = opc(a, "--nome", f"{comp['nome']} {comp.get('temporada', '')}".strip())
    tm = tsp.ler(tsp.DADOS / "times.json", {})
    linhas = tsp.classificar(chave, tm)[0]
    n = len(linhas)
    rod = max(r[4] for r in linhas)
    total_jogos = n * rod // 2
    fontes_tab = (comp.get("desempate_oficial") or {}).get("fontes", [])[:3]
    T = [{"pos": r[0], "time": r[2], "p": r[3], "j": r[4], "v": r[5], "e": r[6], "d": r[7], "sg": r[8], "gp": r[10], "gc": r[11]} for r in linhas]
    for t in T:
        t["apr"] = round(100 * t["p"] / (3 * t["j"]), 1) if t["j"] else 0
    sec = []

    sec.append({"id": "classificacao-final", "titulo": f"Classificação final do {nome}",
                "texto": f"Tabela final, com os {n} clubes depois de {rod} rodadas. Desempate na ordem do regulamento: vitórias, saldo, gols marcados, "
                         "confronto direto, cartões vermelhos e cartões amarelos.",
                "colunas": ["Pos.", "Clube", "P", "J", "V", "E", "D", "GP", "GC", "SG", "%"],
                "linhas": [[t["pos"], t["time"], t["p"], t["j"], t["v"], t["e"], t["d"], t["gp"], t["gc"], t["sg"], f"{t['apr']:.1f}".replace(".", ",")] for t in T],
                "nota": (comp.get("desempate_oficial") or {}).get("criterio", ""), "fontes": fontes_tab})

    def ranking(id_, titulo, texto, chave_ord, rev, col, valor, top=None):
        L = sorted(T, key=lambda t: (-chave_ord(t) if rev else chave_ord(t), t["pos"]))
        rows, ant, pos = [], None, 0
        for i, t in enumerate(L[:top] if top else L):
            v = chave_ord(t)
            if v != ant:
                pos, ant = i + 1, v
            rows.append([f"{pos}º", t["time"], valor(t)])
        sec.append({"id": id_, "titulo": titulo, "texto": texto, "colunas": ["", "Clube", col], "linhas": rows})

    gols = sum(t["gp"] for t in T)
    ranking("ataque", f"Ranking de ataque do {nome}", "Gols marcados em toda a competição.", lambda t: t["gp"], True, "Gols marcados",
            lambda t: f"{t['gp']} ({t['gp'] / t['j']:.2f} por jogo)".replace(".", ","))
    ranking("defesa", f"Ranking de defesa do {nome}", "Gols sofridos (quanto menos, melhor).", lambda t: t["gc"], False, "Gols sofridos",
            lambda t: f"{t['gc']} ({t['gc'] / t['j']:.2f} por jogo)".replace(".", ","))
    ranking("saldo", f"Saldo de gols do {nome}", "", lambda t: t["sg"], True, "Saldo", lambda t: f"{t['sg']:+d}")
    ranking("aproveitamento", f"Aproveitamento no {nome}", "Pontos conquistados sobre os pontos disputados.", lambda t: t["apr"], True, "Aproveitamento",
            lambda t: f"{t['apr']:.1f}% ({t['p']} de {3 * t['j']} pontos)".replace(".", ","))
    mv, me, md, mnd = max(T, key=lambda t: t["v"]), max(T, key=lambda t: t["e"]), max(T, key=lambda t: t["d"]), min(T, key=lambda t: t["d"])
    def quem(f, v):
        return ", ".join(t["time"] for t in T if f(t) == v)
    sec.append({"id": "numeros-gerais", "titulo": f"Números gerais do {nome}", "itens": [
        f"{gols} gols em {total_jogos} jogos: média de {gols / total_jogos:.2f} gols por partida".replace(".", ",", 1),
        f"Melhor ataque: {quem(lambda t: t['gp'], max(t['gp'] for t in T))}, com {max(t['gp'] for t in T)} gols",
        f"Melhor defesa: {quem(lambda t: t['gc'], min(t['gc'] for t in T))}, com {min(t['gc'] for t in T)} gols sofridos",
        f"Pior ataque: {quem(lambda t: t['gp'], min(t['gp'] for t in T))}, com {min(t['gp'] for t in T)} gols",
        f"Pior defesa: {quem(lambda t: t['gc'], max(t['gc'] for t in T))}, com {max(t['gc'] for t in T)} gols sofridos",
        f"Mais vitórias: {quem(lambda t: t['v'], mv['v'])} ({mv['v']})",
        f"Mais empates: {quem(lambda t: t['e'], me['e'])} ({me['e']})",
        f"Menos derrotas: {quem(lambda t: t['d'], mnd['d'])} ({mnd['d']})",
        f"Mais derrotas: {quem(lambda t: t['d'], md['d'])} ({md['d']})",
    ], "fontes": fontes_tab})

    paul = {k for k, v in tm.items() if v.get("slug_tsp")}
    nomes_paul = {tm[k]["nome"] for k in paul}
    sec.append({"id": "paulistas", "titulo": f"Os paulistas no {nome}", "colunas": ["Pos.", "Clube", "Pontos", "V-E-D", "Gols", "Aproveitamento"],
                "linhas": [[f"{t['pos']}º", t["time"], t["p"], f"{t['v']}-{t['e']}-{t['d']}", f"{t['gp']} pró, {t['gc']} contra",
                            f"{t['apr']:.1f}%".replace(".", ",")] for t in T if t["time"] in nomes_paul]})

    # Seções que dependem de todos os jogos
    js = [j for j in tsp.jogos_de(chave)["jogos"] if j["status"] == "encerrado" and j["gols_casa"] is not None]
    completo = len(js) >= total_jogos
    if completo:
        st = {t["time"]: {"am": 0, "sg": 0, "sm": 0, "cv": 0, "ce": 0, "cd": 0, "fv": 0, "fe": 0, "fd": 0, "cp": 0, "fp": 0} for t in T}
        nm = {k: v["nome"] for k, v in tm.items()}
        goleadas = []
        for j in js:
            c, f, gc, gf = nm[j["casa"]], nm[j["fora"]], j["gols_casa"], j["gols_fora"]
            for x, pro, con, lado in ((c, gc, gf, "c"), (f, gf, gc, "f")):
                s = st[x]
                s["am"] += pro > 0 and con > 0
                s["sg"] += con == 0
                s["sm"] += pro == 0
                s[lado + ("v" if pro > con else "e" if pro == con else "d")] += 1
                s[lado + "p"] += 3 if pro > con else 1 if pro == con else 0
            goleadas.append((abs(gc - gf), gc + gf, j))
        am_total = sum(1 for j in js if j["gols_casa"] and j["gols_fora"])
        ranking_am = sorted(T, key=lambda t: (-st[t["time"]]["am"], t["pos"]))
        sec.append({"id": "ambas-marcam", "titulo": f"Ambas marcam no {nome}",
                    "texto": f"Jogos em que os dois times fizeram gol: {am_total} de {len(js)} ({100 * am_total / len(js):.0f}%).",
                    "colunas": ["Clube", "Ambas marcam", "% dos jogos"],
                    "linhas": [[t["time"], st[t["time"]]["am"], f"{100 * st[t['time']]['am'] / t['j']:.0f}%"] for t in ranking_am]})
        sec.append({"id": "sem-sofrer-gol", "titulo": f"Jogos sem sofrer gol no {nome}", "colunas": ["Clube", "Sem sofrer gol", "Sem marcar"],
                    "linhas": [[t["time"], st[t["time"]]["sg"], st[t["time"]]["sm"]] for t in sorted(T, key=lambda t: (-st[t["time"]]["sg"], t["pos"]))]})
        sec.append({"id": "mandante-visitante", "titulo": f"Mandante e visitante no {nome}", "colunas": ["Clube", "Em casa (V-E-D)", "Pts casa", "Fora (V-E-D)", "Pts fora"],
                    "linhas": [[t["time"], f"{st[t['time']]['cv']}-{st[t['time']]['ce']}-{st[t['time']]['cd']}", st[t["time"]]["cp"],
                                f"{st[t['time']]['fv']}-{st[t['time']]['fe']}-{st[t['time']]['fd']}", st[t["time"]]["fp"]] for t in sorted(T, key=lambda t: (-st[t["time"]]["cp"], t["pos"]))]})
        top = sorted(goleadas, key=lambda x: (-x[0], -x[1]))[:10]
        sec.append({"id": "goleadas", "titulo": f"Maiores goleadas do {nome}", "colunas": ["Data", "Jogo", "Rodada"],
                    "linhas": [[j["data"][8:10] + "/" + j["data"][5:7], f"{nm[j['casa']]} {j['gols_casa']} x {j['gols_fora']} {nm[j['fora']]}", j["rodada"]] for _, _, j in top]})
    else:
        sec.append({"id": "ambas-marcam", "titulo": f"Ambas marcam, jogos sem sofrer gol e mandante x visitante no {nome}",
                    "texto": f"Em atualização: o TSP está conferindo, jogo a jogo e com fontes, os {total_jogos} jogos da temporada "
                             f"({len(js)} já registrados). Estes rankings entram quando a base estiver completa."})

    extra = tsp.ler(RAIZ / "dados" / "fechamento" / f"{chave}.json", {})
    sec += extra.get("secoes_extra", [])

    g = comp.setdefault("guia", {})
    g["slug_site"] = slug
    g["secoes"] = sec
    g["fechamento"] = {"gerado": tsp.iso(tsp.agora()), "jogos_na_base": len(js), "jogos_total": total_jogos, "completo": completo}
    (RAIZ / "dados" / "competicoes.json").write_text(json.dumps(comps, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{nome}: {len(sec)} seções gravadas em guia.secoes ({len(js)}/{total_jogos} jogos; completo={completo})")


if __name__ == "__main__":
    main(sys.argv[1:])
