#!/usr/bin/env python3
"""Base de jogos do Tudo Sobre Paulista (TSP). Só biblioteca padrão do Python.

Comandos (rodar na raiz do repositório):
  python3 ferramentas/tsp.py agenda [--horas 24]
      Jogos das próximas N horas agrupados por horário de início, com a hora da conferência
      (início + 2h10), e os jogos "pendentes" (já deveriam ter terminado e estão sem resultado).
  python3 ferramentas/tsp.py jogo-novo --comp serie_a --data "2026-10-28 19:30" --casa "Santos" --fora "Palmeiras"
      [--rodada 33] [--fase "Semifinal - ida"] [--grupo A] [--estadio "Vila Belmiro"] [--cidade "Santos"] [--fonte URL]
      [--obs "Horário e estádio a definir pela FPF"] [--fonte-calendario "Tabela oficial FPF (PDF ...)"]
      --data só com o dia ("2027-01-17") = horário a definir: o jogo fica marcado sem_hora (status TBD no site) até o remarcar.
      --fonte-calendario: de onde vieram data/rodada (tabela oficial). NÃO conta como fonte de resultado.
  python3 ferramentas/tsp.py remarcar ID --data "2026-10-29 21:30" [--obs "Remarcado pela CBF"] [--fonte URL]
  python3 ferramentas/tsp.py resultado ID --placar 2x1 --fontes URL1 URL2 [--penaltis 4x3]
      [--gols "casa|Fulano|23|normal; fora|Beltrano|45+2|penalti; casa|Ciclano|80|contra"]
      (tipo: normal, penalti ou contra; "contra" = gol contra a favor do lado indicado)
  python3 ferramentas/tsp.py ocorrencia ID --status atrasado|em_andamento|adiado|suspenso|cancelado
      --obs "o que aconteceu" [--parcial 1x0 --minuto 75] [--fontes URL ...]
  python3 ferramentas/tsp.py prejogo ID --json ARQUIVO.json
      Grava o pré-jogo (onde assistir, prováveis escalações, análise, retrospecto, estádio). Formato em diretrizes/prejogo.md.
      Só os campos enviados mudam; envie "provaveis" de novo para atualizar perto do jogo.
  python3 ferramentas/tsp.py escalacao ID --json ARQUIVO.json
      Escalações CONFIRMADAS do jogo (da ficha técnica de matéria aceita ou do site oficial), linhas separadas por ";":
      {"casa": {"tecnico": "Abel Ferreira", "time": "Weverton; Giay, Gustavo Gómez, Murilo, Piquerez; Aníbal, Andreas; Felipe Anderson, Vitor Roque, Facundo Torres",
                "entraram": [{"jogador": "Maurício", "saiu": "Andreas", "minuto": "60"}]}, "fora": {...}, "fontes": ["https://..."]}
  python3 ferramentas/tsp.py elenco CHAVE --json ARQUIVO.json
      Elenco atual do time (site oficial do clube): {"fonte": "https://...", "jogadores": [{"nome": "Weverton", "posicao": "Goleiro", "numero": 21}, ...]}
      posicao: Goleiro, Zagueiro, Lateral, Volante, Meia, Atacante.
  python3 ferramentas/tsp.py competicao-nova --chave baiano --nome "Campeonato Baiano" [--temporada 2026] [--formato historico]
      Competição da temporada dos times das Séries A e B (estaduais, Nordestão, Copa Verde...). "historico" = sem tabela calculada.
  python3 ferramentas/tsp.py jogo-passado --comp baiano --data "2026-01-18 16:00" --casa "Vitória" --fora "Bahia" --placar 1x1
      --fontes URL1 URL2 [--fase "Final - ida"] [--rodada 3] [--estadio X] [--cidade Y] [--penaltis 4x3] [--gols "..."] [--esc ARQUIVO.json]
      Jogo já disputado (preenchimento da temporada): cria, registra o resultado (2 fontes) e, com --esc, a escalação.
  python3 ferramentas/tsp.py rodada-passada --json ARQUIVO.json
      Rodada inteira já disputada de uma vez (preencher a temporada gastando pouco): valida TUDO antes de gravar.
      {"comp": "serie_a", "rodada": 1, "fontes_rodada": ["URL matéria 1", "URL matéria 2"],
       "jogos": [{"data": "2026-01-28 19:30", "casa": "Atlético-MG", "fora": "Palmeiras", "placar": "2x2",
                  "estadio": "Arena MRV", "cidade": "Belo Horizonte", "gols": "casa|Hulk|30|penalti", "fontes": []}]}
      Cada jogo precisa de 2 fontes de sites diferentes (as da rodada + as do jogo). Time desconhecido = ERRO (não cadastra).
      "data" sem hora ("2026-01-28") só para jogo com mais de 75 dias (fica marcado sem_hora e o site não mostra horário).
  python3 ferramentas/tsp.py rodadas-faltando [--comp serie_a]
      Rodadas já disputadas das Séries A e B com menos de 10 jogos encerrados (guia: diretrizes/rodadas-passadas.md).
  python3 ferramentas/tsp.py calcular      → gera api/tsp.json (o que o site lê), classificações e artilharia
  python3 ferramentas/tsp.py validar       → confere a base (placar x gols, times, datas)
Horários sempre de Brasília (UTC-3).
"""
import datetime
import sys as _sys
_sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import json
from urllib.parse import urlparse
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
API = RAIZ / "api"
PREV = {}
BRT = datetime.timezone(datetime.timedelta(hours=-3))
CONFERIR_APOS = datetime.timedelta(hours=2, minutes=10)
FINAIS = {"encerrado"}
ABERTOS = {"agendado", "atrasado", "em_andamento"}
STATUS = {"agendado": "NS", "atrasado": "NS", "em_andamento": "LIVE", "encerrado": "FT", "adiado": "PST",
          "suspenso": "SUSP", "cancelado": "CANC"}


def ler(p, padrao=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return padrao


def gravar(p, dados):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def slug(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def agora():
    return datetime.datetime.now(BRT)


def data(s):
    s = s.strip().replace("T", " ")
    d = datetime.datetime.strptime(s[:16], "%Y-%m-%d %H:%M")
    return d.replace(tzinfo=BRT)


def iso(d):
    return d.astimezone(BRT).strftime("%Y-%m-%dT%H:%M:00-03:00")


def opc(a, nome, padrao=""):
    return a[a.index(nome) + 1] if nome in a and a.index(nome) + 1 < len(a) else padrao


def opc_lista(a, nome):
    if nome not in a:
        return []
    r = []
    for x in a[a.index(nome) + 1:]:
        if x.startswith("--"):
            break
        r.append(x)
    return r


def competicoes():
    return ler(DADOS / "competicoes.json", {"competicoes": []})["competicoes"]


def comp(chave):
    for c in competicoes():
        if c["chave"] == chave:
            return c
    raise SystemExit(f"ERRO: competição '{chave}' não existe em dados/competicoes.json")


def times():
    return ler(DADOS / "times.json", {})


def jogos_de(chave):
    return ler(DADOS / "jogos" / f"{chave}.json", {"jogos": []})


def todos_os_jogos():
    for c in competicoes():
        for j in jogos_de(c["chave"])["jogos"]:
            yield c["chave"], j


def achar(id_):
    id_ = int(id_)
    for c in competicoes():
        d = jogos_de(c["chave"])
        for j in d["jogos"]:
            if j["id"] == id_:
                return c["chave"], d, j
    raise SystemExit(f"ERRO: jogo {id_} não encontrado")


def salvar_comp(chave, d):
    d["jogos"].sort(key=lambda j: (j["data"], j["id"]))
    gravar(DADOS / "jogos" / f"{chave}.json", d)


def time_chave(nome):
    """Acha o time pelo nome (ou cria). Devolve a chave."""
    t = times()
    s = slug(nome)
    if s in t:
        return s
    for k, v in t.items():
        if slug(v["nome"]) == s or s in [slug(x) for x in v.get("apelidos", [])]:
            return k
    novo = max([v["id"] for v in t.values()] or [900000]) + 1
    t[s] = {"id": novo, "nome": nome.strip(), "slug_tsp": ""}
    gravar(DADOS / "times.json", t)
    print(f"AVISO: time novo cadastrado: {nome} (chave {s}). Se for clube paulista, preencha slug_tsp em dados/times.json.")
    return s


def placar(s):
    m = re.fullmatch(r"\s*(\d+)\s*[xX-]\s*(\d+)\s*", s or "")
    if not m:
        raise SystemExit("ERRO: placar no formato 2x1 (mandante x visitante)")
    return int(m.group(1)), int(m.group(2))


# ---------------- comandos ----------------

def cmd_agenda(a):
    horas = int(opc(a, "--horas", "24"))
    ag = agora()
    fim = ag + datetime.timedelta(hours=horas)
    blocos, pendentes = {}, []
    tm = times()
    for chave, j in todos_os_jogos():
        if j["status"] not in ABERTOS:
            continue
        ini = data(j["data"])
        item = {"id": j["id"], "comp": chave, "jogo": f'{tm[j["casa"]]["nome"]} x {tm[j["fora"]]["nome"]}',
                "inicio": j["data"][:16].replace("T", " "), "status": j["status"]}
        if ini + CONFERIR_APOS <= ag:
            pendentes.append(item)
        elif ag - datetime.timedelta(hours=3) <= ini <= fim:
            conf = (ini + CONFERIR_APOS).strftime("%Y-%m-%d %H:%M")
            blocos.setdefault(conf, []).append(item)
    saida = {"agora": ag.strftime("%Y-%m-%d %H:%M"),
             "conferencias": [{"conferir_em": k, "jogos": v} for k, v in sorted(blocos.items())],
             "pendentes": pendentes}
    print(json.dumps(saida, ensure_ascii=False, indent=1))


def cmd_jogo_novo(a):
    chave = opc(a, "--comp")
    comp(chave)
    ds = opc(a, "--data").strip()
    sem_hora = bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", ds))
    d0 = data(ds + " 12:00" if sem_hora else ds)
    casa, fora = time_chave(opc(a, "--casa")), time_chave(opc(a, "--fora"))
    if casa == fora:
        raise SystemExit("ERRO: mandante e visitante iguais")
    d = jogos_de(chave)
    for j in d["jogos"]:
        if j["casa"] == casa and j["fora"] == fora and abs(data(j["data"]) - d0) < datetime.timedelta(days=4):
            print(f"JÁ EXISTE: jogo {j['id']} ({j['data']}). Use remarcar se a data mudou.")
            return
    novo = max([j["id"] for _, j in todos_os_jogos()] or [91000000]) + 1
    j = {"id": novo, "data": iso(d0), "casa": casa, "fora": fora, "status": "agendado",
         "rodada": opc(a, "--rodada"), "fase": opc(a, "--fase"), "grupo": opc(a, "--grupo"),
         "estadio": opc(a, "--estadio"), "cidade": opc(a, "--cidade"),
         "gols_casa": None, "gols_fora": None, "penaltis": "", "minuto": 0, "gols": [], "obs": opc(a, "--obs"),
         "fontes": [x for x in [opc(a, "--fonte")] if x], "atualizado": iso(agora())}
    if sem_hora:
        j["sem_hora"] = True  # horário a definir (o 12:00 guardado é só marcador)
    if opc(a, "--fonte-calendario"):
        j["fonte_calendario"] = opc(a, "--fonte-calendario")
    d["jogos"].append(j)
    salvar_comp(chave, d)
    print(f"OK: jogo {novo} criado ({chave}) {j['data'][:16]} {times()[casa]['nome']} x {times()[fora]['nome']}")


def cmd_remarcar(a):
    chave, d, j = achar(a[0])
    ds = opc(a, "--data").strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", ds):
        j["data"], j["sem_hora"] = iso(data(ds + " 12:00")), True
    else:
        j["data"] = iso(data(ds))
        j.pop("sem_hora", None)
    if j["status"] == "adiado":
        j["status"] = "agendado"
    obs = opc(a, "--obs")
    if obs:
        j["obs"] = obs
    if opc(a, "--fonte"):
        j["fontes"].append(opc(a, "--fonte"))
    j["atualizado"] = iso(agora())
    salvar_comp(chave, d)
    print(f"OK: jogo {j['id']} remarcado para {j['data'][:16]}")


# 30/11/2026 (Thiago): "Quando não achar duas fontes porém a fonte que achou for confiável, siga em frente."
# Uma fonte basta se for de veículo confiável (lista do CLAUDE.md) ou site/rede oficial (use --oficial).
# Agregador, site de torcida e placar do Google continuam não valendo.
CONFIAVEIS = ("ge.globo.com", "globo.com", "uol.com.br", "espn.com.br", "lance.com.br", "gazetaesportiva.com", "cnnbrasil.com.br",
              "terra.com.br", "estadao.com.br", "folha.uol.com.br", "oglobo.globo.com", "agenciabrasil.ebc.com.br", "cbf.com.br",
              "futebolpaulista.com.br", "conmebol.com", "diariodonordeste.verdesmares.com.br", "opovo.com.br", "opopular.com.br",
              "em.com.br", "gazetadopovo.com.br", "gauchazh.clicrbs.com.br", "correio24horas.com.br", "jc.uol.com.br",
              "futebolinterior.com.br", "dgabc.com.br", "itatiaia.com.br", "cbnvale.com.br")


def fontes_ok(fontes, oficial=False):
    """2 fontes diferentes, ou 1 só se for confiável (ou oficial, com --oficial)."""
    fs = list(dict.fromkeys(u for u in fontes if u))
    if len(fs) >= 2:
        return True
    if len(fs) == 1:
        h = urlparse(fs[0]).netloc.lower().replace("www.", "")
        return oficial or any(h == c or h.endswith("." + c) for c in CONFIAVEIS)
    return False


def cmd_resultado(a):
    chave, d, j = achar(a[0])
    gc, gf = placar(opc(a, "--placar"))
    fontes = opc_lista(a, "--fontes")
    if not fontes_ok(fontes, "--oficial" in a):
        raise SystemExit("ERRO: resultado precisa de 2 fontes diferentes, ou 1 de veículo confiável/site oficial (--oficial)")
    gols = []
    for parte in [p for p in opc(a, "--gols").split(";") if p.strip()]:
        x = [s.strip() for s in parte.split("|")]
        if len(x) < 3 or x[0] not in ("casa", "fora"):
            raise SystemExit(f"ERRO: gol mal escrito: '{parte}' (use casa|Jogador|minuto|tipo)")
        gols.append({"lado": x[0], "jogador": x[1], "minuto": x[2], "tipo": (x[3] if len(x) > 3 else "normal") or "normal"})
    if gols:
        n_c = sum(1 for g in gols if g["lado"] == "casa")
        n_f = sum(1 for g in gols if g["lado"] == "fora")
        if (n_c, n_f) != (gc, gf):
            raise SystemExit(f"ERRO: gols listados ({n_c}x{n_f}) não batem com o placar ({gc}x{gf})")
    j.update({"status": "encerrado", "gols_casa": gc, "gols_fora": gf, "gols": gols,
              "penaltis": opc(a, "--penaltis"), "minuto": 90,
              "fontes": list(dict.fromkeys(j.get("fontes", []) + fontes)), "atualizado": iso(agora())})
    if len(set(j["fontes"])) < 2:
        j["fonte_unica"] = True  # 30/11/2026: 1 fonte confiável/oficial (regra do Thiago)
    if opc(a, "--obs"):
        j["obs"] = opc(a, "--obs")
    salvar_comp(chave, d)
    tm = times()
    print(f"OK: {tm[j['casa']]['nome']} {gc} x {gf} {tm[j['fora']]['nome']} registrado")


def cmd_ocorrencia(a):
    chave, d, j = achar(a[0])
    st = opc(a, "--status")
    if st not in ("atrasado", "em_andamento", "adiado", "suspenso", "cancelado"):
        raise SystemExit("ERRO: --status deve ser atrasado, em_andamento, adiado, suspenso ou cancelado")
    obs = opc(a, "--obs")
    if st in ("adiado", "suspenso", "cancelado") and not obs:
        raise SystemExit("ERRO: diga o que aconteceu em --obs")
    j["status"] = st
    if obs:
        j["obs"] = obs
    if opc(a, "--parcial"):
        j["gols_casa"], j["gols_fora"] = placar(opc(a, "--parcial"))
        j["minuto"] = int(re.sub(r"\D", "", opc(a, "--minuto", "0")) or 0)
    j["fontes"] = list(dict.fromkeys(j.get("fontes", []) + opc_lista(a, "--fontes")))
    j["atualizado"] = iso(agora())
    salvar_comp(chave, d)
    print(f"OK: jogo {j['id']} marcado como {st}")


PROIBIDO_PRE = re.compile(r"\b(bets?|odds?|palpites?|casas? de apostas?|bet365|betano|sportingbet)\b", re.I)


def cmd_prejogo(a):
    chave, d, j = achar(a[0])
    novo = json.loads(Path(opc(a, "--json")).read_text(encoding="utf-8"))
    erros = []
    if PROIBIDO_PRE.search(json.dumps(novo, ensure_ascii=False)):
        erros.append("conteúdo de aposta não pode")
    for c in novo:
        if c not in ("onde_assistir", "provaveis", "analise", "retrospecto", "estadio_wiki", "fontes", "confronto", "arbitragem", "ingressos"):
            erros.append(f"campo desconhecido: {c}")
    oa = novo.get("onde_assistir")
    if oa is not None:
        if not isinstance(oa, dict) or not isinstance(oa.get("canais"), list) or not oa.get("fontes"):
            erros.append("onde_assistir precisa de canais (lista) e fontes")
    pv = novo.get("provaveis")
    if pv is not None:
        for lado in ("casa", "fora"):
            x = pv.get(lado, {})
            if not x.get("time"):
                erros.append(f"provaveis.{lado}.time vazio")
        if len(set(pv.get("fontes", []))) < 1:
            erros.append("provaveis precisa de fontes")
        pv["atualizado"] = iso(agora())
    an = novo.get("analise")
    if an is not None and (not isinstance(an, list) or not (2 <= len(an) <= 6)):
        erros.append("analise: lista de 2 a 6 parágrafos")
    # 25/11/2026: dossiê histórico do confronto (página /confronto/), arbitragem e ingressos (diretrizes/confrontos.md)
    cf = novo.get("confronto")
    if cf is not None:
        if not isinstance(cf, dict) or len(cf.get("times", [])) != 2:
            erros.append("confronto.times: os 2 nomes, na mesma ordem dos números (ex.: [\"Coritiba\", \"Flamengo\"])")
        hosts = {re.sub(r"^www\.", "", re.sub(r"^https://([^/]+).*", r"\1", str(u))) for u in cf.get("fontes", [])}
        if cf.get("total") and len(hosts) < 2:
            erros.append("confronto.total (números do histórico) precisa de 2 fontes de sites diferentes")
        t = cf.get("total") or {}
        if t and (int(t.get("jogos", 0)) != sum(int(x) for x in t.get("vitorias", [0, 0])) + int(t.get("empates", 0))):
            erros.append("confronto.total: jogos tem que ser vitórias + empates + vitórias")
    for campo in ("arbitragem", "ingressos"):
        x = novo.get(campo)
        if x is not None and (not isinstance(x, dict) or not x.get("fontes")):
            erros.append(f"{campo} precisa de fontes")
    for f in novo.get("fontes", []) + (oa or {}).get("fontes", []) + (pv or {}).get("fontes", []) + (cf or {}).get("fontes", []) + (novo.get("arbitragem") or {}).get("fontes", []) + (novo.get("ingressos") or {}).get("fontes", []):
        if not str(f).startswith("https://"):
            erros.append(f"fonte sem https: {f}")
        if re.search(r"sofascore|flashscore|ogol|transfermarkt|fotmob|google\.com/search", str(f), re.I):
            erros.append(f"fonte proibida: {f}")
    if erros:
        raise SystemExit("ERRO:\n" + "\n".join(erros))
    pre = j.get("prejogo", {})
    pre.update(novo)
    pre["atualizado"] = iso(agora())
    j["prejogo"] = pre
    salvar_comp(chave, d)
    print(f"OK: pré-jogo do jogo {j['id']} gravado ({', '.join(novo)})")


def classificar(chave, tm):
    base = ler(DADOS / "base" / f"{chave}.json", {"corte": "2000-01-01T00:00:00-03:00", "linhas": []})
    corte = data(base["corte"])
    tab = {}

    def linha(k, g=""):
        if (g, k) not in tab:
            tab[(g, k)] = {"time": k, "grupo": g, "p": 0, "j": 0, "v": 0, "e": 0, "d": 0, "gp": 0, "gc": 0}
        return tab[(g, k)]

    for l in base["linhas"]:
        r = linha(l["time"], l.get("grupo", ""))
        for c in ("p", "j", "v", "e", "d", "gp", "gc"):
            r[c] += int(l.get(c, 0))
    for j in jogos_de(chave)["jogos"]:
        if j["status"] != "encerrado" or data(j["data"]) <= corte or j["gols_casa"] is None:
            continue
        g = j.get("grupo", "")
        c, f = linha(j["casa"], g), linha(j["fora"], g)
        gc, gf = j["gols_casa"], j["gols_fora"]
        for x, pro, contra in ((c, gc, gf), (f, gf, gc)):
            x["j"] += 1
            x["gp"] += pro
            x["gc"] += contra
            if pro > contra:
                x["v"] += 1
                x["p"] += 3
            elif pro == contra:
                x["e"] += 1
                x["p"] += 1
            else:
                x["d"] += 1
    grupos = {}
    for (g, _), r in tab.items():
        grupos.setdefault(g, []).append(r)
    saida = []
    for g in sorted(grupos):
        # 03/12/2026: empate em todos os critérios que a base conhece (pontos, vitórias, saldo, gols) → ordem oficial da CBF/FPF
        # (confronto direto, cartões, sorteio), registrada com fonte em competicoes.json: "desempate_oficial": {"ordem": [...], "fontes": [...]}
        oficial = (next((c for c in competicoes() if c["chave"] == chave), {}).get("desempate_oficial") or {}).get("ordem", [])
        lst = sorted(grupos[g], key=lambda r: (-r["p"], -r["v"], -(r["gp"] - r["gc"]), -r["gp"],
                                               oficial.index(r["time"]) if r["time"] in oficial else 999, tm.get(r["time"], {}).get("nome", r["time"])))
        saida.append([[i + 1, tm[r["time"]]["id"], tm[r["time"]]["nome"], r["p"], r["j"], r["v"], r["e"], r["d"], r["gp"] - r["gc"], g, r["gp"], r["gc"]] for i, r in enumerate(lst)])
    return saida


def simulador(classif, tm):
    """Dados do Simulador do site: tabela atual + jogos que faltam (base + extras sem data definida)."""
    out = {}
    for arq in sorted((DADOS / "simulador").glob("*.json")):
        chave = arq.stem
        cfg = ler(arq, {})
        g = (classif.get(chave) or {}).get("grupos") or []
        if g:
            tabela = [{"id": r[1], "nome": r[2], "pts": r[3], "j": r[4], "v": r[5], "e": r[6], "d": r[7], "gp": r[10], "gc": r[11]} for r in g[0]]
        else:  # 17/12/2026: competição que ainda não começou (Paulistão): tabela zerada com os times dos jogos, em ordem alfabética
            ks = sorted({k for j in jogos_de(chave)["jogos"] for k in (j["casa"], j["fora"])}, key=lambda k: slug(tm[k]["nome"]))
            if not ks:
                continue
            tabela = [{"id": tm[k]["id"], "nome": tm[k]["nome"], "pts": 0, "j": 0, "v": 0, "e": 0, "d": 0, "gp": 0, "gc": 0} for k in ks]
        por_slug = {slug(v["nome"]): k for k, v in tm.items()}
        for k, v in tm.items():
            for ap in v.get("apelidos", []):
                por_slug.setdefault(slug(ap), k)
        base = jogos_de(chave)["jogos"]
        pares = {(j["casa"], j["fora"]) for j in base}
        jogos = []
        for j in sorted(base, key=lambda x: (x["data"], x["id"])):
            if j["status"] in ("encerrado", "cancelado"):
                continue
            jogos.append({"id": j["id"], "rodada": j.get("rodada", ""), "data": j["data"][:16], "casa": tm[j["casa"]]["id"], "fora": tm[j["fora"]]["id"], "a_confirmar": j["status"] in ("adiado", "suspenso"), "sem_hora": bool(j.get("sem_hora"))})
        for i, x in enumerate(cfg.get("extras", [])):
            c, f = por_slug.get(slug(x["casa"])), por_slug.get(slug(x["fora"]))
            if not c or not f:
                print(f"AVISO simulador: time não encontrado em {x}")
                continue
            if (c, f) in pares:
                continue
            jogos.append({"id": f"x{x['rodada']}-{i}", "rodada": x["rodada"], "data": x["data"], "casa": tm[c]["id"], "fora": tm[f]["id"], "a_confirmar": True})
        feitos = [[tm[j["casa"]]["id"], tm[j["fora"]]["id"], j["gols_casa"], j["gols_fora"]] for j in base if j["status"] == "encerrado" and j["gols_casa"] is not None]
        out[chave] = {"titulo": cfg.get("titulo", ""), "zonas": cfg.get("zonas", []), "tabela": tabela, "jogos": jogos, "feitos": feitos,
                      # 19/12/2026: mata-mata do simulador (chaveamento) e dados da página
                      "mata": cfg.get("mata"), "divisao": cfg.get("divisao", ""), "pagina": cfg.get("pagina", ""), "competicao": cfg.get("competicao", ""),
                      "rodadas": len({j["rodada"] for j in base}), "total_jogos": len(base)}
    return out


def chaves(cps, tm):
    """Chaveamento das competições de mata-mata: confrontos por fase, agregado, pênaltis e quem avançou."""
    idt = {k: v["id"] for k, v in tm.items()}
    out = {}
    for c in cps:
        if c.get("formato") != "mata":
            continue
        js = sorted(jogos_de(c["chave"])["jogos"], key=lambda j: j["data"])
        if not js:
            continue
        fases, ordem = {}, []
        for j in js:
            nome = re.sub(r"\s*-\s*(ida|volta|jogo \d)$", "", j.get("fase") or "Jogos", flags=re.I).strip() or "Jogos"
            if nome not in fases:
                fases[nome] = {}
                ordem.append(nome)
            par = tuple(sorted([j["casa"], j["fora"]]))
            fases[nome].setdefault(par, []).append(j)
        lista = []
        for nome in ordem:
            confs = []
            for par, jj in fases[nome].items():
                ag = {par[0]: 0, par[1]: 0}
                fim = all(x["status"] == "encerrado" for x in jj)
                pen = None
                for x in jj:
                    if x["gols_casa"] is not None:
                        ag[x["casa"]] += x["gols_casa"]
                        ag[x["fora"]] += x["gols_fora"]
                    if x.get("penaltis"):
                        a, b = [int(v) for v in x["penaltis"].lower().split("x")]
                        pen = {x["casa"]: a, x["fora"]: b}
                venc = None
                if fim:
                    if ag[par[0]] != ag[par[1]]:
                        venc = max(par, key=lambda t: ag[t])
                    elif pen:
                        venc = max(par, key=lambda t: pen[t])
                primeiro = jj[0]["casa"], jj[0]["fora"]
                confs.append({"times": [idt[primeiro[0]], idt[primeiro[1]]], "nomes": [tm[primeiro[0]]["nome"], tm[primeiro[1]]["nome"]],
                              "agregado": [ag[primeiro[0]], ag[primeiro[1]]] if any(x["gols_casa"] is not None for x in jj) else None,
                              "penaltis": [pen[primeiro[0]], pen[primeiro[1]]] if pen else None,
                              "vencedor": idt[venc] if venc else None,
                              "jogos": [{"id": x["id"], "data": x["data"][:16], "casa": idt[x["casa"]], "fora": idt[x["fora"]], "gc": x["gols_casa"], "gf": x["gols_fora"],
                                         "pen": x.get("penaltis", ""), "status": x["status"], "estadio": x.get("estadio", ""), "cidade": x.get("cidade", "")} for x in jj]})
            lista.append({"nome": nome, "confrontos": confs})
        # 07/12/2026 (Intercontinental): "previstas" = fases já marcadas pela entidade com um ou os dois clubes a definir
        # [{"fase", "data": "AAAA-MM-DDTHH:MM", "estadio", "cidade", "casa": chave_ou_"", "fora": chave_ou_"", "obs", "fonte"}].
        # A vaga aberta mostra "Vencedor do <fase anterior>" ou, se a fase anterior já acabou, o classificado.
        for pv in c.get("previstas", []):
            if any(x["nome"] == pv["fase"] for x in lista):
                continue
            ant = lista[-1]["confrontos"] if lista else []
            venc_ant = ant[0]["vencedor"] if len(ant) == 1 and ant[0].get("vencedor") else None
            nome_venc = next((n for t, n in zip(ant[0]["times"], ant[0]["nomes"]) if t == venc_ant), "") if venc_ant else ""
            lado = {}
            for k in ("casa", "fora"):
                ch = pv.get(k) or ""
                if ch:
                    lado[k] = (idt[ch], tm[ch]["nome"])
                elif venc_ant and venc_ant not in [v[0] for v in lado.values()]:
                    lado[k] = (venc_ant, nome_venc)
                else:
                    fa = lista[-1]["nome"] if lista else ""
                    lado[k] = (0, ("Vencedor " + ("da " if re.match(r"(copa|final|semi|ta[çc]a)", fa, re.I) else "do ") + fa) if fa else "A definir")
            lista.append({"nome": pv["fase"], "prevista": True, "info": {"data": pv.get("data", ""), "estadio": pv.get("estadio", ""), "obs": pv.get("obs", "")},
                          "confrontos": [{"times": [lado["casa"][0], lado["fora"][0]], "nomes": [lado["casa"][1], lado["fora"][1]],
                                          "agregado": None, "penaltis": None, "vencedor": None,
                                          "jogos": [{"id": 0, "data": pv.get("data", "")[:16], "casa": lado["casa"][0], "fora": lado["fora"][0],
                                                     "nome_casa": lado["casa"][1], "nome_fora": lado["fora"][1], "gc": None, "gf": None, "pen": "",
                                                     "status": "agendado", "estadio": pv.get("estadio", ""), "cidade": pv.get("cidade", "")}]}]})
        f = c.get("final")
        if f and not any(x["nome"].lower().startswith("final") for x in lista):
            ult = lista[-1]["confrontos"] if lista else []
            venc = [(x["vencedor"], next((n for t, n in zip(x["times"], x["nomes"]) if t == x["vencedor"]), "")) for x in ult]
            lista.append({"nome": f.get("fase", "Final"), "prevista": True, "info": f,
                          "confrontos": [{"times": [v[0] for v in venc], "nomes": [v[1] or ("Vencedor de " + " x ".join(x["nomes"])) for v, x in zip(venc, ult)],
                                          "agregado": None, "penaltis": None, "vencedor": None, "jogos": []}]})
        out[c["chave"]] = {"nome": c["nome"], "fases": lista}
    return out


FONTE_RUIM = re.compile(r"sofascore|flashscore|ogol|transfermarkt|fotmob|google\.com/search|espn\.com\.br/futebol/partida|footystats|besoccer|zerozero", re.I)
POSICOES = ("Goleiro", "Zagueiro", "Lateral", "Volante", "Meia", "Atacante")


def cmd_escalacao(a):
    chave, d, j = achar(a[0])
    e = json.loads(Path(opc(a, "--json")).read_text(encoding="utf-8"))
    erros = []
    if j["status"] != "encerrado":
        erros.append("escalação confirmada só de jogo encerrado (antes do jogo use prejogo/provaveis)")
    for lado in ("casa", "fora"):
        x = e.get(lado) or {}
        linhas = [l for l in str(x.get("time", "")).split(";") if l.strip()]
        nomes = [n.strip() for l in linhas for n in l.split(",") if n.strip()]
        if len(nomes) != 11:
            erros.append(f"{lado}: o time titular precisa de 11 nomes (achei {len(nomes)}), linhas separadas por ';' e nomes por ','")
        for s_ in x.get("entraram", []):
            if not s_.get("jogador"):
                erros.append(f"{lado}: substituição sem jogador {s_!r}")
    f = e.get("fontes", [])
    if not f or any(not str(u).startswith("https://") or FONTE_RUIM.search(str(u)) for u in f):
        erros.append("fontes: link exato da ficha técnica (matéria aceita no CLAUDE.md ou site oficial); bancos de estatística são proibidos")
    if erros:
        raise SystemExit("ERRO:\n" + "\n".join(erros))
    e["atualizado"] = iso(agora())
    j["escalacoes"] = e
    salvar_comp(chave, d)
    print(f"OK: escalações do jogo {j['id']} gravadas")


def cmd_elenco(a):
    tm = times()
    k = a[0]
    if k not in tm:
        raise SystemExit(f"time '{k}' não está em dados/times.json")
    e = json.loads(Path(opc(a, "--json")).read_text(encoding="utf-8"))
    erros = []
    if not str(e.get("fonte", "")).startswith("https://") or FONTE_RUIM.search(str(e.get("fonte", ""))):
        erros.append("fonte: página do elenco no site oficial do clube (bancos de estatística são proibidos)")
    js = e.get("jogadores", [])
    if len(js) < 15:
        erros.append("elenco com menos de 15 jogadores: confira a página")
    for x in js:
        if not x.get("nome") or x.get("posicao") not in POSICOES:
            erros.append(f"jogador mal formado (posicao: {', '.join(POSICOES)}): {x!r}")
        f = x.get("foto")
        if f and (not str(f.get("url", "")).startswith("https://") or not f.get("credito") or not f.get("fonte")):
            erros.append(f"{x.get('nome')}: foto precisa de url https, credito e fonte (página oficial do jogador)")
        if x.get("nascimento") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(x["nascimento"])):
            erros.append(f"{x.get('nome')}: nascimento = AAAA-MM-DD")
    if erros:
        raise SystemExit("ERRO:\n" + "\n".join(erros[:12]))
    gravar(DADOS / "elencos" / f"{k}.json", {"time": k, "atualizado": iso(agora()), "fonte": e["fonte"], "jogadores": js})
    print(f"OK: elenco de {tm[k]['nome']} ({len(js)} jogadores)")


def cmd_elencos_faltando(a):
    """Times sem elenco (ou com elenco de mais de 30 dias), dos que jogam antes primeiro."""
    tm = times()
    prox = {}
    for _c, j in todos_os_jogos():
        if j.get("status") in ABERTOS:
            for k in (j["casa"], j["fora"]):
                prox[k] = min(prox.get(k, "9999"), j["data"])
    lim = iso(agora() - datetime.timedelta(days=30))
    falta = []
    for k, v in tm.items():
        e = ler(DADOS / "elencos" / f"{k}.json")
        if not e or e.get("atualizado", "") < lim:
            falta.append((prox.get(k, "9999"), k, v["nome"], "velho" if e else "sem"))
    for d, k, n, st in sorted(falta):
        print(f"{k} | {n} | próximo jogo: {d[:16] if d != '9999' else '-'} | elenco: {st}")
    print(f"{len(falta)} time(s)")


def cmd_jogos_sem_escalacao(a):
    """Jogos encerrados nos últimos N dias (padrão 10) sem escalação confirmada."""
    dias = int(opc(a, "--dias", "10"))
    lim = iso(agora() - datetime.timedelta(days=dias))
    tm = times()
    n = 0
    for j in sorted((x for _c, x in todos_os_jogos()), key=lambda x: x["data"], reverse=True):
        if j.get("status") == "encerrado" and j["data"] >= lim and not j.get("escalacoes"):
            print(f"{j['id']} | {j['data'][:16]} | {tm[j['casa']]['nome']} {j['gols_casa']}x{j['gols_fora']} {tm[j['fora']]['nome']}")
            n += 1
    print(f"{n} jogo(s) sem escalação")


def cmd_competicao_nova(a):
    d = ler(DADOS / "competicoes.json")
    k = slug(opc(a, "--chave")).replace("-", "_")
    if not k or not opc(a, "--nome"):
        raise SystemExit("ERRO: --chave e --nome")
    if any(c["chave"] == k for c in d["competicoes"]):
        print(f"JÁ EXISTE: {k}")
        return
    d["competicoes"].append({"chave": k, "nome": opc(a, "--nome"), "temporada": int(opc(a, "--temporada", "2026")),
                             "formato": opc(a, "--formato", "historico"), "status": "historico"})
    gravar(DADOS / "competicoes.json", d)
    if not (DADOS / "jogos" / f"{k}.json").exists():
        gravar(DADOS / "jogos" / f"{k}.json", {"competicao": k, "jogos": []})
    print(f"OK: competição {k} criada")


def cmd_jogo_passado(a):
    import io
    import contextlib
    if data(opc(a, "--data")) > agora():
        raise SystemExit("ERRO: jogo-passado é para jogo já disputado (use jogo-novo para os próximos)")
    if not fontes_ok(opc_lista(a, "--fontes"), "--oficial" in a):
        raise SystemExit("ERRO: resultado precisa de 2 fontes diferentes, ou 1 de veículo confiável/site oficial (--oficial)")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cmd_jogo_novo(a)
    saida = buf.getvalue()
    m = re.search(r"(?:jogo |JÁ EXISTE: jogo )(\d{8})", saida)
    if not m:
        raise SystemExit("ERRO: não consegui criar o jogo:\n" + saida)
    jid = m.group(1)
    if "JÁ EXISTE" in saida:
        _c, _d, j = achar(jid)
        if j["status"] == "encerrado":
            print(f"JÁ EXISTE e já tem resultado: jogo {jid}")
            if opc(a, "--esc") and not j.get("escalacoes"):
                cmd_escalacao([jid, "--json", opc(a, "--esc")])
            return
    resto = [jid, "--placar", opc(a, "--placar"), "--fontes"] + opc_lista(a, "--fontes")
    for x in ("--gols", "--penaltis", "--obs"):
        if opc(a, x):
            resto += [x, opc(a, x)]
    if "--oficial" in a:
        resto.append("--oficial")
    cmd_resultado(resto)
    if opc(a, "--esc"):
        cmd_escalacao([jid, "--json", opc(a, "--esc")])


def cmd_temporada(a):
    """temporada [CHAVE]: sem chave, a fila dos times das Séries A e B (menos jogos registrados primeiro);
    com chave, os jogos do time por competição e quais estão sem escalação."""
    tm = times()
    seriais = set()
    for c in ("serie_a", "serie_b"):
        for j in jogos_de(c)["jogos"]:
            seriais.update((j["casa"], j["fora"]))
    por_time = {}
    for c, j in todos_os_jogos():
        if c.startswith("fem_"):
            continue
        for k in (j["casa"], j["fora"]):
            por_time.setdefault(k, []).append((c, j))
    if not a:
        fila = sorted(seriais, key=lambda k: (len([1 for c, j in por_time.get(k, []) if j["status"] == "encerrado"]), k))
        for k in fila:
            js = [j for c, j in por_time.get(k, []) if j["status"] == "encerrado"]
            comps = sorted({c for c, j in por_time.get(k, [])})
            print(f"{k} | {tm[k]['nome']} | {len(js)} jogos encerrados ({sum(1 for j in js if j.get('escalacoes'))} com escalação) | {', '.join(comps)}")
        return
    k = a[0]
    for c in sorted({c for c, j in por_time.get(k, [])}):
        js = sorted((j for cc, j in por_time[k] if cc == c), key=lambda x: x["data"])
        print(f"== {c} ({len(js)} jogos)")
        for j in js:
            pl = f"{j['gols_casa']}x{j['gols_fora']}" if j["gols_casa"] is not None else "x"
            print(f"  {j['id']} {j['data'][:10]} {tm[j['casa']]['nome']} {pl} {tm[j['fora']]['nome']} | {j['status']}{'' if j.get('escalacoes') or j['status'] != 'encerrado' else ' | SEM ESCALAÇÃO'}")


def cmd_calcular(a):
    tm = times()
    cps = competicoes()
    fixtures, classif, artilh = [], {}, {}
    import estatisticas
    global PREV
    jpc = {c["chave"]: jogos_de(c["chave"])["jogos"] for c in cps}
    PREV = estatisticas.previsoes(jpc)
    for c in cps:
        chave = c["chave"]
        artilh[chave] = {}
        # Artilharia de partida (foto oficial numa data de corte), como a classificação: gols até o corte vêm da foto,
        # os depois do corte somam por cima. Sem foto, conta só os gols registrados nos jogos.
        art_base = ler(DADOS / "base" / f"artilharia_{chave}.json")
        art_corte = data(art_base["corte"]) if art_base else None
        for x in (art_base or {}).get("lista", []):
            k = (x["jogador"], x["time"])
            artilh[chave][k] = artilh[chave].get(k, 0) + int(x["gols"])
        for j in jogos_de(chave)["jogos"]:
            ini = data(j["data"])
            casa, fora = tm[j["casa"]], tm[j["fora"]]
            st = STATUS.get(j["status"], "NS")
            if st == "FT" and j.get("penaltis"):
                st = "PEN"
            if st == "NS" and j.get("sem_hora"):
                st = "TBD"  # horário a definir (o plugin mostra "Horário a definir")
            eventos = []
            for g in j.get("gols", []):
                autor_lado = g["lado"] if g["tipo"] != "contra" else ("fora" if g["lado"] == "casa" else "casa")
                t = casa if g["lado"] == "casa" else fora
                eventos.append({"time": {"elapsed": int(re.match(r"\d+", g["minuto"]).group()) if re.match(r"\d+", str(g["minuto"])) else 0, "extra": None, "texto": str(g["minuto"])},
                                "team": {"id": t["id"], "name": t["nome"]}, "player": {"name": g["jogador"]},
                                "type": "Goal", "detail": {"normal": "Normal Goal", "penalti": "Penalty", "contra": "Own Goal"}.get(g["tipo"], "Normal Goal")})
                if g["tipo"] != "contra" and not (art_corte and ini <= art_corte):
                    k = (g["jogador"], j["casa"] if autor_lado == "casa" else j["fora"])
                    artilh[chave][k] = artilh[chave].get(k, 0) + 1
            fixtures.append({
                "liga": chave, "temporada": c["temporada"], "obs": j.get("obs", ""), "fontes": j.get("fontes", []),
                "sem_hora": bool(j.get("sem_hora")), "fonte_calendario": j.get("fonte_calendario", ""),
                "fixture": {"id": j["id"], "timestamp": int(ini.timestamp()), "status": {"short": st, "elapsed": j.get("minuto") or None},
                            "venue": {"name": j.get("estadio", ""), "city": j.get("cidade", "")}, "referee": ""},
                "league": {"round": " - ".join(x for x in [j.get("fase", ""), (f"Rodada {j['rodada']}" if j.get("rodada") else ""), (f"Grupo {j['grupo']}" if j.get("grupo") else "")] if x)},
                "teams": {"home": {"id": casa["id"], "name": casa["nome"]}, "away": {"id": fora["id"], "name": fora["nome"]}},
                "goals": {"home": j["gols_casa"], "away": j["gols_fora"]}, "penaltis": j.get("penaltis", ""),
                "prejogo": j.get("prejogo", {}),
                "escalacoes": j.get("escalacoes", {}) if ini > agora() - datetime.timedelta(days=60) else {},
                "previsao": PREV.get(j["id"]),
                "events": eventos})
        if c.get("formato") in ("pontos", "grupos") and ((DADOS / "base" / f"{chave}.json").exists() or jogos_de(chave)["jogos"]):
            g = classificar(chave, tm)
            if g and g[0]:
                classif[chave] = {"grupos": g}
                gravar(API / "classificacao" / f"{chave}.json", classif[chave])
        lista = sorted(({"jogador": k[0], "time": tm[k[1]]["nome"], "time_id": tm[k[1]]["id"], "gols": n} for k, n in artilh[chave].items()), key=lambda x: (-x["gols"], x["jogador"]))
        artilh[chave] = lista
        if lista:
            gravar(API / "artilharia" / f"{chave}.json", lista)
    simul = simulador(classif, tm)
    tsp = {"gerado": iso(agora()), "versao": 1, "simulador": simul,
           "competicoes": cps,
           "times": {str(v["id"]): {"chave": k, "nome": v["nome"], "slug_tsp": v.get("slug_tsp", ""), "wiki": v.get("wiki", "")} for k, v in tm.items()},
           "jogos": fixtures, "classificacao": classif, "artilharia": {k: v for k, v in artilh.items() if v},
           "chaves": chaves(cps, tm),
           "painel_feminino": ler(DADOS / "painel_feminino.json", {}).get("competicoes", []),
           "elencos": {str(tm[f.stem]["id"]): ler(f) for f in sorted((DADOS / "elencos").glob("*.json")) if f.stem in tm}}
    gravar(API / "tsp.json", tsp)
    # Guias das páginas de campeonato (02/12/2026): o tema lê api/guias.json pelo slug do site
    guias = {}
    for c in ler(DADOS / "competicoes.json", {}).get("competicoes", []):
        g = c.get("guia")
        if g and g.get("slug_site"):
            guias[g["slug_site"]] = g
    gravar(API / "guias.json", {"gerado": iso(agora()), "guias": guias})
    n_t = estatisticas.gerar(jpc, tm, cps, iso(agora()))
    print(f"OK: api/tsp.json com {len(fixtures)} jogos, {len(classif)} classificações, {n_t} páginas de time, {len(PREV)} previsões")
    try:  # 13/12/2026: quadro de pós-jogos dos redatores (api/posjogos.json)
        import posjogos
        print(f"OK: api/posjogos.json com {posjogos.gerar()} jogos (quadro de pós-jogos)")
    except Exception as e:  # noqa: BLE001
        print(f"AVISO: quadro de pós-jogos não gerado: {e}")


def cmd_validar(a):
    tm = times()
    erros = 0
    ids = set()
    for chave, j in todos_os_jogos():
        if j["id"] in ids:
            print(f"ERRO: id repetido {j['id']}")
            erros += 1
        ids.add(j["id"])
        for lado in ("casa", "fora"):
            if j[lado] not in tm:
                print(f"ERRO: jogo {j['id']}: time '{j[lado]}' não existe em times.json")
                erros += 1
        if j["status"] == "encerrado" and len(set(j.get("fontes", []))) < 2 and not j.get("fonte_unica"):
            print(f"ERRO: jogo {j['id']} encerrado com menos de 2 fontes")
            erros += 1
        if j["status"] in ABERTOS and data(j["data"]) + datetime.timedelta(hours=6) < agora():
            print(f"PENDENTE: jogo {j['id']} ({chave}) de {j['data'][:16]} ainda sem resultado")
    print("Base OK" if not erros else f"{erros} erro(s)")
    if erros:
        sys.exit(1)


def time_existente(nome):
    """Acha o time pelo nome, chave ou apelido SEM cadastrar novo. Devolve a chave ou ""."""
    t = times()
    s = slug(nome)
    if s in t:
        return s
    for k, v in t.items():
        if slug(v["nome"]) == s or s in [slug(x) for x in v.get("apelidos", [])]:
            return k
    return ""


def cmd_rodada_passada(a):
    """rodada-passada --json ARQUIVO: grava uma rodada inteira já disputada (2 fontes por jogo), validando tudo antes."""
    import contextlib
    import io
    from urllib.parse import urlparse
    r = ler(opc(a, "--json"))
    if not r:
        raise SystemExit("ERRO: arquivo vazio ou não encontrado (--json)")
    chave, rodada = r.get("comp", ""), str(r.get("rodada", "")).strip()
    comp(chave)
    base_f = [u for u in r.get("fontes_rodada", []) if u]
    erros, prontos = [], []
    for n, x in enumerate(r.get("jogos", []), 1):
        rot = f"jogo {n} ({x.get('casa')} x {x.get('fora')})"
        casa, fora = time_existente(x.get("casa", "")), time_existente(x.get("fora", ""))
        if not casa or not fora:
            erros.append(f"{rot}: time não encontrado em times.json (use o nome/apelido cadastrado)")
            continue
        try:
            placar(x.get("placar"))
        except SystemExit as e:
            erros.append(f"{rot}: {e}")
            continue
        ds = str(x.get("data", "")).strip()
        sem_hora = bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", ds))
        try:
            d0 = data(ds + " 12:00" if sem_hora else ds)
        except ValueError:
            erros.append(f"{rot}: data no formato 2026-01-28 19:30")
            continue
        if d0 > agora():
            erros.append(f"{rot}: data no futuro")
        if sem_hora and d0 > agora() - datetime.timedelta(days=75):
            erros.append(f"{rot}: jogo recente precisa da hora (o site ainda tem página dele)")
        fontes = list(dict.fromkeys(base_f + [u for u in x.get("fontes", []) if u]))
        if len({urlparse(u).netloc.replace("www.", "") for u in fontes}) < 2 and not fontes_ok(fontes[:1], bool(x.get("oficial"))):
            erros.append(f"{rot}: precisa de 2 fontes de sites diferentes (ou 1 de veículo confiável/site oficial)")
        prontos.append((x, casa, fora, d0, sem_hora, fontes))
    if erros:
        raise SystemExit("ERRO: nada foi gravado.\n- " + "\n- ".join(erros))
    if not prontos:
        raise SystemExit("ERRO: nenhum jogo no arquivo")
    feitos = pulados = 0
    for x, casa, fora, d0, sem_hora, fontes in prontos:
        existe = None
        for j in jogos_de(chave)["jogos"]:
            if j["casa"] == casa and j["fora"] == fora and abs(data(j["data"]) - d0) < datetime.timedelta(days=4):
                existe = j
        if existe and existe["status"] == "encerrado":
            pulados += 1
            continue
        if existe:
            resto = [str(existe["id"]), "--placar", x["placar"], "--fontes"] + fontes
            if x.get("oficial"):
                resto.append("--oficial")
            if x.get("gols"):
                resto += ["--gols", x["gols"]]
            cmd_resultado(resto)
            feitos += 1
            continue
        args = ["--comp", chave, "--data", d0.strftime("%Y-%m-%d %H:%M"), "--casa", casa, "--fora", fora,
                "--placar", x["placar"], "--rodada", rodada, "--fontes"] + fontes
        for k in ("estadio", "cidade", "gols", "penaltis", "fase", "grupo"):
            if x.get(k):
                args += ["--" + k, str(x[k])]
        if x.get("oficial"):
            args.append("--oficial")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cmd_jogo_passado(args)
        if sem_hora:
            d = jogos_de(chave)
            for j in d["jogos"]:
                if j["casa"] == casa and j["fora"] == fora and j["data"] == iso(d0):
                    j["sem_hora"] = True
            salvar_comp(chave, d)
        feitos += 1
    total = len([j for j in jogos_de(chave)["jogos"] if str(j.get("rodada")) == rodada])
    print(f"OK: {chave} rodada {rodada}: {feitos} gravado(s), {pulados} já existia(m); a rodada tem {total} jogo(s) na base.")


def cmd_rodadas_faltando(a):
    """rodadas-faltando [--comp serie_a]: rodadas já disputadas com menos de 10 jogos encerrados na base."""
    comps = [opc(a, "--comp")] if opc(a, "--comp") else ["serie_a", "serie_b"]
    total = 0
    for chave in comps:
        js = jogos_de(chave)["jogos"]
        enc = {}
        for j in js:
            if str(j.get("rodada", "")).isdigit() and j["status"] == "encerrado":
                enc[int(j["rodada"])] = enc.get(int(j["rodada"]), 0) + 1
        ultima = max(enc) if enc else 0
        falta = [(r, enc.get(r, 0)) for r in range(1, ultima + 1) if enc.get(r, 0) < 10]
        total += len(falta)
        print(f"{chave}: {len(falta)} rodada(s) incompleta(s) até a {ultima}ª")
        for r, n in falta:
            print(f"  rodada {r}: {n} de 10 jogos")
    if not total:
        print("Todas as rodadas disputadas estão completas.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    c, resto = sys.argv[1], sys.argv[2:]
    {"agenda": cmd_agenda, "jogo-novo": cmd_jogo_novo, "remarcar": cmd_remarcar, "resultado": cmd_resultado,
     "ocorrencia": cmd_ocorrencia, "prejogo": cmd_prejogo, "escalacao": cmd_escalacao, "elenco": cmd_elenco, "elencos-faltando": cmd_elencos_faltando, "competicao-nova": cmd_competicao_nova, "temporada": cmd_temporada, "jogo-passado": cmd_jogo_passado, "rodada-passada": cmd_rodada_passada, "rodadas-faltando": cmd_rodadas_faltando, "jogos-sem-escalacao": cmd_jogos_sem_escalacao, "calcular": cmd_calcular, "validar": cmd_validar}.get(c, lambda a: print(__doc__))(resto)
    if c == "calcular":  # 17/12/2026: painel das competições (12 indicadores e tabelas do Paulistão) para o tema
        sys.path.insert(0, str(Path(__file__).parent)); import painel_comp; painel_comp.gerar()
        try:  # 19/12/2026: guia da Copinha (api/copinha.json) para o tema
            import copinha; copinha.gerar(); print("OK: api/copinha.json (guia da Copinha)")
        except Exception as e:
            print("AVISO: guia da Copinha não gerado:", e)
