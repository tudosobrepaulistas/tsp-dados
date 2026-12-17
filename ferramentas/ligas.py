#!/usr/bin/env python3
"""Central das ligas do mundo (02/12/2026, pedido do Thiago): rodada por rodada, classificação, próximos jogos,
onde assistir, escudos, artilharia, assistências e cartões das ligas (começando pela Premier League 2026/27).

O site lê api/ligas.json (tema TSP Nova Era 1.18.0+) e mostra na página do campeonato (/campeonato/<slug>/):
classificação com escudos, rodadas (todas, com placar), próximos jogos com onde assistir, líderes de estatística.

Uso:
  python3 ferramentas/ligas.py criar --liga campeonato-ingles --nome "Premier League 2026/27" --temporada 2026/27 --rodadas 38 \
        --fonte-oficial https://www.premierleague.com --zonas '{"1-4":"Champions League","5":"Liga Europa","18-20":"Rebaixamento"}'
  python3 ferramentas/ligas.py time --liga L --nome "Manchester City" --wiki "Manchester City F.C." [--slug manchester-city]
  python3 ferramentas/ligas.py rodada --liga L --n 13 --json ARQ.json     (grava/atualiza os jogos da rodada)
       ARQ: [{"data":"2026-11-29","hora":"12:00","casa":"Arsenal","fora":"Chelsea","placar":[2,1],
              "estadio":"Emirates","tv":"ESPN","fontes":["https://..."]}]   (sem "placar" = jogo futuro)
       Placar: 2 fontes aceitas, ou 1 fonte confiável (CLAUDE.md regras 2 e 3) ou o site oficial da liga.
       Números do jogo (02/12/2026, opcionais, para a aba "Números"): "intervalo":[1,0] (placar do 1º tempo),
       "escanteios":[6,3], "cartoes":[2,1] (amarelos + vermelhos de cada time), com "fontes_stats":["https://..."]
       (súmula/página do jogo no site oficial da liga ou do clube, ou matéria aceita). Nunca Sofascore/FotMob/APIs.
  python3 ferramentas/ligas.py lideres --liga L --json ARQ.json  (artilharia, assistências, cartões, do site oficial da liga ou matéria)
       ARQ: {"ate":"2026-12-01","fonte":"https://...","gols":[["Haaland","Manchester City",15]],"assistencias":[...],
             "amarelos":[...],"vermelhos":[...]}
  python3 ferramentas/ligas.py conferir --liga L --fonte URL       (tabela calculada conferida com a oficial na data de hoje)
  python3 ferramentas/ligas.py faltam --liga L                     rodadas sem jogos ou com placar faltando
  python3 ferramentas/ligas.py gerar                               escreve api/ligas.json (com a classificação calculada)
  python3 ferramentas/ligas.py validar

Regras: as do CLAUDE.md. Nada de raspar Sofascore, Flashscore, oGol, Transfermarkt, FotMob ou APIs. Classificação é
calculada pela base com os jogos registrados; enquanto faltar rodada, o site avisa que é um recorte (regra 16).
"""
import argparse
import datetime
import json
import re
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tsp  # noqa: E402
from pelo_mundo import slug  # noqa: E402

ARQ = tsp.DADOS / "ligas.json"
PROIBIDAS = re.compile(r"ogol\.|transfermarkt|sofascore|fotmob|flashscore|soccerway|besoccer|zerozero", re.I)


def base():
    return tsp.ler(ARQ, {"_leia": "Ligas do mundo (rodadas, jogos, líderes). Use ferramentas/ligas.py.", "ligas": {}})


def salvar(arq, d):
    arq.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def liga(d, s):
    return d["ligas"].get(s) or sys.exit(f"liga {s} não existe: use `criar`")


def cmd_criar(a):
    d = base()
    l = d["ligas"].setdefault(a.liga, {"times": {}, "rodadas": {}})
    l.update({"nome": a.nome, "temporada": a.temporada, "n_rodadas": int(a.rodadas), "fonte_oficial": a.fonte_oficial,
              "zonas": json.loads(a.zonas) if a.zonas else l.get("zonas", {})})
    salvar(ARQ, d)
    print("OK:", a.liga, a.nome)


def cmd_time(a):
    d = base()
    l = liga(d, a.liga)
    l["times"][a.nome] = {"wiki": a.wiki or "", "slug": a.slug or slug(a.nome), "escudo": a.escudo or ""}
    salvar(ARQ, d)
    print("OK:", a.nome)


def checar_fontes(fs, placar):
    if any(PROIBIDAS.search(f) for f in fs):
        sys.exit("fonte proibida (oGol, Transfermarkt, Sofascore...)")
    if placar is not None and not fs:
        sys.exit("placar sem fonte")
    for f in fs:
        if not f.startswith("https://"):
            sys.exit(f"fonte inválida: {f}")


def cmd_rodada(a):
    d = base()
    l = liga(d, a.liga)
    jogos = json.loads(Path(a.json).read_text(encoding="utf-8"))
    atual = {(j["casa"], j["fora"]): j for j in l["rodadas"].get(str(a.n), [])}
    for j in jogos:
        for t in (j["casa"], j["fora"]):
            if t not in l["times"]:
                sys.exit(f"time '{t}' não cadastrado: use `time --liga {a.liga} --nome \"{t}\" --wiki ...`")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", j.get("data", "")):
            sys.exit("data AAAA-MM-DD")
        pl = j.get("placar")
        if pl is not None and not (isinstance(pl, list) and len(pl) == 2):
            sys.exit("placar = [gols_casa, gols_fora]")
        checar_fontes(j.get("fontes", []), pl)
        for k in ("intervalo", "escanteios", "cartoes"):
            v = j.get(k)
            if v is not None and not (isinstance(v, list) and len(v) == 2 and all(isinstance(n, int) and n >= 0 for n in v)):
                sys.exit(f"{k} = [casa, fora] com números inteiros")
        if any(j.get(k) is not None for k in ("intervalo", "escanteios", "cartoes")):
            if not j.get("fontes_stats") and not j.get("fontes"):
                sys.exit("números do jogo sem fonte: use fontes_stats")
            checar_fontes(j.get("fontes_stats", []), None)
            if j.get("intervalo") and pl and (j["intervalo"][0] > pl[0] or j["intervalo"][1] > pl[1]):
                sys.exit(f"intervalo maior que o placar final em {j['casa']} x {j['fora']}")
        velho = atual.get((j["casa"], j["fora"]), {})
        velho.update({k: v for k, v in j.items() if v not in (None, "", [])})
        atual[(j["casa"], j["fora"])] = velho
    l["rodadas"][str(a.n)] = sorted(atual.values(), key=lambda j: (j["data"], j.get("hora", "")))
    salvar(ARQ, d)
    print(f"OK: rodada {a.n} com {len(atual)} jogos ({sum(1 for j in atual.values() if j.get('placar'))} com placar)")


def cmd_lideres(a):
    d = base()
    l = liga(d, a.liga)
    x = json.loads(Path(a.json).read_text(encoding="utf-8"))
    checar_fontes([x.get("fonte", "")], 1)
    l["lideres"] = x
    salvar(ARQ, d)
    print("OK: líderes de", a.liga, "até", x.get("ate"))


def cmd_conferir(a):
    d = base()
    l = liga(d, a.liga)
    checar_fontes([a.fonte], 1)
    l["tabela_conferida"] = {"data": datetime.date.today().isoformat(), "fonte": a.fonte}
    salvar(ARQ, d)
    print("OK")


def tabela(l):
    t = {n: {"time": n, "j": 0, "v": 0, "e": 0, "d": 0, "gp": 0, "gc": 0, "ult": []} for n in l["times"]}
    for r in sorted(l["rodadas"], key=int):
        for j in l["rodadas"][r]:
            if not j.get("placar"):
                continue
            c, f = j["placar"]
            for nome, p, s in ((j["casa"], c, f), (j["fora"], f, c)):
                x = t[nome]
                x["j"] += 1
                x["gp"] += p
                x["gc"] += s
                r_ = "v" if p > s else ("d" if p < s else "e")
                x[r_] += 1
                x["ult"].append(r_.upper())
    lista = list(t.values())
    for x in lista:
        x["pts"] = 3 * x["v"] + x["e"]
        x["sg"] = x["gp"] - x["gc"]
        x["ult"] = x["ult"][-5:]
    lista.sort(key=lambda x: (-x["pts"], -x["sg"], -x["gp"], x["time"]))
    for i, x in enumerate(lista, 1):
        x["pos"] = i
    return lista


def completas(l):
    """Rodadas com todos os jogos (n_times/2) e placar."""
    meio = len(l["times"]) // 2
    ok = []
    for r in sorted(l["rodadas"], key=int):
        js = l["rodadas"][r]
        if len(js) >= meio and all(j.get("placar") for j in js):
            ok.append(int(r))
    return ok


def cmd_faltam(a):
    l = liga(base(), a.liga)
    hoje = datetime.date.today().isoformat()
    meio = len(l["times"]) // 2
    for r in range(1, int(l.get("n_rodadas", 38)) + 1):
        js = l["rodadas"].get(str(r), [])
        sem = [f"{j['casa']} x {j['fora']}" for j in js if j["data"] < hoje and not j.get("placar")]
        if len(js) < meio:
            print(f"rodada {r}: {len(js)} de {meio} jogos cadastrados")
        elif sem:
            print(f"rodada {r}: sem placar: " + "; ".join(sem))
    print("times sem escudo (wiki/escudo vazio):", ", ".join(n for n, t in l["times"].items() if not (t.get("wiki") or t.get("escudo"))) or "nenhum")


LINHAS = {"ft": (0.5, 1.5, 2.5), "ht": (0.5, 1.5, 2.5), "esc": tuple(x + 0.5 for x in range(7, 15)), "car": tuple(x + 0.5 for x in range(1, 6))}


def numeros(l):
    """Números dos jogos registrados (02/12/2026): gols (FT e 1º tempo), ambas marcam, escanteios, cartões e resultado.
    Só estatística, sem recomendação. Sempre recorte dos jogos registrados pelo TSP (regra 16)."""
    jogos = [j for js in l["rodadas"].values() for j in js if j.get("placar")]
    t = {}

    def reg(nome):
        return t.setdefault(nome, {"j": 0, "casa": {"j": 0, "v": 0, "e": 0, "d": 0}, "fora": {"j": 0, "v": 0, "e": 0, "d": 0},
                                   "ft": {str(x): 0 for x in LINHAS["ft"]}, "btts": 0,
                                   "ht_n": 0, "ht": {str(x): 0 for x in LINHAS["ht"]},
                                   "esc_n": 0, "esc": {str(x): 0 for x in LINHAS["esc"]}, "esc_soma": 0,
                                   "car_n": 0, "car": {str(x): 0 for x in LINHAS["car"]}, "car_soma": 0})
    for j in jogos:
        gc, gf = j["placar"]
        for lado, nome, gp, gs in (("casa", j["casa"], gc, gf), ("fora", j["fora"], gf, gc)):
            r = reg(nome)
            r["j"] += 1
            r[lado]["j"] += 1
            r[lado]["v" if gp > gs else "e" if gp == gs else "d"] += 1
            for x in LINHAS["ft"]:
                r["ft"][str(x)] += (gc + gf) > x
            r["btts"] += gc > 0 and gf > 0
            if j.get("intervalo"):
                r["ht_n"] += 1
                for x in LINHAS["ht"]:
                    r["ht"][str(x)] += sum(j["intervalo"]) > x
            if j.get("escanteios"):
                r["esc_n"] += 1
                r["esc_soma"] += sum(j["escanteios"])
                for x in LINHAS["esc"]:
                    r["esc"][str(x)] += sum(j["escanteios"]) > x
            if j.get("cartoes"):
                r["car_n"] += 1
                r["car_soma"] += sum(j["cartoes"])
                for x in LINHAS["car"]:
                    r["car"][str(x)] += sum(j["cartoes"]) > x

    def pct(a, b):
        return round(100 * a / b) if b else None

    times = {}
    for nome, r in t.items():
        times[nome] = {"jogos": r["j"],
                       "ft": {k: pct(v, r["j"]) for k, v in r["ft"].items()}, "ambas_sim": pct(r["btts"], r["j"]),
                       "ht": {k: pct(v, r["ht_n"]) for k, v in r["ht"].items()}, "ht_jogos": r["ht_n"],
                       "esc": {k: pct(v, r["esc_n"]) for k, v in r["esc"].items()}, "esc_jogos": r["esc_n"],
                       "esc_media": round(r["esc_soma"] / r["esc_n"], 1) if r["esc_n"] else None,
                       "car": {k: pct(v, r["car_n"]) for k, v in r["car"].items()}, "car_jogos": r["car_n"],
                       "car_media": round(r["car_soma"] / r["car_n"], 1) if r["car_n"] else None,
                       "casa": r["casa"], "fora": r["fora"]}
        times[nome]["ft"] = {k: pct(v, r["j"]) for k, v in r["ft"].items()}
    # Próximos jogos: média simples dos números das duas equipes; resultado pela campanha do mandante em casa e do visitante fora
    prox = []
    futuros = sorted((j for js in l["rodadas"].values() for j in js if not j.get("placar")), key=lambda j: (j["data"], j.get("hora", "")))
    for j in futuros[:30]:
        a, b = times.get(j["casa"]), times.get(j["fora"])
        if not a or not b:
            continue

        def med(x, y):
            return round((x + y) / 2) if x is not None and y is not None else None
        hc, af = a["casa"], b["fora"]
        res = None
        if hc["j"] and af["j"]:
            v = (hc["v"] / hc["j"] + af["d"] / af["j"]) / 2
            e = (hc["e"] / hc["j"] + af["e"] / af["j"]) / 2
            d_ = (hc["d"] / hc["j"] + af["v"] / af["j"]) / 2
            tot = v + e + d_ or 1
            res = {"casa": round(100 * v / tot), "empate": round(100 * e / tot)}
            res["fora"] = 100 - res["casa"] - res["empate"]
            res["amostra"] = [hc["j"], af["j"]]
        prox.append({"data": j["data"], "hora": j.get("hora", ""), "casa": j["casa"], "fora": j["fora"], "resultado": res,
                     "ft": {k: med(a["ft"][k], b["ft"][k]) for k in a["ft"]}, "ambas_sim": med(a["ambas_sim"], b["ambas_sim"]),
                     "ht": {k: med(a["ht"][k], b["ht"][k]) for k in a["ht"]},
                     "esc": {k: med(a["esc"][k], b["esc"][k]) for k in a["esc"]},
                     "car": {k: med(a["car"][k], b["car"][k]) for k in a["car"]},
                     "amostra": {"jogos": [a["jogos"], b["jogos"]], "ht": [a["ht_jogos"], b["ht_jogos"]],
                                 "esc": [a["esc_jogos"], b["esc_jogos"]], "car": [a["car_jogos"], b["car_jogos"]]}})
    datas = sorted(j["data"] for j in jogos)
    return {"times": times, "proximos": prox, "jogos": len(jogos), "de": datas[0] if datas else "", "ate": datas[-1] if datas else "",
            "com_intervalo": sum(1 for j in jogos if j.get("intervalo")), "com_escanteios": sum(1 for j in jogos if j.get("escanteios")),
            "com_cartoes": sum(1 for j in jogos if j.get("cartoes"))}


def cmd_gerar(a=None):
    d = base()
    out = {"_leia": "Gerado por ferramentas/ligas.py. Não edite.",
           "gerado": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).isoformat(timespec="minutes"), "ligas": {}}
    for s, l in d["ligas"].items():
        comp = completas(l)
        x = dict(l)
        x["tabela"] = tabela(l)
        x["rodadas_completas"] = comp
        jogadas = [int(r) for r, js in l["rodadas"].items() if any(j.get("placar") for j in js)]
        x["ultima_rodada"] = max(jogadas) if jogadas else 0
        x["completa"] = bool(jogadas) and comp == list(range(1, max(jogadas) + 1))
        x["numeros"] = numeros(l)
        out["ligas"][s] = x
    salvar(tsp.API / "ligas.json", out)
    print("api/ligas.json:", ", ".join(f"{s} ({len(l['rodadas'])} rodadas)" for s, l in d["ligas"].items()))


def cmd_validar(a=None):
    d = base()
    erros = 0
    for s, l in d["ligas"].items():
        for r, js in l["rodadas"].items():
            vistos = set()
            for j in js:
                for t in (j["casa"], j["fora"]):
                    if t in vistos:
                        print(f"! {s} rodada {r}: {t} joga duas vezes")
                        erros += 1
                    vistos.add(t)
                if j.get("placar") and not j.get("fontes"):
                    print(f"! {s} rodada {r}: {j['casa']} x {j['fora']} com placar sem fonte")
                    erros += 1
    print("ok" if not erros else f"{erros} problemas")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("criar"); [x.add_argument(f"--{k}", required=k in ("liga", "nome")) for k in ("liga", "nome", "temporada", "rodadas", "fonte-oficial", "zonas")]; x.set_defaults(f=cmd_criar)
    x = s.add_parser("time"); [x.add_argument(f"--{k}", required=k in ("liga", "nome")) for k in ("liga", "nome", "wiki", "slug", "escudo")]; x.set_defaults(f=cmd_time)
    x = s.add_parser("rodada"); x.add_argument("--liga", required=True); x.add_argument("--n", required=True, type=int); x.add_argument("--json", required=True); x.set_defaults(f=cmd_rodada)
    x = s.add_parser("lideres"); x.add_argument("--liga", required=True); x.add_argument("--json", required=True); x.set_defaults(f=cmd_lideres)
    x = s.add_parser("conferir"); x.add_argument("--liga", required=True); x.add_argument("--fonte", required=True); x.set_defaults(f=cmd_conferir)
    x = s.add_parser("faltam"); x.add_argument("--liga", required=True); x.set_defaults(f=cmd_faltam)
    s.add_parser("gerar").set_defaults(f=cmd_gerar)
    s.add_parser("validar").set_defaults(f=cmd_validar)
    a = p.parse_args()
    if getattr(a, "rodadas", None) is None and a.cmd == "criar":
        a.rodadas = 38
    a.f(a)
    if a.cmd == "gerar":  # 17/12/2026: painel das competições para o tema
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import painel_comp; painel_comp.gerar()
        import probabilidades; probabilidades.exportar()  # 18/12/2026: página de cada jogo (/jogo/<liga>/<casa>-x-<fora>/)


if __name__ == "__main__":
    main()
