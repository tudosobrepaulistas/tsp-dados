#!/usr/bin/env python3
"""Radar TSP "Paulistas pelo mundo" (28/11/2026): quem saiu de um clube paulista (base ou profissional) e joga fora do Brasil.

O site lê api/pelo_mundo.json e api/jogos_mundo.json (tema TSP Nova Era 1.14) e mostra:
  - /paulistas-pelo-mundo/            o Radar (números, filtros por clube de origem, país, divisão, base/profissional)
  - /paulistas-pelo-mundo/<id>/       a ficha de cada jogador (trajetória, títulos, próximo jogo, notícias)
  - home: faixa "Paulistas pelo mundo" depois da tabela da Série A, com "Jogos de hoje no mundo"
  - /campeonato/futebol-internacional/: jogos de hoje e amanhã nas ligas do mundo + paulistas lá fora
  - matérias: selo "Paulista pelo mundo · ex-<clube>" quando o título cita um jogador do radar

Uso:
  python3 ferramentas/pelo_mundo.py adicionar --json ARQ.json     (um jogador ou uma lista; mesmo id = atualiza)
  python3 ferramentas/pelo_mundo.py remover ID
  python3 ferramentas/pelo_mundo.py voltou ID --obs "Acertou com o Guarani"   (voltou ao Brasil: sai do radar, fica guardado)
  python3 ferramentas/pelo_mundo.py destaque --json ARQ.json      (gol, título, transferência, marco: 2 fontes)
  python3 ferramentas/pelo_mundo.py jogos --data 2026-11-28 --json ARQ.json   (jogos do dia nas ligas do mundo; substitui o dia)
  python3 ferramentas/pelo_mundo.py listar [--clube guarani] [--pais Portugal]
  python3 ferramentas/pelo_mundo.py fila [--n 20]   (os 20 do dia: pendentes primeiro, depois os conferidos há mais tempo)
  python3 ferramentas/pelo_mundo.py numeros --json ARQ.json   (números da temporada e carreira do oGol, página por página)
  python3 ferramentas/pelo_mundo.py resultado --data 2026-12-01 --casa "Bayern de Munique" --fora "Hertha Berlin" --placar 3x0 --fontes URL1 [URL2] [--oficial]
      (placar do jogo do mundo: 2 fontes, ou 1 confiável/oficial; vai para a página do clube /clube-mundo/<slug>/)
  python3 ferramentas/pelo_mundo.py gerar     (escreve api/pelo_mundo.json e api/jogos_mundo.json)
  python3 ferramentas/pelo_mundo.py validar

Jogador (JSON):
  {"nome": "Fulano", "nome_completo": "", "posicao": "Atacante", "nascimento": "2001-05-03",
   "origem": [{"slug": "guarani", "tipo": "base", "ate": 2021, "obs": "Sub-17 e Sub-20; estreou no profissional em 2020"}],
        (o 1º é o clube que "revelou"; tipo base = saiu da base, profissional = jogou no time principal; slug = /times/<slug>/)
   "atual": {"clube": "Suwon Bluewings", "pais": "Coreia do Sul", "liga": "K League 2", "divisao": 2, "desde": "2025"},
   "trajetoria": [{"ano": "2021", "clube": "Guarani", "pais": "Brasil", "obs": "Série B, 20 jogos", "fonte": "https://..."}],
   "titulos": [{"ano": 2026, "titulo": "Campeão da K League 2", "fonte": "https://..."}],
   "foto": {"url": "https://...", "credito": "Fulano/Clube", "fonte": "https://..."},     (opcional; só foto real com crédito)
   "fontes": ["https://materia-1", "https://materia-2"]}
  Regras: clube atual com 2 fontes aceitas (CLAUDE.md, mais os grandes jornais e sites oficiais do país) ou 1 anúncio
  oficial do clube estrangeiro + 1 matéria. oGol, Transfermarkt e Sofascore: só para descobrir nomes; nunca são fonte
  nem são copiados. Nada inventado: o que faltar fica vazio e o site mostra "Em atualização".

Jogo do dia (JSON, lista): [{"liga": "campeonato-ingles", "hora": "17:00", "casa": "Arsenal", "fora": "Chelsea",
   "tv": "ESPN e Disney+", "fonte": "https://agenda-de-veiculo-aceito"}]
   Horário de Brasília. "paulistas" é preenchido sozinho (jogadores do radar nos dois clubes).
"""
import argparse
import datetime
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tsp  # noqa: E402

DADOS, API = tsp.DADOS, tsp.API
ARQ = DADOS / "pelo_mundo.json"
ARQ_JOGOS = DADOS / "jogos_mundo.json"
PRIORITARIOS = ["guarani", "pontepreta", "xvdepiracicaba", "portuguesa", "bragantino", "novorizontino",
                "mirassol", "botafogosp", "comercial"]
NOMES_EXTRA = {"xvdepiracicaba": "XV de Piracicaba", "comercial": "Comercial", "guarani": "Guarani", "portuguesa": "Portuguesa",
               "novorizontino": "Novorizontino", "mirassol": "Mirassol"}
TIPOS_DESTAQUE = {"titulo": "Título", "gol": "Gol", "transferencia": "Transferência", "marco": "Marco", "selecao": "Seleção"}

# país => (bandeira, continente, slug da liga principal no menu Internacional)
PAISES = {
    "Inglaterra": ("🏴󠁧󠁢󠁥󠁮󠁧󠁿", "europa", "campeonato-ingles"), "Espanha": ("🇪🇸", "europa", "campeonato-espanhol"),
    "Itália": ("🇮🇹", "europa", "campeonato-italiano"), "Alemanha": ("🇩🇪", "europa", "campeonato-alemao"),
    "França": ("🇫🇷", "europa", "campeonato-frances"), "Portugal": ("🇵🇹", "europa", "campeonato-portugues"),
    "Holanda": ("🇳🇱", "europa", "campeonato-holandes"), "Turquia": ("🇹🇷", "europa", "campeonato-turco"),
    "Bélgica": ("🇧🇪", "europa", "campeonato-belga"), "Escócia": ("🏴󠁧󠁢󠁳󠁣󠁴󠁿", "europa", "campeonato-escoces"),
    "Grécia": ("🇬🇷", "europa", "campeonato-grego"), "Rússia": ("🇷🇺", "europa", "campeonato-russo"),
    "Ucrânia": ("🇺🇦", "europa", "campeonato-ucraniano"), "Suíça": ("🇨🇭", "europa", "campeonato-suico"),
    "Áustria": ("🇦🇹", "europa", "campeonato-austriaco"), "Bulgária": ("🇧🇬", "europa", "campeonato-bulgaro"),
    "Romênia": ("🇷🇴", "europa", "campeonato-romeno"), "Polônia": ("🇵🇱", "europa", "campeonato-polones"),
    "Croácia": ("🇭🇷", "europa", "campeonato-croata"), "Sérvia": ("🇷🇸", "europa", "campeonato-servio"),
    "Dinamarca": ("🇩🇰", "europa", "campeonato-dinamarques"), "Suécia": ("🇸🇪", "europa", "campeonato-sueco"),
    "Noruega": ("🇳🇴", "europa", "campeonato-noruegues"), "República Tcheca": ("🇨🇿", "europa", "campeonato-tcheco"),
    "Chipre": ("🇨🇾", "europa", "campeonato-cipriota"),
    "Argentina": ("🇦🇷", "america-do-sul", "campeonato-argentino"), "Uruguai": ("🇺🇾", "america-do-sul", "campeonato-uruguaio"),
    "Chile": ("🇨🇱", "america-do-sul", "campeonato-chileno"), "Colômbia": ("🇨🇴", "america-do-sul", "campeonato-colombiano"),
    "Paraguai": ("🇵🇾", "america-do-sul", "campeonato-paraguaio"), "Equador": ("🇪🇨", "america-do-sul", "campeonato-equatoriano"),
    "Peru": ("🇵🇪", "america-do-sul", "campeonato-peruano"), "Bolívia": ("🇧🇴", "america-do-sul", "campeonato-boliviano"),
    "Venezuela": ("🇻🇪", "america-do-sul", "campeonato-venezuelano"),
    "Estados Unidos": ("🇺🇸", "america-do-norte", "mls"), "México": ("🇲🇽", "america-do-norte", "campeonato-mexicano"),
    "Costa Rica": ("🇨🇷", "america-do-norte", "campeonato-costarriquenho"), "Honduras": ("🇭🇳", "america-do-norte", "campeonato-hondurenho"),
    "Guatemala": ("🇬🇹", "america-do-norte", "campeonato-guatemalteco"), "El Salvador": ("🇸🇻", "america-do-norte", "campeonato-salvadorenho"),
    "Panamá": ("🇵🇦", "america-do-norte", "campeonato-panamenho"), "Canadá": ("🇨🇦", "america-do-norte", "campeonato-canadense"),
    "Arábia Saudita": ("🇸🇦", "asia", "campeonato-saudita"), "Japão": ("🇯🇵", "asia", "campeonato-japones"),
    "Coreia do Sul": ("🇰🇷", "asia", "campeonato-sul-coreano"), "China": ("🇨🇳", "asia", "campeonato-chines"),
    "Catar": ("🇶🇦", "asia", "campeonato-catari"), "Emirados Árabes": ("🇦🇪", "asia", "campeonato-emiradense"),
    "Tailândia": ("🇹🇭", "asia", "campeonato-tailandes"), "Índia": ("🇮🇳", "asia", "campeonato-indiano"),
    "Irã": ("🇮🇷", "asia", "campeonato-iraniano"), "Uzbequistão": ("🇺🇿", "asia", "campeonato-uzbeque"),
    "Vietnã": ("🇻🇳", "asia", "campeonato-vietnamita"), "Indonésia": ("🇮🇩", "asia", "campeonato-indonesio"),
    "Malásia": ("🇲🇾", "asia", "campeonato-malaio"), "Kuwait": ("🇰🇼", "asia", "campeonato-kuwaitiano"),
    "Austrália": ("🇦🇺", "oceania", "campeonato-australiano"), "Nova Zelândia": ("🇳🇿", "oceania", "campeonato-neozelandes"),
    "Egito": ("🇪🇬", "africa", "campeonato-egipcio"), "Marrocos": ("🇲🇦", "africa", "campeonato-marroquino"),
    "África do Sul": ("🇿🇦", "africa", "campeonato-sul-africano"), "Tunísia": ("🇹🇳", "africa", "campeonato-tunisiano"),
    "Argélia": ("🇩🇿", "africa", "campeonato-argelino"), "Nigéria": ("🇳🇬", "africa", "campeonato-nigeriano"),
    "Angola": ("🇦🇴", "africa", "campeonato-angolano"),
}


def slug(t):
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def hoje():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).date()


def base():
    return tsp.ler(ARQ, {"_leia": "Radar Paulistas pelo mundo. Não edite à mão: use ferramentas/pelo_mundo.py.",
                         "prioritarios": PRIORITARIOS, "jogadores": [], "destaques": []})


def base_jogos():
    return tsp.ler(ARQ_JOGOS, {"_leia": "Jogos do dia nas ligas do mundo (horário de Brasília). Use ferramentas/pelo_mundo.py jogos.", "dias": {}})


def salvar(arq, d):
    arq.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def times_paulistas():
    t = tsp.ler(DADOS / "clubes_paulistas.json", {"clubes": {}})["clubes"]
    nomes = dict(NOMES_EXTRA)
    for x in tsp.ler(DADOS / "times.json", {}).values():
        if isinstance(x, dict) and x.get("slug_tsp"):
            nomes[x["slug_tsp"]] = x.get("nome") or x["slug_tsp"]
    return t, nomes


def nome_clube(s, nomes):
    return nomes.get(s) or s.replace("-", " ").title()


def erros_jogador(j, paulistas):
    e = []
    if not j.get("nome"):
        e.append("sem nome")
    if not j.get("origem"):
        e.append("sem clube paulista de origem")
    for o in j.get("origem", []):
        if o.get("slug") not in paulistas:
            e.append("origem '%s' não é clube paulista do site" % o.get("slug"))
        if o.get("tipo") not in ("base", "profissional"):
            e.append("origem.tipo deve ser base ou profissional")
    a = j.get("atual") or {}
    if j.get("status", "ativo") == "ativo":
        if not a.get("clube") or not a.get("pais"):
            e.append("sem clube/país atual")
        if a.get("pais") == "Brasil":
            e.append("joga no Brasil: use 'voltou'")
        if a.get("pais") and a["pais"] not in PAISES:
            e.append("país '%s' fora da lista PAISES (acrescente na ferramenta)" % a["pais"])
    f = [x for x in j.get("fontes", []) if str(x).startswith("http")]
    if len(set(f)) < 2:
        e.append("precisa de 2 fontes (URLs)")
    for x in f:
        if re.search(r"ogol|transfermarkt|sofascore|flashscore|fotmob|besoccer|zerozero", x):
            e.append("fonte proibida: " + x)
    return e


def cmd_adicionar(a):
    d = base()
    paulistas, _ = times_paulistas()
    novos = json.loads(Path(a.json).read_text(encoding="utf-8"))
    novos = novos if isinstance(novos, list) else [novos]
    for j in novos:
        j["id"] = j.get("id") or slug(j["nome"])
        j.setdefault("status", "ativo")
        e = erros_jogador(j, paulistas)
        if e:
            sys.exit("%s: %s" % (j["nome"], "; ".join(e)))
        j["conferido"] = hoje().isoformat()
        velho = next((x for x in d["jogadores"] if x["id"] == j["id"]), None)
        if velho:
            velho.update(j)
            print("atualizado:", j["id"])
        else:
            j["entrou"] = hoje().isoformat()
            d["jogadores"].append(j)
            print("novo:", j["id"])
    d["jogadores"].sort(key=lambda x: x["id"])
    salvar(ARQ, d)


def cmd_remover(a):
    d = base()
    d["jogadores"] = [x for x in d["jogadores"] if x["id"] != a.id]
    salvar(ARQ, d)


def cmd_voltou(a):
    d = base()
    for x in d["jogadores"]:
        if x["id"] == a.id:
            x["status"] = "voltou"
            x["obs_status"] = a.obs or ""
            x["conferido"] = hoje().isoformat()
    salvar(ARQ, d)


def cmd_destaque(a):
    d = base()
    ids = {x["id"] for x in d["jogadores"]}
    novos = json.loads(Path(a.json).read_text(encoding="utf-8"))
    for x in (novos if isinstance(novos, list) else [novos]):
        if x.get("tipo") not in TIPOS_DESTAQUE or x.get("jogador") not in ids or len(set(x.get("fontes", []))) < 2 or not x.get("texto"):
            sys.exit("destaque inválido (tipo, jogador do radar, texto e 2 fontes): %s" % x)
        x.setdefault("data", hoje().isoformat())
        x["id"] = x.get("id") or "%s-%s-%s" % (x["data"], x["tipo"], x["jogador"])
        d["destaques"] = [y for y in d["destaques"] if y["id"] != x["id"]] + [x]
    d["destaques"].sort(key=lambda y: y["data"], reverse=True)
    salvar(ARQ, d)


def cmd_jogos(a):
    d = base_jogos()
    lista = json.loads(Path(a.json).read_text(encoding="utf-8"))
    for j in lista:
        if not (j.get("liga") and re.match(r"^\d{2}:\d{2}$", j.get("hora", "")) and j.get("casa") and j.get("fora") and str(j.get("fonte", "")).startswith("http")):
            sys.exit("jogo inválido (liga, hora HH:MM, casa, fora, fonte): %s" % j)
    # 01/12/2026: guarda 60 dias (resultados e páginas dos clubes do mundo); placar e destaque já gravados são mantidos
    antigos = {(x["casa"], x["fora"]): x for x in d["dias"].get(a.data, [])}
    d["dias"][a.data] = sorted(lista, key=lambda j: j["hora"])
    for j in d["dias"][a.data]:
        v = antigos.get((j["casa"], j["fora"])) or {}
        if v.get("placar"):
            j["placar"], j["fontes_resultado"] = v["placar"], v.get("fontes_resultado", [])
        if v.get("destaque") and "destaque" not in j:
            j["destaque"] = True
    corte = (hoje() - datetime.timedelta(days=60)).isoformat()
    d["dias"] = {k: v for k, v in sorted(d["dias"].items()) if k >= corte}
    salvar(ARQ_JOGOS, d)
    print(a.data, len(lista), "jogos")


def chave_jm(dia, j):
    return f"{dia}|{slug(j['casa'])}|{slug(j['fora'])}"


def cmd_destacar(a):
    """destacar --data D --jogos "Casa x Fora" "Casa2 x Fora2" ... (6 a 20 jogos: os da página Futebol internacional).
    14/12/2026: só entram jogos com ESCUDO e FICHA (página do time) dos dois lados.
    Ordem importa: os 12 PRIMEIROS são os mais badalados do dia e vão para a home.
    Os outros jogos do dia ficam só nas páginas dos campeonatos."""
    d = base_jogos()
    lista = d["dias"].get(a.data) or sys.exit(f"sem jogos em {a.data}: rode `jogos` antes")
    quer = [tuple(x.strip() for x in re.split(r"\s+x\s+", s, maxsplit=1)) for s in a.jogos]
    if not 6 <= len(quer) <= 20:
        sys.exit(f"escolha de 6 a 20 jogos (veio {len(quer)})")
    # 14/12/2026 (Thiago): "só pode agendar os jogos se tiver os logos e criar as equipes".
    # Cada time precisa de ESCUDO (dados/escudos_mundo.json: "escudos" = endereço oficial, ou "wiki" = nome do artigo da
    # Wikipédia) e de FICHA (dados/clubes_mundo.json, `clubes_mundo.py adicionar`). Falta algo = o jogo não entra.
    em = tsp.ler(DADOS / "escudos_mundo.json", {})
    com_escudo = set(em.get("escudos", {})) | set(em.get("wiki", {}))
    fichas = set(tsp.ler(DADOS / "clubes_mundo.json", {"clubes": {}}).get("clubes", {}))
    faltas = []
    for j in lista:
        if (j["casa"], j["fora"]) not in quer:
            continue
        for lado in ("casa", "fora"):
            n = j[lado]
            if n not in com_escudo and not j.get("escudo_" + lado) and not j.get("wiki_" + lado):
                faltas.append(f"{n}: sem escudo (ponha em dados/escudos_mundo.json)")
            if slug(n) not in fichas:
                faltas.append(f"{n}: sem página do time (crie a ficha {slug(n)} com `clubes_mundo.py adicionar`)")
    if faltas:
        sys.exit("NÃO AGENDADO (regra de 14/12/2026: só com escudo e página do time):\n- " + "\n- ".join(dict.fromkeys(faltas)))
    achados = 0
    for j in lista:
        j["destaque"] = (j["casa"], j["fora"]) in quer
        # 01/12/2026 (Thiago): os 12 primeiros da lista = os 12 mais badalados, que vão para a home
        j["home"] = j["destaque"] and quer.index((j["casa"], j["fora"])) < 12
        achados += j["destaque"]
    if achados != len(quer):
        nomes = {(j["casa"], j["fora"]) for j in lista}
        sys.exit("não achei: " + "; ".join(f"{c} x {f}" for c, f in quer if (c, f) not in nomes))
    salvar(ARQ_JOGOS, d)
    print(a.data, achados, "jogos em destaque")


def cmd_materias(a=None):
    """O que a Máquina deve escrever agora para os jogos em destaque de hoje (e de amanhã cedo):
    pré-jogo (até o início) e pós-jogo (45 min depois do fim = início + 2h40)."""
    hist = json.loads((DADOS.parent / "maquina" / "historico.json").read_text(encoding="utf-8")).get("itens", [])
    feitos = {(i.get("jogo_mundo"), i.get("jm_tipo")) for i in hist if i.get("jogo_mundo")}
    agora_ = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).replace(tzinfo=None)
    d = base_jogos()
    for dia in sorted(d["dias"]):
        if dia < (agora_ - datetime.timedelta(days=1)).date().isoformat() or dia > (agora_ + datetime.timedelta(days=1)).date().isoformat():
            continue
        for j in d["dias"][dia]:
            if not j.get("destaque"):
                continue
            ini = datetime.datetime.fromisoformat(f"{dia} {j['hora']}")
            ch = chave_jm(dia, j)
            nome = f"{j['casa']} x {j['fora']} ({j.get('liga_nome') or j['liga']}, {dia[8:10]}/{dia[5:7]} {j['hora']})"
            if (ch, "pre") not in feitos and agora_ < ini and ini - agora_ < datetime.timedelta(hours=20):
                print(f"PRÉ  | {ch} | {nome} | publicar entre agora e {ini - datetime.timedelta(minutes=60):%H:%M}")
            if (ch, "pos") not in feitos and agora_ >= ini + datetime.timedelta(hours=2, minutes=40):
                print(f"PÓS  | {ch} | {nome} | placar: {j.get('placar') or 'conferir e gravar com `resultado`'}")


DIAS_SEM = ["SEGUNDA", "TERÇA", "QUARTA", "QUINTA", "SEXTA", "SÁBADO", "DOMINGO"]
MESES = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]


def cmd_agenda_materia(a):
    """agenda-materia --data D: monta /tmp/agenda-mundo.json (rascunho da matéria AGENDA DE JOGOS PELO MUNDO das 0h04)
    só com o que está em dados/jogos_mundo.json (hora, competição, times, onde assistir). Falta pôr foto e revisão."""
    d = base_jogos()
    lista = sorted(d["dias"].get(a.data) or sys.exit(f"sem jogos em {a.data}"), key=lambda j: j["hora"])
    dt = datetime.date.fromisoformat(a.data)
    rot = f"{DIAS_SEM[dt.weekday()]} - {dt.day:02d} {MESES[dt.month - 1]} {dt.year}"
    dia_ext = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"][dt.weekday()]
    top = [j for j in lista if j.get("home")] or lista[:3]
    cab = ", ".join(f"{j['casa']} x {j['fora']}" for j in top[:3])
    corpo = [{"p": f"A agenda do futebol pelo mundo nesta {dia_ext}, {dt.day:02d}/{dt.month:02d}, tem {len(lista)} jogos selecionados pelo TSP, com destaque para {cab}. "
                   "Veja abaixo os horários (de Brasília), as competições e onde assistir a cada partida."}]
    blocos = (("Quais são os jogos da manhã?", "00:00", "12:00"), ("Quais são os jogos da tarde?", "12:00", "18:00"), ("Quais são os jogos da noite?", "18:00", "24:00"))
    for h2, ini, fim in blocos:
        js = [j for j in lista if ini <= j["hora"] < fim]
        if not js:
            continue
        corpo.append({"h2": h2})
        linhas = [[j['hora'].replace(':', 'h'), j.get('liga_nome') or j['liga'], f"{j['casa']} x {j['fora']}", j.get('tv') or 'a confirmar'] for j in js]
        corpo.append({"p": f"{len(js)} {'jogo' if len(js) == 1 else 'jogos'} neste período, em horário de Brasília."})
        corpo.append({"tabela": {"cab": ["Hora", "Competição", "Jogo", "Onde assistir"], "linhas": linhas}})
    corpo.append({"h2": "Onde ver o pré-jogo e o resultado de cada partida?"})
    corpo.append({"p": "Na página Futebol internacional do TSP, cada jogo em destaque tem o pré-jogo com onde assistir, escalações e momento das equipes, "
                       "e o resultado entra cerca de 45 minutos depois do apito final, com o link \"Veja como foi\"."})
    fontes = []
    for j in lista:
        if j.get("fonte") and j["fonte"] not in [f["url"] for f in fontes]:
            fontes.append({"nome": re.sub(r"^www\.", "", j["fonte"].split("/")[2]), "url": j["fonte"]})
    it = {"tipo": "noticia", "agenda_mundo": a.data, "publish_at": f"{a.data} 00:04",
          "titulo": f"AGENDA DE JOGOS PELO MUNDO - {rot}",
          "subtitulo": f"Horários de Brasília, competições e onde assistir aos {len(lista)} principais jogos do futebol internacional nesta {dia_ext}",
          "corpo": corpo,
          "resumo": [f"{len(lista)} jogos do futebol internacional na agenda de {dt.day:02d}/{dt.month:02d}.", f"Destaques: {cab}.", "Horários de Brasília e onde assistir a cada jogo."],
          "faq": [[f"Quais são os principais jogos de futebol de {dt.day:02d}/{dt.month:02d}?", f"Entre os destaques estão {cab}. A lista completa, com horários de Brasília e canais, está nesta matéria."],
                  [f"Onde assistir aos jogos de hoje, {dt.day:02d}/{dt.month:02d}?", "Cada jogo da lista traz o canal ou a plataforma informada pelas agendas de transmissão; quando ainda não há confirmação, aparece \"a confirmar\"."]],
          "foco": "jogos de hoje", "meta_title": f"Jogos de hoje {dt.day:02d}/{dt.month:02d}: agenda pelo mundo e onde assistir"[:65],
          "meta_desc": f"Agenda de jogos de futebol pelo mundo de {dt.day:02d}/{dt.month:02d}: horários de Brasília, competições e onde assistir a {cab}."[:160],
          "tags": ["jogos de hoje", "onde assistir", "futebol internacional"], "fontes": fontes[:6],
          "campeonatos": ["futebol-internacional"]}
    Path("/tmp/agenda-mundo.json").write_text(json.dumps(it, ensure_ascii=False, indent=1), encoding="utf-8")
    print("rascunho em /tmp/agenda-mundo.json:", it["titulo"], "| faltam: foto (de jogo de um dos destaques) e revisão do Chefe")


def cmd_resultado(a):
    """resultado --data D --casa X --fora Y --placar 2x1 --fontes URL [URL2] [--oficial] [--penaltis 4x3]"""
    from tsp import fontes_ok
    d = base_jogos()
    lista = d["dias"].get(a.data, [])
    j = next((x for x in lista if slug(x["casa"]) == slug(a.casa) and slug(x["fora"]) == slug(a.fora)), None)
    if not j:
        sys.exit("jogo não está na agenda desse dia (use o nome exato de casa e fora)")
    m = re.match(r"^(\d+)x(\d+)$", a.placar)
    if not m:
        sys.exit("placar no formato 2x1")
    if not fontes_ok(a.fontes, a.oficial):
        sys.exit("resultado precisa de 2 fontes, ou 1 de veículo confiável/site oficial (--oficial)")
    j["placar"] = [int(m.group(1)), int(m.group(2))]
    if a.penaltis:
        j["penaltis"] = a.penaltis
    j["fontes_resultado"] = list(dict.fromkeys(a.fontes))
    salvar(ARQ_JOGOS, d)
    print("OK:", j["casa"], a.placar, j["fora"])


def chave_clube(n):
    return re.sub(r"\b(fc|cf|sc|ac|afc|cd|club|clube|de|the)\b", "", slug(n).replace("-", " ")).replace(" ", "")


def cmd_gerar(a=None):
    d = base()
    paulistas, nomes = times_paulistas()
    ativos = [j for j in d["jogadores"] if j.get("status", "ativo") == "ativo" and completo(j)]
    pend = [j["nome"] for j in d["jogadores"] if j.get("status", "ativo") == "ativo" and not completo(j)]
    if pend:
        print("Fora do site até ter figurinha e números:", ", ".join(pend))
    out = []
    for j in ativos:
        x = dict(j)
        p = PAISES.get(j["atual"]["pais"], ("", "", ""))
        x["atual"] = dict(j["atual"], bandeira=p[0], continente=p[1], liga_slug=j["atual"].get("liga_slug") or p[2])
        x["origem"] = [dict(o, clube=o.get("clube") or nome_clube(o["slug"], nomes)) for o in j["origem"]]
        out.append(x)
    out.sort(key=lambda j: (j["atual"]["pais"], j["atual"].get("divisao") or 9, j["nome"]))
    corte = (hoje() - datetime.timedelta(days=21)).isoformat()
    destaques = [x for x in d["destaques"] if x["data"] >= corte][:12]
    ano = str(hoje().year)
    titulos = sum(1 for j in out for t in j.get("titulos", []) if str(t.get("ano")) == ano)
    api = {
        "_leia": "Gerado por ferramentas/pelo_mundo.py. Não edite.",
        "gerado": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).isoformat(timespec="minutes"),
        "numeros": {"jogadores": len(out), "paises": len({j["atual"]["pais"] for j in out}),
                    "clubes_origem": len({o["slug"] for j in out for o in j["origem"]}), "titulos_ano": titulos, "ano": ano},
        "ligas_ativas": sorted({j["atual"]["liga_slug"] for j in out if j["atual"]["liga_slug"]}),
        "tipos_destaque": TIPOS_DESTAQUE,
        "jogadores": out,
        "destaques": destaques,
    }
    salvar(API / "pelo_mundo.json", api)
    # Jogos do mundo: marca os jogos com jogador do radar
    por_clube = {}
    for j in out:
        por_clube.setdefault(chave_clube(j["atual"]["clube"]), []).append(j["id"])
    jg = base_jogos()
    esc_extra = tsp.ler(DADOS / "escudos_mundo.json", {}).get("escudos", {})
    wiki_extra = tsp.ler(DADOS / "escudos_mundo.json", {}).get("wiki", {})
    dias = {}
    for dia, lista in jg["dias"].items():
        dias[dia] = []
        for j in lista:
            j = dict(j)
            j["paulistas"] = por_clube.get(chave_clube(j["casa"]), []) + por_clube.get(chave_clube(j["fora"]), [])
            j["slug_casa"], j["slug_fora"] = slug(j["casa"]), slug(j["fora"])  # página /clube-mundo/<slug>/
            # 01/12/2026 (Thiago): seleção ou time de base tem página própria: franca-sub-17, "França Sub-17"
            cat = re.search(r"sub[- ]?(\d{2})", j.get("liga_nome") or "", re.I)
            if cat:
                for lado in ("casa", "fora"):
                    if not re.search(r"sub[- ]?\d{2}", j[lado], re.I):
                        j["slug_" + lado] = f"{slug(j[lado])}-sub-{cat.group(1)}"
                        j["rotulo_" + lado] = f"{j[lado]} Sub-{cat.group(1)}"
            for lado in ("casa", "fora"):  # 01/12/2026: escudo direto para quem não tem escudo livre na Wikipédia
                if esc_extra.get(j[lado]) and not j.get("escudo_" + lado):
                    j["escudo_" + lado] = esc_extra[j[lado]]
                if wiki_extra.get(j[lado]) and not j.get("wiki_" + lado):
                    j["wiki_" + lado] = wiki_extra[j[lado]]
            dias[dia].append(j)
    salvar(API / "jogos_mundo.json", {"_leia": "Gerado por ferramentas/pelo_mundo.py. Horário de Brasília.", "gerado": api["gerado"], "dias": dias})
    print("api/pelo_mundo.json:", len(out), "jogadores ·", api["numeros"]["paises"], "países · jogos em", len(dias), "dias")


def cmd_sem_escudo(a=None):
    """Times dos jogos de hoje em diante sem escudo garantido (sem endereço em dados/escudos_mundo.json).
    Confira no site se a Wikipédia deu o escudo; se aparecer só a inicial, ache o escudo no site oficial do clube."""
    esc = tsp.ler(DADOS / "escudos_mundo.json", {}).get("escudos", {})
    esc = {**esc, **tsp.ler(DADOS / "escudos_mundo.json", {}).get("wiki", {})}  # 14/12/2026: nome da Wikipédia também conta
    hj = hoje().isoformat()
    vistos = set()
    for dia, lista in sorted(base_jogos()["dias"].items()):
        if dia < hj:
            continue
        for j in lista:
            for lado in ("casa", "fora"):
                n = j[lado]
                if n not in esc and n not in vistos and not j.get("escudo_" + lado) and not j.get("wiki_" + lado):
                    vistos.add(n)
                    print(f"{dia} {n} (wiki: {j.get('wiki_' + lado) or '-'})")


def cmd_validar(a=None):
    d = base()
    paulistas, _ = times_paulistas()
    ruins = 0
    for j in d["jogadores"]:
        e = erros_jogador(j, paulistas)
        if e:
            ruins += 1
            print("!", j["id"], "; ".join(e))
    ids = [j["id"] for j in d["jogadores"]]
    if len(ids) != len(set(ids)):
        print("! ids repetidos")
        ruins += 1
    print("ok" if not ruins else "%d com problema" % ruins)
    return ruins


def cmd_listar(a):
    for j in base()["jogadores"]:
        if a.clube and not any(o["slug"] == a.clube for o in j["origem"]):
            continue
        if a.pais and j["atual"].get("pais") != a.pais:
            continue
        print("%-28s %-12s ex-%-18s %s · %s (%s) · conferido %s" % (j["id"], j.get("status"), j["origem"][0]["slug"], j["atual"].get("clube"), j["atual"].get("pais"), j["atual"].get("divisao") or "?", j.get("conferido")))


def completo(j):
    """Regra do Thiago (28/11/2026): só vai ao site quem tem figurinha E dados (números da temporada e carreira)."""
    return bool((j.get("foto") or {}).get("url")) and bool((j.get("numeros") or {}).get("total")) and bool(j.get("carreira"))


def cmd_fila(a):
    """Monitoramento diário (regra de 28/11/2026): 20 atletas por dia, saídos de clubes paulistas de 2023 a 2027.
    Primeiro os pendentes (sem figurinha ou sem números), depois os conferidos há mais tempo."""
    d = base()
    ativos = [j for j in d["jogadores"] if j.get("status", "ativo") == "ativo"]
    ativos.sort(key=lambda j: (completo(j), j.get("conferido") or ""))
    for j in ativos[: int(a.n)]:
        falta = [x for x, ok in (("figurinha", (j.get("foto") or {}).get("url")), ("números", (j.get("numeros") or {}).get("total")), ("carreira", j.get("carreira"))) if not ok]
        print("%-24s conferido %s · %s" % (j["id"], j.get("conferido", "-"), ("falta: " + ", ".join(falta)) if falta else "completo"))
    print("%d no radar · %d completos · meta do dia: %s conferências + novos até somar 20" % (len(ativos), sum(1 for j in ativos if completo(j)), a.n))


def cmd_perfil(a):
    """perfil --json ARQ: ficha pessoal e características (02/12/2026, página dedicada do jogador).
    ARQ: {"id": "...", "nome_completo": "...", "posicao": "Ponta", "nascimento": "AAAA-MM-DD",
          "perfil": {"naturalidade": "Aracaju (SE)", "pe": "Canhoto", "altura": "1,71 m", "contrato": "junho de 2031",
                     "caracteristicas": ["frases nossas sobre o estilo, tiradas de matérias e do clube"],
                     "fontes": ["https://site-oficial-ou-materia"]}}
    Fontes: site oficial do clube/federação e imprensa aceita (CLAUDE.md). oGol e Transfermarkt não valem para o perfil."""
    x = json.loads(Path(a.json).read_text(encoding="utf-8"))
    d = base()
    por_id = {j["id"]: j for j in d["jogadores"]}
    for n in (x if isinstance(x, list) else [x]):
        j = por_id.get(n["id"]) or sys.exit(f"id não encontrado: {n['id']}")
        pf = n.get("perfil") or {}
        if pf and not pf.get("fontes"):
            sys.exit(f"{n['id']}: perfil sem fontes")
        if any(re.search(r"ogol\.|transfermarkt|sofascore|fotmob", u, re.I) for u in pf.get("fontes", [])):
            sys.exit(f"{n['id']}: oGol/Transfermarkt/Sofascore não valem para o perfil")
        for k in ("nome_completo", "posicao", "nascimento"):
            if n.get(k):
                j[k] = n[k]
        if pf:
            j["perfil"] = {**j.get("perfil", {}), **pf}
        print("OK:", j["nome"])
    salvar(ARQ, d)


def cmd_numeros(a):
    """Números da temporada e carreira, lidos à mão na página do jogador no oGol (regra de 15/11 e pedido do
    Thiago em 28/11). Só números: clube atual, transferência e títulos continuam exigindo as fontes de sempre."""
    x = json.loads(Path(a.json).read_text(encoding="utf-8"))
    d = base()
    por_id = {j["id"]: j for j in d["jogadores"]}
    for n in (x if isinstance(x, list) else [x]):
        j = por_id.get(n["id"])
        if not j:
            print("! id não encontrado:", n["id"]); continue
        if "ogol.com.br/jogador/" not in n["fonte"]:
            raise SystemExit("fonte dos números = página do jogador no oGol")
        comp = [{"nome": c[0], "jogos": c[1], "minutos": c[2], "gols": c[3], "assistencias": c[4]} for c in n["comp"] if c[0] != "Total"]
        tot = next((c for c in n["comp"] if c[0] == "Total"), None)
        j["numeros"] = {"temporada": n["temporada"], "ate": n["ate"], "fonte": n["fonte"], "competicoes": comp,
                        "total": {"jogos": tot[1], "minutos": tot[2], "gols": tot[3], "assistencias": tot[4]} if tot else None}
        car = []
        for r in n["carreira"]:
            cl = re.sub(r"\s*\(E\)\s*\[[^\]]*\]", "", r[1])
            cl = re.sub(r"\[S(\d+)\]", r"(sub-\1)", cl).strip()
            e = {"temporada": r[0], "clube": cl, "jogos": r[2], "gols": r[3], "assistencias": r[4]}
            if "(E)" in r[1]:
                e["emprestimo"] = True
            car.append(e)
        j["carreira"] = car
        j["carreira_fonte"] = n["fonte"]
        if not j.get("nascimento") and n.get("nascimento"):
            j["nascimento"] = n["nascimento"]
        print("OK:", j["nome"], "·", n["temporada"], tot[1] if tot else 0, "jogos")
    salvar(ARQ, d)


def cmd_figurinha(a):
    """Grava a figurinha (ilustração TSP feita a partir de foto de referência) como foto do card."""
    from PIL import Image
    d = base()
    j = next((x for x in d["jogadores"] if x["id"] == a.id), None)
    if not j:
        raise SystemExit("id não encontrado")
    destino = API / "figurinhas" / ("mundo-%s.webp" % a.id)
    destino.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(a.img).convert("RGB")
    lado = min(im.size)
    im = im.crop(((im.width - lado) // 2, 0, (im.width + lado) // 2, lado)).resize((400, 400), Image.LANCZOS)
    im.save(destino, "WEBP", quality=86)
    j["foto"] = {"url": "https://raw.githubusercontent.com/tudosobrepaulistas/tsp-dados/main/api/figurinhas/" + destino.name,
                 "credito": "Figurinha TSP (ilustração)", "fonte": a.ref}
    salvar(ARQ, d)
    print("OK: figurinha de %s gravada (%s)" % (j["nome"], destino.name))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("adicionar"); x.add_argument("--json", required=True); x.set_defaults(f=cmd_adicionar)
    x = s.add_parser("remover"); x.add_argument("id"); x.set_defaults(f=cmd_remover)
    x = s.add_parser("voltou"); x.add_argument("id"); x.add_argument("--obs"); x.set_defaults(f=cmd_voltou)
    x = s.add_parser("destaque"); x.add_argument("--json", required=True); x.set_defaults(f=cmd_destaque)
    x = s.add_parser("jogos"); x.add_argument("--data", required=True); x.add_argument("--json", required=True); x.set_defaults(f=cmd_jogos)
    x = s.add_parser("perfil", help="nome completo, posição, pé, altura, contrato e características"); x.add_argument("--json", required=True); x.set_defaults(f=cmd_perfil)
    x = s.add_parser("destacar", help="marca os 10 a 20 jogos da página Futebol internacional"); x.add_argument("--data", required=True); x.add_argument("--jogos", nargs="+", required=True); x.set_defaults(f=cmd_destacar)
    s.add_parser("materias", help="pré e pós-jogo que faltam dos jogos em destaque").set_defaults(f=cmd_materias)
    x = s.add_parser("agenda-materia", help="rascunho da matéria AGENDA DE JOGOS PELO MUNDO (0h04)"); x.add_argument("--data", required=True); x.set_defaults(f=cmd_agenda_materia)
    x = s.add_parser("resultado"); x.add_argument("--data", required=True); x.add_argument("--casa", required=True); x.add_argument("--fora", required=True); x.add_argument("--placar", required=True); x.add_argument("--fontes", nargs="+", required=True); x.add_argument("--oficial", action="store_true"); x.add_argument("--penaltis", default=""); x.set_defaults(f=cmd_resultado)
    x = s.add_parser("listar"); x.add_argument("--clube"); x.add_argument("--pais"); x.set_defaults(f=cmd_listar)
    x = s.add_parser("fila"); x.add_argument("--n", default="20"); x.set_defaults(f=cmd_fila)
    x = s.add_parser("numeros"); x.add_argument("--json", required=True); x.set_defaults(f=cmd_numeros)
    x = s.add_parser("figurinha"); x.add_argument("id"); x.add_argument("--img", required=True); x.add_argument("--ref", required=True); x.set_defaults(f=cmd_figurinha)
    s.add_parser("gerar").set_defaults(f=cmd_gerar)
    s.add_parser("sem-escudo", help="times dos jogos de hoje em diante sem escudo direto").set_defaults(f=cmd_sem_escudo)
    s.add_parser("validar").set_defaults(f=lambda a: sys.exit(1 if cmd_validar(a) else 0))
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
