#!/usr/bin/env python3
"""Banco de imagens autorizadas do TSP (02/12/2026, pedido do Thiago; regra 25 do CLAUDE.md).

Guarda fotos que o site PODE usar, para matérias e para uma necessidade extrema:
  - licença livre: Wikimedia Commons ou Flickr com CC0, domínio público, CC BY ou CC BY-SA (nada de NC/ND
    nem "todos os direitos reservados"; o site tem publicidade e recorta as fotos);
  - "oficial-clube": foto do site/rede oficial do clube, federação ou liga, usada com o crédito que eles publicam;
  - "tsp": foto da redação, enviada pelo Thiago ou miniatura de vídeo do próprio TSP.
Nunca foto de agência (AFP, Getty, Reuters, EFE...) nem de jornal/portal.

Uso:
  python3 ferramentas/banco_imagens.py adicionar --json ARQ   (uma imagem ou uma lista)
  python3 ferramentas/banco_imagens.py buscar TERMO [TERMO...] (por clube, estádio, pessoa, cidade ou tag)
  python3 ferramentas/banco_imagens.py listar [--tipo estadio|jogador|tecnico|torcida|cidade|escudo|jogo]
  python3 ferramentas/banco_imagens.py validar

Imagem (JSON):
  {"url": "https://upload.wikimedia.org/... (endereço direto da imagem)",
   "fonte": "https://commons.wikimedia.org/wiki/File:... (página onde está a licença/autor)",
   "credito": "Foto: Autor/Wikimedia Commons (CC BY-SA 4.0)",
   "licenca": "CC BY-SA 4.0" | "CC BY 2.0" | "CC0" | "domínio público" | "oficial-clube" | "tsp",
   "tipo": "estadio", "mostra": "o que a foto mostra, de verdade (ano quando souber)",
   "clubes": ["chelsea"], "pessoas": [], "local": "Stamford Bridge, Londres", "tags": ["premier league"],
   "conferida": true}   (true só depois de abrir e olhar a imagem)
"""
import json
import re
import sys
import hashlib
import argparse
import datetime
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARQ = RAIZ / "dados" / "banco_imagens.json"
LIVRES = re.compile(r"^(CC0|domínio público|CC BY(-SA)? \d\.\d( [a-z]{2})?|oficial-clube|tsp)$", re.I)
PROIBIDO = re.compile(r"afp|getty|reuters|efe\b|ap photo|associated press|lancenet|lance\.com|globo\.com|espn|uol\.com|"
                      r"estadao|folha|gazetaesportiva|terra\.com|sofascore|transfermarkt|ogol|fotmob|flashscore", re.I)
TIPOS = {"estadio", "jogador", "tecnico", "torcida", "cidade", "escudo", "jogo", "treino", "taca", "dirigente", "outro"}


def norm(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()


def base():
    if ARQ.exists():
        return json.loads(ARQ.read_text(encoding="utf-8"))
    return {"_leia": __doc__.split("\n\n")[0], "imagens": []}


def salvar(d):
    d["imagens"].sort(key=lambda x: (x.get("tipo", ""), x.get("local", ""), x["id"]))
    ARQ.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def checar(x):
    e = []
    if not str(x.get("url", "")).startswith("https://"):
        e.append("url https obrigatória")
    for k in ("fonte", "credito", "licenca", "mostra", "tipo"):
        if not x.get(k):
            e.append(f"falta {k}")
    if x.get("licenca") and not LIVRES.match(x["licenca"]):
        e.append(f"licença não aceita: {x['licenca']} (só CC0, domínio público, CC BY, CC BY-SA, oficial-clube, tsp)")
    if re.search(r"\bNC\b|\bND\b|non-?commercial|noderivs|all rights reserved|todos os direitos", json.dumps(x), re.I):
        e.append("licença NC/ND ou todos os direitos reservados não serve")
    if PROIBIDO.search(" ".join(str(x.get(k, "")) for k in ("url", "fonte", "credito"))):
        e.append("foto de agência/jornal/banco de estatística não é autorizada (regra 25)")
    if x.get("tipo") and x["tipo"] not in TIPOS:
        e.append(f"tipo: {', '.join(sorted(TIPOS))}")
    if x.get("conferida") is not True:
        e.append("abra e olhe a imagem antes e marque \"conferida\": true")
    return e


def cmd_adicionar(a):
    novos = json.loads(Path(a.json).read_text(encoding="utf-8"))
    d = base()
    urls = {i["url"] for i in d["imagens"]}
    n = 0
    for x in (novos if isinstance(novos, list) else [novos]):
        e = checar(x)
        if e:
            print(f"ERRO ({x.get('mostra', x.get('url', '?'))[:60]}): " + "; ".join(e))
            continue
        if x["url"] in urls:
            print("já no banco:", x["url"][-60:])
            continue
        x["id"] = hashlib.md5(x["url"].encode()).hexdigest()[:10]
        x["em"] = datetime.date.today().isoformat()
        x.setdefault("clubes", []); x.setdefault("pessoas", []); x.setdefault("tags", [])
        d["imagens"].append(x); urls.add(x["url"]); n += 1
    salvar(d)
    print(f"OK: {n} imagem(ns) nova(s); banco com {len(d['imagens'])}")


def cmd_buscar(a):
    t = [norm(x) for x in a.termos]
    for i in base()["imagens"]:
        alvo = norm(" ".join([i.get("mostra", ""), i.get("local", ""), " ".join(i.get("clubes", [])),
                              " ".join(i.get("pessoas", [])), " ".join(i.get("tags", [])), i.get("tipo", "")]))
        if all(x in alvo for x in t):
            print(f"{i['id']} | {i['tipo']} | {i['mostra'][:70]} | {i['credito']}\n    url: {i['url']}\n    fonte: {i['fonte']}")


def cmd_listar(a):
    d = base()["imagens"]
    por = {}
    for i in d:
        if a.tipo and i["tipo"] != a.tipo:
            continue
        por.setdefault(i["tipo"], []).append(i)
    for k, v in sorted(por.items()):
        print(f"{k}: {len(v)}")
        for i in v:
            print(f"  {i['id']} {i.get('local') or ', '.join(i.get('clubes', []))} — {i['mostra'][:60]}")


def cmd_validar(a):
    d = base()
    ruins = [(i.get("id"), checar(i)) for i in d["imagens"] if checar(i)]
    for i, e in ruins:
        print(i, "; ".join(e))
    print("Banco OK" if not ruins else f"{len(ruins)} com problema")
    sys.exit(1 if ruins else 0)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("adicionar"); x.add_argument("--json", required=True); x.set_defaults(f=cmd_adicionar)
    x = s.add_parser("buscar"); x.add_argument("termos", nargs="+"); x.set_defaults(f=cmd_buscar)
    x = s.add_parser("listar"); x.add_argument("--tipo"); x.set_defaults(f=cmd_listar)
    x = s.add_parser("validar"); x.set_defaults(f=cmd_validar)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
