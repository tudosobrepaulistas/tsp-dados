#!/usr/bin/env python3
"""Página pilar dos clubes e seleções do mundo (01/12/2026, pedido do Thiago): /clube-mundo/<slug>/.

Objetivo: a página que o torcedor brasileiro encontra no Google quando pesquisa um clube de fora
("elenco do Bayern", "títulos do Inter de Milão", "estádio do Huesca", "rival do Betis", "brasileiros no Porto"),
melhor que oGol e Transfermarkt: ficha, elenco, brasileiros e paulistas, títulos, rivais, estádio, história,
técnico, jogos e resultados (recorte do TSP), estatísticas, perguntas frequentes e notícias.

O site lê api/clubes_mundo.json (tema TSP Nova Era 1.17.3+) e junta com os jogos de api/jogos_mundo.json.

Uso:
  python3 ferramentas/clubes_mundo.py fila [--n 6]        clubes dos jogos do mundo sem ficha (destaques primeiro) ou com ficha velha
  python3 ferramentas/clubes_mundo.py adicionar --json ARQ.json   (mesmo slug = atualiza; confere fontes e campos)
  python3 ferramentas/clubes_mundo.py ver SLUG
  python3 ferramentas/clubes_mundo.py gerar               escreve api/clubes_mundo.json
  python3 ferramentas/clubes_mundo.py validar

Ficha (JSON) — tudo com fonte; o que não tiver fonte fica vazio e o site mostra "Em atualização":
  {"slug": "bayern-de-munique",            (o mesmo de /clube-mundo/<slug>/: veja `fila`)
   "nome": "Bayern de Munique", "nome_completo": "FC Bayern München", "apelidos": ["Bávaros", "Gigante da Baviera"],
   "tipo": "clube" | "selecao", "pais": "Alemanha", "cidade": "Munique", "fundacao": "1900-02-27",
   "cores": ["vermelho", "branco"], "liga": "Bundesliga",
   "estadio": {"nome": "Allianz Arena", "capacidade": 75024, "inauguracao": "2005", "cidade": "Munique"},
   "tecnico": {"nome": "...", "desde": "2025-..."}, "presidente": "...",
   "titulos": [{"nome": "Campeonato Alemão", "qtd": 34, "ultimo": "2025/26"}],
   "rivais": [{"nome": "Borussia Dortmund", "classico": "O Clássico (Der Klassiker)", "slug": "borussia-dortmund"}],
   "idolos": [{"nome": "Gerd Müller", "obs": "maior artilheiro da história do clube"}],
   "brasileiros": [{"nome": "...", "posicao": "...", "desde": "2025", "ex_paulista": "palmeiras", "id_radar": ""}],
   "brasileiros_historia": [{"nome": "Élber", "periodo": "1997-2003"}],
   "elenco": [{"nome": "...", "posicao": "Goleiro", "numero": 1, "nacionalidade": "Alemanha"}],
   "elenco_temporada": "2026/27", "elenco_fonte": "https://site-oficial/elenco",
   "historia": ["parágrafo 1 (nosso texto)", "parágrafo 2"],
   "curiosidades": ["..."],
   "faq": [["Quantos títulos alemães tem o Bayern?", "Resposta de até 55 palavras."]],
   "palavras_chave": ["elenco do Bayern", "títulos do Bayern", "estádio do Bayern"],
   "site_oficial": "https://...", "redes": {"instagram": "https://...", "x": "https://..."},
   "fontes": [{"nome": "Site oficial do Bayern", "url": "https://..."}, {"nome": "ge", "url": "https://..."}]}

Regras: as do CLAUDE.md. Dados da ficha (fundação, estádio, títulos, técnico, elenco) com fonte aceita: site oficial do
clube/liga/federação, imprensa da lista do CLAUDE.md e grandes jornais do país (diretrizes/internacional.md).
Wikipédia só como pista. oGol, Transfermarkt, Sofascore, FotMob: nunca como fonte nem copiados (e nada de raspagem).
Elenco: só do site oficial do clube (página de elenco), com a temporada. Texto sempre nosso.
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tsp  # noqa: E402
from pelo_mundo import slug, base_jogos  # noqa: E402

DADOS, API = tsp.DADOS, tsp.API
ARQ = DADOS / "clubes_mundo.json"
PROIBIDAS = re.compile(r"ogol\.|transfermarkt|sofascore|fotmob|flashscore|soccerway|besoccer|zerozero", re.I)


def base():
    return tsp.ler(ARQ, {"_leia": "Fichas dos clubes e seleções do mundo (página pilar /clube-mundo/<slug>/). "
                                  "Não edite à mão: use ferramentas/clubes_mundo.py.", "clubes": {}})


def salvar(arq, d):
    arq.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def erros_ficha(c):
    e = []
    for k in ("slug", "nome", "pais", "fontes"):
        if not c.get(k):
            e.append(f"falta '{k}'")
    if c.get("slug") and c["slug"] != slug(c["slug"]):
        e.append("slug só com letras minúsculas, números e hífen")
    fontes = c.get("fontes") or []
    if len(fontes) < 2:
        e.append("pelo menos 2 fontes")
    for f in fontes + [{"url": c.get("elenco_fonte", "")}]:
        u = str(f.get("url", ""))
        if u and (not u.startswith("https://") or PROIBIDAS.search(u)):
            e.append(f"fonte inválida ou proibida: {u}")
    if c.get("elenco") and not c.get("elenco_fonte"):
        e.append("elenco precisa de 'elenco_fonte' (página de elenco do site oficial) e 'elenco_temporada'")
    for q in c.get("faq") or []:
        if not (isinstance(q, list) and len(q) == 2) or len(str(q[1]).split()) > 60:
            e.append("faq: [pergunta, resposta de até 55 palavras]")
            break
    if c.get("fundacao") and not re.match(r"^\d{4}(-\d{2}-\d{2})?$", str(c["fundacao"])):
        e.append("fundacao: AAAA ou AAAA-MM-DD")
    return e


def cmd_adicionar(a):
    d = base()
    novos = json.loads(Path(a.json).read_text(encoding="utf-8"))
    for c in novos if isinstance(novos, list) else [novos]:
        e = erros_ficha(c)
        if e:
            sys.exit(f"{c.get('slug', '?')}: " + "; ".join(e))
        c["atualizado"] = datetime.date.today().isoformat()
        d["clubes"][c["slug"]] = c
        print("OK:", c["slug"], "-", c["nome"])
    salvar(ARQ, d)


def slugs_jogos():
    """slug -> (nome, prioridade). Prioridade: 0 = jogo na home, 1 = destaque, 2 = outro jogo do mundo."""
    api = tsp.ler(API / "jogos_mundo.json", {"dias": {}})
    out = {}
    for dia, lista in sorted(api["dias"].items(), reverse=True):
        for g in lista:
            pr = 0 if g.get("home") else (1 if g.get("destaque") else 2)
            for lado in ("casa", "fora"):
                s = g.get("slug_" + lado) or slug(g[lado])
                nome = g.get("rotulo_" + lado) or g[lado]
                if s not in out or pr < out[s][1]:
                    out[s] = (nome, pr, dia)
    return out


def cmd_fila(a):
    d = base()["clubes"]
    velho = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
    lista = []
    for s, (nome, pr, dia) in slugs_jogos().items():
        if s not in d:
            lista.append((pr, dia, s, nome, "sem ficha"))
        elif d[s].get("atualizado", "") < velho:
            lista.append((pr + 3, dia, s, nome, "ficha com mais de 60 dias"))
    lista.sort(key=lambda x: (x[0], x[1]))
    for pr, dia, s, nome, motivo in lista[: int(a.n)]:
        print(f"{s} | {nome} | {motivo} | {'home' if pr % 3 == 0 else 'destaque' if pr % 3 == 1 else 'jogo'} em {dia}")
    if not lista:
        print("em dia")


def cmd_ver(a):
    print(json.dumps(base()["clubes"].get(a.slug) or {}, ensure_ascii=False, indent=1))


def cmd_gerar(a=None):
    d = base()
    api = {"_leia": "Gerado por ferramentas/clubes_mundo.py. Não edite.",
           "gerado": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).isoformat(timespec="minutes"),
           "clubes": d["clubes"]}
    salvar(API / "clubes_mundo.json", api)
    print("api/clubes_mundo.json:", len(d["clubes"]), "fichas")


def cmd_validar(a=None):
    ruins = 0
    for s, c in base()["clubes"].items():
        e = erros_ficha(c)
        if e:
            ruins += 1
            print("!", s, "; ".join(e))
    print("ok" if not ruins else f"{ruins} fichas com problema")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("fila"); x.add_argument("--n", default="6"); x.set_defaults(f=cmd_fila)
    x = s.add_parser("adicionar"); x.add_argument("--json", required=True); x.set_defaults(f=cmd_adicionar)
    x = s.add_parser("ver"); x.add_argument("slug"); x.set_defaults(f=cmd_ver)
    s.add_parser("gerar").set_defaults(f=cmd_gerar)
    s.add_parser("validar").set_defaults(f=cmd_validar)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
