#!/usr/bin/env python3
"""Mercado da bola do TSP (temporada 2027): quem chega, quem sai e quem renova nos clubes paulistas.

O site lê api/mercado.json (tema TSP Nova Era) e mostra:
  - na home, um carrossel por bloco (Série A, Série B, Feminino, Paulistão A1 a A4);
  - a página /mercado-da-bola/ com tudo, filtrável por bloco e por clube;
  - na página de cada clube, "Mercado da bola" (chegadas, saídas e renovações) e o "Elenco 2027".

Uso:
  python3 ferramentas/mercado.py registrar --json ARQUIVO.json   (um movimento ou uma lista)
  python3 ferramentas/mercado.py remover ID
  python3 ferramentas/mercado.py listar [--dias 7] [--clube palmeiras]
  python3 ferramentas/mercado.py gerar      (escreve api/mercado.json)
  python3 ferramentas/mercado.py validar
  python3 ferramentas/mercado.py figurinhas [--clube ituano] [--max 10]   (fila de figurinhas com IA: prompt de cada reforço sem foto)
  python3 ferramentas/mercado.py figurinha ID --img ARQUIVO.png --ref URL_DA_FOTO_DE_REFERENCIA   (grava a figurinha pronta)

Movimento (JSON):
  {"data": "2026-11-13", "jogador": "Fulano", "posicao": "Atacante",
   "de": "Flamengo", "para": "Palmeiras",           (renovação: de = para)
   "de_slug": "", "para_slug": "palmeiras",          (clube paulista: endereço /times/<slug>/; em branco o sistema tenta achar)
   "tipo": "contratacao",                            (contratacao, emprestimo, venda, saida, retorno, renovacao, promovido, permanece)
   "situacao": "oficial",                            (oficial = clube anunciou; acertado = 2 veículos dizem que está fechado)
   "feminino": false, "obs": "contrato até dezembro de 2028",
   "foto": {"url": "https://...", "credito": "Fulano/Clube", "fonte": "https://página-da-foto"},   (opcional)
   "fontes": ["https://anuncio-oficial", "https://materia-de-veiculo-aceito"]}
  "de" pode ficar vazio só em contratação quando a fonte não diz de onde o jogador veio.
  Clubes pequenos (Paulistão A2 a A4, sem site): vale 1 matéria de veículo aceito que relata o anúncio oficial do clube,
  marcando "anuncio_do_clube": true (situacao "oficial").

Regras (as mesmas da base): nada inventado, 2 fontes aceitas (CLAUDE.md). oGol e Transfermarkt podem ser consultados
como referência para descobrir e conferir movimentos, mas não valem como fonte e nada é copiado deles.
Boato/sondagem não entra. Sem foto oficial com crédito, o site mostra a inicial do jogador.
"""
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tsp  # noqa: E402

DADOS, API = tsp.DADOS, tsp.API
ARQ = DADOS / "mercado.json"
TIPOS = {"contratacao": "Contratação", "emprestimo": "Empréstimo", "venda": "Venda", "saida": "Saída",
         "retorno": "Volta de empréstimo", "renovacao": "Renovação", "promovido": "Subiu da base",
         "permanece": "Segue no elenco"}  # permanece: fonte diz que continua (não aparece no feed do mercado, só no Elenco 2027)
SITUACOES = {"oficial": "Oficial", "acertado": "Acertado"}
FEM = {"corinthians": "corinthians-feminino", "palmeiras": "palmeiras-feminino", "sao paulo": "sao-paulo-feminino",
       "santos": "santos-feminino", "ferroviaria": "ferroviaria-feminino", "bragantino": "red-bull-bragantino-feminino",
       "red bull bragantino": "red-bull-bragantino-feminino", "mirassol": "mirassol-feminino", "taubate": "taubate-feminino"}


def base():
    return tsp.ler(ARQ, {"_leia": "Movimentos do mercado da bola. Não edite à mão: use ferramentas/mercado.py.", "temporada": 2027, "itens": []})


def paulistas():
    return tsp.ler(DADOS / "clubes_paulistas.json", {"clubes": {}})["clubes"]


def norm(s):
    return tsp.slug(s or "").replace("-", " ")


def resolver(nome, slug_dado, feminino, tm, pl):
    """Devolve (slug_tsp, id_base, chave_base) do clube."""
    chave_b, id_b = "", 0
    for k, v in tm.items():
        if norm(v["nome"]) == norm(nome) or k == tsp.slug(nome):
            chave_b, id_b = k, v["id"]
            if not slug_dado:
                slug_dado = v.get("slug_tsp", "")
            break
    if feminino:
        n = norm(nome).replace(" feminino", "")
        slug_dado = slug_dado if slug_dado.endswith("feminino") else FEM.get(n, "")
        id_b = 0  # escudo do feminino vem do clube no site
    if slug_dado not in pl:
        slug_dado = ""
    return slug_dado, id_b, chave_b


# Treinador entra no mercado e no elenco (15/11/2026); tem página própria no site (/mercado-da-bola/treinadores/)
# Comissão técnica (20/11/2026, pedido do Thiago): auxiliar, preparador físico e treinador de goleiros entram como o treinador
COMISSAO = ("Treinador", "Auxiliar técnico", "Preparador físico", "Treinador de goleiros")
POS_MC = tsp.POSICOES + COMISSAO


def checar_ficha(fc):
    """Ficha técnica (card): natural, idade (com a data em que a fonte disse), clubes anteriores, contrato. Tudo com fonte."""
    e = []
    if not fc:
        return e
    if not isinstance(fc, dict):
        return ["ficha precisa ser um objeto {natural, idade, idade_em, clubes_anteriores, contrato, fonte}"]
    if not str(fc.get("fonte", "")).startswith("https://") or tsp.FONTE_RUIM.search(str(fc.get("fonte", ""))):
        e.append("ficha precisa de 'fonte' (anúncio oficial ou matéria aceita)")
    if fc.get("idade") and not fc.get("idade_em"):
        e.append("ficha: 'idade' precisa de 'idade_em' (AAAA-MM-DD da fonte), para a idade não envelhecer errada")
    return e


def checar(m, tm, pl):
    e = []
    try:
        datetime.date.fromisoformat(str(m.get("data", "")))
    except ValueError:
        e.append("data = AAAA-MM-DD (dia do anúncio)")
    for c in ("jogador",) + (() if m.get("tipo") == "saida" else ("para",)):
        if not str(m.get(c, "")).strip():
            e.append(f"falta '{c}'")
    if not str(m.get("de", "")).strip() and m.get("tipo") not in ("contratacao", "promovido"):
        e.append("falta 'de' (só pode ficar vazio em contratação/promovido quando a fonte não diz de onde veio)")
    if m.get("posicao") and m["posicao"] not in POS_MC:
        e.append(f"posicao: {', '.join(POS_MC)}")
    if m.get("tipo") not in TIPOS:
        e.append(f"tipo: {', '.join(TIPOS)}")
    if m.get("situacao") not in SITUACOES:
        e.append("situacao: oficial ou acertado (boato não entra)")
    f = [str(u) for u in m.get("fontes", [])]
    if m.get("anuncio_do_clube") and m.get("situacao") != "oficial":
        e.append("anuncio_do_clube só vale com situacao oficial")
    minimo = 1 if m.get("anuncio_do_clube") else 2
    if len(set(f)) < minimo or any(not u.startswith("https://") or tsp.FONTE_RUIM.search(u) for u in f):
        e.append("fontes: 2 links https de fontes aceitas (ou 1 matéria de veículo aceito que relata o anúncio oficial do clube, com anuncio_do_clube: true); oGol/Transfermarkt só como referência")
    ft = m.get("foto")
    if ft and (not str(ft.get("url", "")).startswith("https://") or not ft.get("credito") or not ft.get("fonte")):
        e.append("foto precisa de url https, credito e fonte")
    if m.get("nascimento"):
        try:
            datetime.date.fromisoformat(str(m["nascimento"]))
        except ValueError:
            e.append("nascimento = AAAA-MM-DD (só com fonte)")
    nm = m.get("numeros_2026")
    # 15/11/2026: o Thiago liberou o oGol como fonte dos números do card (jogos, minutos, gols, assistências e clubes de 2026)
    fn = str((nm or {}).get("fonte", ""))
    if nm and (not fn.startswith("https://") or (tsp.FONTE_RUIM.search(fn) and "ogol.com.br/jogador/" not in fn)):
        e.append("numeros_2026 precisa de 'fonte' (matéria aceita ou página do jogador no oGol)")
    if m.get("carreira") and ("ogol.com.br/jogador/" not in str(m.get("carreira_fonte", "")) and not str(m.get("carreira_fonte", "")).startswith("https://")):
        e.append("carreira precisa de carreira_fonte (página do jogador no oGol ou matéria)")
    e += checar_ficha(m.get("ficha"))
    for sl in m.get("selos", []):
        if not isinstance(sl, dict) or not sl.get("texto") or not str(sl.get("fonte", "")).startswith("https://") or tsp.FONTE_RUIM.search(str(sl.get("fonte", ""))):
            e.append("selos: lista de {texto, fonte} (título/acesso de 2026 citado em fonte aceita)")
    for lado in ("de", "para"):
        s = m.get(f"{lado}_slug", "")
        if s and s not in pl:
            e.append(f"{lado}_slug '{s}' não é clube paulista do site (dados/clubes_paulistas.json)")
    sd = resolver(m.get("de", ""), m.get("de_slug", ""), m.get("feminino"), tm, pl)[0]
    sp = resolver(m.get("para", ""), m.get("para_slug", ""), m.get("feminino"), tm, pl)[0]
    if not sd and not sp:
        e.append("nenhum dos clubes é paulista do site: preencha de_slug ou para_slug")
    if m.get("tipo") == "saida" and not str(m.get("de", "")).strip():
        e.append("saída precisa de 'de' (clube que perde o jogador)")
    return e


def cmd_registrar(a):
    tm, pl = tsp.times(), paulistas()
    x = json.loads(Path(tsp.opc(a, "--json")).read_text(encoding="utf-8"))
    novos = x if isinstance(x, list) else [x]
    b = base()
    ids = {m["id"]: i for i, m in enumerate(b["itens"])}
    erros = 0
    for m in novos:
        m.setdefault("feminino", False)
        e = checar(m, tm, pl)
        if e:
            print(f"ERRO ({m.get('jogador', '?')}):\n  " + "\n  ".join(e))
            erros += 1
            continue
        m["id"] = m.get("id") or tsp.slug(f"{m['data']}-{m['jogador']}-{m['para']}")
        m["atualizado"] = tsp.iso(tsp.agora())
        if m["id"] in ids:
            b["itens"][ids[m["id"]]] = m
            print(f"OK (atualizado): {m['jogador']} · {m['de']} → {m['para']}")
        else:
            b["itens"].append(m)
            ids[m["id"]] = len(b["itens"]) - 1
            print(f"OK: {m['jogador']} · {m['de']} → {m['para']} ({TIPOS[m['tipo']]})")
    b["itens"].sort(key=lambda m: (m["data"], m["id"]), reverse=True)
    tsp.gravar(ARQ, b)
    if erros:
        sys.exit(1)


def cmd_remover(a):
    b = base()
    antes = len(b["itens"])
    b["itens"] = [m for m in b["itens"] if m["id"] != a[0]]
    tsp.gravar(ARQ, b)
    print("removido" if len(b["itens"]) < antes else "id não encontrado")


def cmd_listar(a):
    dias = int(tsp.opc(a, "--dias", "3650"))
    cl = tsp.opc(a, "--clube")
    lim = (datetime.date.today() - datetime.timedelta(days=dias)).isoformat()
    n = 0
    for m in base()["itens"]:
        if m["data"] >= lim and (not cl or cl in (m.get("de_slug"), m.get("para_slug"), tsp.slug(m["de"]), tsp.slug(m["para"]))):
            print(f"{m['data']} | {m['jogador']} | {m['de']} → {m['para']} | {m['tipo']} | {m['situacao']} | {m['id']}")
            n += 1
    print(f"{n} movimento(s)")


def foto_do_elenco(nome, chaves):
    for k in chaves:
        el = tsp.ler(DADOS / "elencos" / f"{k}.json") if k else None
        for j in (el or {}).get("jogadores", []):
            if norm(j.get("nome")) == norm(nome) and j.get("foto", {}).get("url"):
                return j["foto"]
    return None


def numeros_da_base(nome, chaves):
    """Números de 2026 do jogador na base do TSP (jogos com escalação conferida em fonte aceita)."""
    for k in chaves:
        t = tsp.ler(API / "times" / f"{k}.json") if k else None
        for j in (t or {}).get("jogadores", []):
            if norm(j.get("nome")) == norm(nome) and j.get("jogos"):
                return {"jogos": j["jogos"], "gols": j.get("gols", 0), "minutos": j.get("min", 0),
                        "minutos_estimados": bool(j.get("min_est")), "clube": t.get("nome", ""), "clubes": [t.get("nome", "")],
                        "fonte": "Base TSP (fichas técnicas conferidas)"}
    return None


def nascimento_do_elenco(nome, chaves):
    for k in chaves:
        el = tsp.ler(DADOS / "elencos" / f"{k}.json") if k else None
        for j in (el or {}).get("jogadores", []):
            if norm(j.get("nome")) == norm(nome) and j.get("nascimento"):
                return j["nascimento"]
    return None


def escudos_extra():
    """Escudos de clubes não paulistas (dados/escudos_extra.json). Aceita o nome com sufixo: "City London (PR)" acha "City London"."""
    mp = tsp.ler(DADOS / "escudos_extra.json", {}).get("escudos", {})

    def achar(nome):
        nome = (nome or "").strip()
        if not nome:
            return ""
        if nome in mp:
            return mp[nome]
        base_nome = re.sub(r"\s*\(.*?\)\s*$", "", nome)
        return mp.get(base_nome, "")
    return achar


def cmd_gerar(a):
    tm, pl = tsp.times(), paulistas()
    b = base()
    esc = escudos_extra()
    saida = []
    for m in b["itens"]:
        if checar(m, tm, pl):
            continue
        sd, idd, cd = resolver(m["de"], m.get("de_slug", ""), m.get("feminino"), tm, pl)
        sp, idp, cp = resolver(m["para"], m.get("para_slug", ""), m.get("feminino"), tm, pl)
        # O movimento aparece no bloco do clube "dono": quem chega/renova (para) ou quem perde o jogador (de, em saída/venda).
        dono = sd if m["tipo"] in ("saida", "venda") else sp
        if m["tipo"] == "emprestimo" and not sp:
            dono = sd
        blocos = sorted(set(pl.get(dono or sd or sp, [])))
        foto = m.get("foto") or foto_do_elenco(m["jogador"], [cp, cd])
        numeros = m.get("numeros_2026") or numeros_da_base(m["jogador"], [cd, cp] if m["tipo"] != "renovacao" else [cp])
        nasc = m.get("nascimento") or nascimento_do_elenco(m["jogador"], [cp, cd])
        carreira = [dict(c, escudo=esc(c["clube"])) if esc(c["clube"]) else c for c in m.get("carreira", [])]
        if numeros and numeros.get("clubes"):
            numeros = dict(numeros, escudos={c: esc(c) for c in numeros["clubes"] if esc(c)})
        saida.append({"id": m["id"], "data": m["data"], "jogador": m["jogador"], "posicao": m.get("posicao", ""),
                      "tipo": m["tipo"], "tipo_nome": TIPOS[m["tipo"]], "situacao": m["situacao"],
                      "feminino": bool(m.get("feminino")), "obs": m.get("obs", ""),
                      "de": {"nome": m["de"], "slug": sd, "id": idd, "escudo": esc(m["de"])},
                      "para": {"nome": m["para"], "slug": sp, "id": idp, "escudo": esc(m["para"])},
                      "blocos": blocos, "foto": foto or {}, "fontes": m["fontes"][:3],
                      "nascimento": nasc or "", "numeros": numeros or {}, "selos": m.get("selos", []),
                      "carreira": carreira, "carreira_fonte": m.get("carreira_fonte", ""),
                      "ficha": ficha_pub(m.get("ficha")), "comissao": m.get("posicao", "") in COMISSAO,
                      "dono": dono})
    feed = [x for x in saida if x["tipo"] != "permanece"]
    tsp.gravar(API / "mercado.json", {"gerado": tsp.iso(tsp.agora()), "temporada": b.get("temporada", 2027),
                                      "tipos": TIPOS, "itens": feed})
    print(f"OK: api/mercado.json com {len(feed)} movimento(s) ({len(saida) - len(feed)} 'segue no elenco' só no elenco)")
    print(f"OK: api/elencos.json com {gerar_elencos(saida, tm, pl)} elenco(s)")


def ficha_pub(fc):
    """Ficha para o site: sem a fonte interna, com a idade já calculada para hoje quando só se sabe a idade anunciada."""
    if not fc:
        return {}
    f = {k: v for k, v in fc.items() if k not in ("fonte",)}
    if fc.get("idade") and fc.get("idade_em"):
        anos = (datetime.date.today() - datetime.date.fromisoformat(fc["idade_em"])).days // 365
        f["idade"] = int(fc["idade"]) + anos
    return f


CHEGA = {"contratacao", "emprestimo", "retorno", "promovido"}
SAI = {"venda", "saida", "emprestimo"}


def gerar_elencos(itens, tm, pl):
    """Elenco 2027 de cada clube paulista do site: elenco do site oficial (dados/elencos) + chegadas oficiais do mercado,
    sem quem saiu oficialmente. Chave = endereço do clube no site."""
    saida = {}
    for f in sorted((DADOS / "elencos").glob("*.json")):
        el = tsp.ler(f)
        s = tm.get(f.stem, {}).get("slug_tsp") or (f.stem if f.stem in pl else "")
        if not s or not el:
            continue
        saida[s] = {"atualizado": el.get("atualizado", ""), "fonte": el.get("fonte", ""),
                    "jogadores": [dict(j) for j in el.get("jogadores", [])], "chegaram": [], "sairam": []}
    # jogadores do elenco oficial ganham os números de 2026 da base
    for s_, el in saida.items():
        chave = next((k for k, v in tm.items() if v.get("slug_tsp") == s_), "")
        for j in el["jogadores"]:
            n = numeros_da_base(j["nome"], [chave]) if chave else None
            if n:
                j["numeros"] = n
    for m in sorted(itens, key=lambda m: m["data"]):
        if m["situacao"] != "oficial":
            continue
        p0 = m["para"]["slug"]
        if p0 and p0 not in saida and (m["tipo"] in CHEGA or m["tipo"] in ("renovacao", "permanece")):
            saida[p0] = {"atualizado": m["data"], "fonte": "", "em_montagem": True, "jogadores": [], "chegaram": [], "sairam": []}
        if m["tipo"] in ("renovacao", "permanece"):
            el = saida.get(p0)
            if el is not None:
                j = next((x for x in el["jogadores"] if norm(x["nome"]) == norm(m["jogador"])), None)
                if not j:
                    j = {"nome": m["jogador"], "posicao": m["posicao"]}
                    el["jogadores"].append(j)
                j.update({"renovou": m["tipo"] == "renovacao", "segue": m["tipo"] == "permanece", "foto": j.get("foto") or m["foto"] or None,
                          "numeros": m["numeros"] or j.get("numeros"), "selos": m["selos"],
                          "ficha": m.get("ficha") or j.get("ficha") or {}, "comissao": m.get("comissao", False)})
                el["atualizado"] = max(el["atualizado"], m["data"])
            continue
        d, p = m["de"]["slug"], m["para"]["slug"]
        if d in saida and m["tipo"] in SAI and d != p:
            antes = len(saida[d]["jogadores"])
            saida[d]["jogadores"] = [j for j in saida[d]["jogadores"] if norm(j["nome"]) != norm(m["jogador"])]
            saida[d]["sairam"].append({"nome": m["jogador"], "para": m["para"]["nome"], "tipo": m["tipo_nome"], "data": m["data"],
                                       "estava_no_elenco": len(saida[d]["jogadores"]) < antes})
        if p in saida and m["tipo"] in CHEGA and d != p:
            saida[p]["atualizado"] = max(saida[p]["atualizado"], m["data"])
            if not any(norm(j["nome"]) == norm(m["jogador"]) for j in saida[p]["jogadores"]):
                saida[p]["jogadores"].append({"nome": m["jogador"], "posicao": m["posicao"], "foto": m["foto"] or None, "novo": True,
                                              "numeros": m["numeros"], "selos": m["selos"], "nascimento": m["nascimento"],
                                              "de": m["de"]["nome"], "ficha": m.get("ficha") or {},
                                              "comissao": m.get("comissao", False)})
            else:
                for j in saida[p]["jogadores"]:
                    if norm(j["nome"]) == norm(m["jogador"]):
                        j["novo"] = True
            saida[p]["chegaram"].append({"nome": m["jogador"], "de": m["de"]["nome"], "tipo": m["tipo_nome"], "data": m["data"]})
    # Comissões técnicas que seguem no clube (sem movimento no mercado): dados/comissoes.json
    com = tsp.ler(DADOS / "comissoes.json") or {}
    for s_, lista in (com.get("clubes") or {}).items():
        if s_ not in pl:
            continue
        el = saida.setdefault(s_, {"atualizado": "", "fonte": "", "em_montagem": True, "jogadores": [], "chegaram": [], "sairam": []})
        for c in lista:
            if checar_comissao(c):
                continue
            if any(norm(j["nome"]) == norm(c["nome"]) for j in el["jogadores"]):
                continue
            el["jogadores"].append({"nome": c["nome"], "posicao": c["funcao"], "foto": c.get("foto") or None, "comissao": True,
                                    "nascimento": c.get("nascimento", ""), "ficha": ficha_pub(c.get("ficha")),
                                    "selos": c.get("selos", []), "desde": c.get("desde", "")})
    tsp.gravar(API / "elencos.json", {"gerado": tsp.iso(tsp.agora()), "temporada": 2027, "clubes": saida})
    return len(saida)


PRIORIDADE = ["a", "b", "fem", "d1", "d2", "d3", "d4"]
PROMPT = ("Gere uma imagem: retrato para FIGURINHA DE ÁLBUM DE FUTEBOL, formato quadrado 1:1, estilo foto de estúdio "
          "levemente ilustrada, do jogador da PRIMEIRA imagem anexada, com rosto e cabelo fiéis à referência. Ele veste a camisa "
          "OFICIAL DA TEMPORADA 2026 do {clube} (mesmo modelo, cores e desenho da camisa que o clube usou em 2026; cores: {cores}), "
          "com o escudo do clube no peito, do lado esquerdo do jogador, EXATAMENTE como na SEGUNDA imagem anexada. "
          "SEM patrocinadores, SEM marcas de anunciantes, SEM número e SEM nenhum outro texto. Do peito para cima, de frente, "
          "fundo liso em degradê das cores do clube, sem moldura. (Se a referência não mostrar a camisa 2026, anexe também uma foto "
          "oficial do time com a camisa 2026.)")


def checar_comissao(c):
    e = []
    if not c.get("nome") or c.get("funcao") not in COMISSAO:
        e.append(f"comissao: nome e funcao ({', '.join(COMISSAO)})")
    f = [str(u) for u in c.get("fontes", [])]
    if not f or any(not u.startswith("https://") or tsp.FONTE_RUIM.search(u) for u in f):
        e.append(f"comissao {c.get('nome')}: fontes (anúncio oficial do clube ou matéria aceita que diga que ele é o {c.get('funcao')} hoje)")
    return e + checar_ficha(c.get("ficha"))


def cmd_figurinhas(a):
    """Fila de figurinhas: reforços (chegadas) sem foto, por prioridade de bloco."""
    tm, pl = tsp.times(), paulistas()
    cl, mx = tsp.opc(a, "--clube"), int(tsp.opc(a, "--max", "10"))
    cores = tsp.ler(DADOS / "cores_clubes.json", {})
    fila = []
    for m in base()["itens"]:
        if m.get("foto") or m["tipo"] not in CHEGA or m["situacao"] != "oficial":
            continue
        sp = resolver(m["para"], m.get("para_slug", ""), m.get("feminino"), tm, pl)[0]
        if cl and cl != sp:
            continue
        bl = pl.get(sp, ["d4"])
        fila.append((min(PRIORIDADE.index(b) for b in bl), m, sp))
    fila.sort(key=lambda x: (x[0], x[1]["data"]), reverse=False)
    for _, m, sp in fila[:mx]:
        print(f"--- {m['id']}\nPROMPT: " + PROMPT.format(clube=m["para"], cores=cores.get(sp, "cores oficiais"),
              ))
        print("FONTES (procure a foto oficial de anúncio):", " ".join(m["fontes"]))
    print(f"{len(fila)} reforço(s) sem figurinha")
    print("Lembrete: figurinha só com foto oficial de referência do jogador; sem referência, não gere (nada de rosto inventado).")


def cmd_figurinha(a):
    """Grava a figurinha gerada: converte para webp 400x400 em api/figurinhas/ e liga ao movimento."""
    from PIL import Image
    mid, img, ref = a[0], tsp.opc(a, "--img"), tsp.opc(a, "--ref")
    if not ref.startswith("https://"):
        raise SystemExit("ERRO: --ref = link https da foto oficial usada como referência")
    b = base()
    m = next((x for x in b["itens"] if x["id"] == mid), None)
    arq_gravar = ARQ
    if not m:
        # membro de comissão técnica que segue no clube (dados/comissoes.json, campo "id")
        b = tsp.ler(DADOS / "comissoes.json") or {}
        m = next((c for lista in (b.get("clubes") or {}).values() for c in lista if c.get("id") == mid), None)
        arq_gravar = DADOS / "comissoes.json"
        if m:
            m["jogador"] = m["nome"]
    if not m:
        raise SystemExit("id não encontrado")
    destino = API / "figurinhas" / f"{mid}.webp"
    destino.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(img).convert("RGBA")
    esc = tsp.opc(a, "--escudo")
    if esc:
        from PIL import ImageFilter
        cx, cy = (float(x) for x in tsp.opc(a, "--pos", "0.645,0.665").split(","))
        e = Image.open(esc).convert("RGBA")
        w = int(im.width * 0.085)
        e = e.resize((w, int(w * e.height / e.width)), Image.LANCZOS)
        sombra = Image.new("RGBA", e.size, (0, 0, 0, 0))
        sombra.putalpha(e.split()[3].point(lambda v: int(v * 0.45)))
        sombra = sombra.filter(ImageFilter.GaussianBlur(3))
        x, y = int(im.width * cx - e.width / 2), int(im.height * cy - e.height / 2)
        im.alpha_composite(sombra, (x + 3, y + 4))
        im.alpha_composite(e, (x, y))
    im = im.convert("RGB")
    lado = min(im.size)
    im = im.crop(((im.width - lado) // 2, 0, (im.width + lado) // 2, lado)).resize((400, 400), Image.LANCZOS)
    im.save(destino, "WEBP", quality=82)
    m["foto"] = {"url": f"https://raw.githubusercontent.com/tudosobrepaulistas/tsp-dados/main/api/figurinhas/{mid}.webp",
                 "credito": "Montagem com IA (ilustrativa) · TSP", "fonte": ref, "ia": True,
                 "em": tsp.iso(tsp.agora())}  # quando a figurinha foi publicada (home mostra as mais recentes)
    if arq_gravar != ARQ:
        m.pop("jogador", None)
    tsp.gravar(arq_gravar, b)
    print(f"OK: figurinha de {m.get('jogador') or m.get('nome')} gravada ({destino.name})")


def cmd_validar(a):
    tm, pl = tsp.times(), paulistas()
    erros = 0
    vistos = set()
    for m in base()["itens"]:
        e = checar(m, tm, pl)
        if m["id"] in vistos:
            e.append("id repetido")
        vistos.add(m["id"])
        if e:
            erros += 1
            print(f"ERRO {m['id']}: " + "; ".join(e))
    for s_, lista in ((tsp.ler(DADOS / "comissoes.json") or {}).get("clubes") or {}).items():
        if s_ not in pl:
            erros += 1
            print(f"ERRO comissoes.json: '{s_}' não é clube paulista do site")
        for c in lista:
            e = checar_comissao(c)
            if e:
                erros += 1
                print(f"ERRO comissoes.json {s_}: " + "; ".join(e))
    print("Mercado OK" if not erros else f"{erros} erro(s)")
    if erros:
        sys.exit(1)


if __name__ == "__main__":
    c, resto = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    {"registrar": cmd_registrar, "remover": cmd_remover, "listar": cmd_listar, "gerar": cmd_gerar,
     "validar": cmd_validar, "figurinhas": cmd_figurinhas, "figurinha": cmd_figurinha}.get(c, lambda a: print(__doc__))(resto)
