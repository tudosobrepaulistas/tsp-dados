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


if __name__ == "__main__":
    main()
