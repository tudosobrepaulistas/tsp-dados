#!/usr/bin/env python3
"""Máquina de Notícias TSP (Paulistão A4 com prioridade + futebol feminino + 41 clubes sem divisão / Segunda Divisão).

  python3 ferramentas/maquina.py proximo
      Mostra o próximo horário livre (08h às 23h59, de 1h30 em 1h30) e os clubes sugeridos para ele:
      os que estão há mais tempo sem matéria no site e sem matéria recente da Máquina (sorteio entre os 6 mais esquecidos).
      Também lista as últimas matérias da Máquina sobre esses clubes (para não repetir assunto).
  python3 ferramentas/maquina.py evergreen [--n 6] [--pular ID --motivo "..."]
      Pautas evergreen do dia dos clubes sem divisão (dados/pautas_evergreen.json): 1 por clube, os mais buscados primeiro.
  python3 ferramentas/maquina.py historico CLUBE
      Títulos e palavras-chave já usados para o clube (site + Máquina), para não repetir pauta nem canibalizar busca.
  python3 ferramentas/maquina.py adicionar ARQUIVO.json
      Valida a matéria e grava na fila (maquina/fila/, codificada para o Google não indexar o texto antes do site).
      O site importa em até 15 minutos e publica no horário (publish_at). Sem foto conferida: use "foto_pendente" e a matéria
      vai pronta como rascunho para um redator pôr a foto (com crédito) e publicar (ele vira o autor).
  python3 ferramentas/maquina.py sem-pauta CLUBE --motivo "texto" [--sugestao "pauta para o redator"]
      Registra que não achou notícia confirmada nem tema histórico seguro (aparece no painel do site).
  python3 ferramentas/maquina.py clube CLUBE --cidade X --site URL --jornais "URL1, URL2" [--redes "URL, URL"]
      Guarda as fontes de um clube em maquina/clubes.json (preencha na 1ª vez que pesquisar o clube).
  python3 ferramentas/maquina.py posjogo-pendentes
      Jogos da base que terminaram (início + 1h50) nas últimas 30 horas e ainda não têm matéria pós-jogo.
      Se não houver nenhum, mostra "nenhum" e a execução pode terminar.
  python3 ferramentas/maquina.py versoes-pendentes [--horas 36]
      Matérias de redatores com 2 ou mais clubes paulistas marcados e as versões por clube que faltam (diretrizes/versoes.md).
  python3 ferramentas/maquina.py cobertura-6h
      Clubes paulistas das Séries A e B sem matéria no site há 6h ou mais (a Máquina cobre: diretrizes/cobertura.md).
  python3 ferramentas/maquina.py original ID
      Texto limpo da matéria original (para escrever a versão).
  python3 ferramentas/maquina.py avisar-site
      Pede ao site para ler a fila na hora (usado depois do push de um pós-jogo).
  python3 ferramentas/maquina.py limpar
      Apaga da fila os arquivos com mais de 3 dias (já importados pelo site).

Formato da matéria (ARQUIVO.json): veja diretrizes/maquina.md.
"""
import base64
import datetime
import gzip
import hashlib
import html
import json
import random
import math
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fotos_proibidas import AGENCIA, MSG as MSG_AGENCIA  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
M = RAIZ / "maquina"
FILA = M / "fila"
BR = datetime.timezone(datetime.timedelta(hours=-3))
SITE = "https://tudosobrepaulista.com.br/wp-json/wp/v2/"
PROIBIDO = re.compile(r"\b(bets?|odds?|palpites?|casas? de apostas?|bet365|betano|sportingbet|aposte)\b", re.I)
FONTE_PROIBIDA = re.compile(r"sofascore|flashscore|ogol\.|transfermarkt|fotmob|google\.com/search", re.I)
FOTO_OK = re.compile(r"^https://(upload\.wikimedia\.org|live\.staticflickr\.com|farm\d+\.staticflickr\.com|i\.ytimg\.com|[a-z0-9.-]+\.(com|com\.br|org|org\.br|net|net\.br|br))/", re.I)


def agora():
    return datetime.datetime.now(BR)


def ler(p, padrao):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return padrao


def gravar(p, d):
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def clubes():
    return ler(M / "clubes.json", {"clubes": []})


def achar_clube(slug):
    for c in clubes()["clubes"]:
        if c["slug"] == slug:
            return c
    raise SystemExit(f"ERRO: clube '{slug}' não está na fase atual (maquina/clubes.json)")


def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TSP-Maquina/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


_TERMOS = None


def termos():
    global _TERMOS
    if _TERMOS is None:
        _TERMOS = {}
        for p in (1, 2, 3):
            try:
                for t in baixar(f"{SITE}times?per_page=100&page={p}&_fields=id,slug"):
                    _TERMOS[t["slug"]] = t["id"]
            except Exception:  # noqa: BLE001
                break
    return _TERMOS


ESTOQUE_MAX = 100   # 13/12/2026 (Thiago): no máximo 100 matérias da Máquina esperando redator
TURNO_MAX = 25      # e até 25 novas por turno de 4h (0h, 4h, 8h, 12h, 16h, 20h)
PRIORIDADE = "4 grandes → feminino → A1 → A2 → A3 → A4 → base (bloco maior primeiro; dentro do bloco, o clube mais carente)"


def e_direto(it):
    """13/12/2026 (Thiago): exceções que publicam direto: coletiva/vídeo do clube e pré-jogo (página pilar, melhorada até o jogo)."""
    if it.get("desdobramento"):
        return False  # 13/12/2026: desdobramento de coletiva = rascunho com revisão humana, agendado ao aprovar
    # 01/01/2027 (Thiago): entrevista/fala que o Thiago autoriza publicar direto, mesmo sem vídeo do YouTube (ex.: reel oficial do clube)
    if it.get("tipo") == "coletiva" and (it.get("direto_autorizado") or {}).get("por") == "Thiago Barbalho":
        return True
    return bool((it.get("tipo") in ("coletiva", "video") and (it.get("video") or {}).get("id"))
                or it.get("intencao") or it.get("jm_tipo") == "pre" or it.get("tipo") == "prejogo")


def estoque_site():
    """Quantas matérias da Máquina esperam um redator no site (plugin TSP Máquina 1.9.9+). Sem resposta: conta o histórico."""
    try:
        r = json.loads(urllib.request.urlopen(urllib.request.Request(SITE.replace("wp/v2/", "tsp-maquina/v1/estoque"), headers={"User-Agent": "TSP-Maquina"}), timeout=20).read())
        return int(r["esperando"]), "site"
    except Exception:  # noqa: BLE001
        lim = (agora() - datetime.timedelta(hours=48)).strftime("%Y-%m-%d %H:%M")
        return sum(1 for i in historico()["itens"] if i.get("rascunho") and not i.get("direto") and i.get("publish_at", "") >= lim), "histórico 48h"


def turno_atual():
    t = agora()
    ini = t.replace(hour=t.hour - t.hour % 4, minute=0, second=0, microsecond=0)
    n = sum(1 for i in historico()["itens"] if i.get("criado", "") >= ini.strftime("%Y-%m-%d %H:%M") and not i.get("direto"))
    return n, ini


def materias_site(slug, n=20):
    tid = termos().get(slug)
    if not tid:
        return []
    out = []
    for tipo in ("materia", "posts"):
        try:
            out += baixar(f"{SITE}{tipo}?times={tid}&per_page={n}&_fields=date,title,link")
        except Exception:  # noqa: BLE001
            pass
    out.sort(key=lambda x: x["date"], reverse=True)
    return out[:n]


def historico():
    return ler(M / "historico.json", {"itens": []})


def slots_ocupados():
    return {i["publish_at"] for i in historico()["itens"] if i.get("tipo") not in ("posjogo", "video", "versao")}


def proximo_slot():
    hs = clubes().get("horarios", [])
    ocup = slots_ocupados()
    t = agora() + datetime.timedelta(minutes=10)
    for dia in range(0, 3):
        d = (t + datetime.timedelta(days=dia)).date()
        for h in hs:
            hh, mm = map(int, h.split(":"))
            s = datetime.datetime(d.year, d.month, d.day, hh, mm, tzinfo=BR)
            k = s.strftime("%Y-%m-%d %H:%M")
            if s > t and k not in ocup:
                return k
    return ""


COTA = {"a4": 16, "sem_divisao": 8, "feminino": 8}  # 07/12/2026: A4 = 1 de cada um dos 16 clubes


def cota_do_dia(dia):
    cont = {g: 0 for g in COTA}
    for i in historico()["itens"]:
        if i.get("tipo") not in ("posjogo", "video", "versao") and not i.get("pedido") and i["publish_at"][:10] == dia:
            g = grupo_de(i["clube"])
            if g in cont:
                cont[g] += 1
    return cont


def grupo_de(slug):
    for x in clubes()["clubes"]:
        if x["slug"] == slug:
            return x.get("grupo", "")
    return ""


def cmd_proximo(_a):
    slot = proximo_slot()
    h = historico()["itens"]
    ult_maquina = {}
    for i in h:
        ult_maquina[i["clube"]] = max(ult_maquina.get(i["clube"], ""), i["publish_at"])
    linhas = []
    for c in clubes()["clubes"]:
        ms = materias_site(c["slug"], 1)
        ult = ms[0]["date"][:16].replace("T", " ") if ms else "0000"
        ult = max(ult, ult_maquina.get(c["slug"], ""))
        linhas.append((ult, c))
    linhas.sort(key=lambda x: x[0])
    # Cota diária (07/11/2026): 8 da A4, 8 sem divisão e 8 do feminino. Sugere primeiro o grupo mais atrasado no dia do horário livre.
    dia_slot = (slot or agora().strftime("%Y-%m-%d"))[:10]
    cont = cota_do_dia(dia_slot)
    grupos = sorted([g for g in COTA if cont[g] < COTA[g]], key=lambda g: cont[g] - COTA[g])
    candidatos = []
    for g in grupos:
        lista = [x for x in linhas if x[1].get("grupo") == g][:4]
        random.shuffle(lista)
        candidatos += lista[:2 if len(grupos) > 1 else 6]
    candidatos = candidatos[:6]
    print(f"Cota de {dia_slot}: A4 {cont['a4']}/8 · sem divisão {cont['sem_divisao']}/8 · feminino {cont['feminino']}/8" + ("" if grupos else " → COTA DO DIA COMPLETA"))
    print(f"Próximo horário livre: {slot or '(nenhum nas próximas 48h)'}")
    print("Clubes sugeridos (dos grupos que ainda não bateram a cota do dia; os mais esquecidos; use o 1º, se não houver pauta passe para o próximo):")
    for ult, c in candidatos:
        print(f"- {c['slug']} | {c['nome']} | { {'a4': 'A4', 'feminino': 'feminino'}.get(c.get('grupo'), 'sem divisão') } | última matéria: {ult if ult != '0000' else 'nunca'} | cidade: {c['cidade'] or '?'} | site: {c['site_oficial'] or '?'}")
    hoje = agora().strftime("%Y-%m-%d")
    feitos = [i for i in h if i["publish_at"].startswith(hoje)]
    futuros = sorted(i["publish_at"] for i in h if i["publish_at"] > agora().strftime("%Y-%m-%d %H:%M"))
    print(f"\nEstoque agendado à frente: {len(futuros)} matéria(s)" + (f" (até {futuros[-1]})" if futuros else ""))
    print(f"Máquina hoje: {len(feitos)} matéria(s): " + ", ".join(f"{i['publish_at'][11:]} {i['clube']}" for i in feitos))
    sd = [i for i in feitos if grupo_de(i["clube"]) == "sem_divisao"]
    ev = [i for i in feitos if i.get("tipo") == "historia"]
    print(f"Evergreen hoje: {len(ev)} de no máximo 4 (cota diária: 8 A4, 8 sem divisão, 8 feminino)")


HORARIOS_A1 = ["08:00", "09:40", "11:20", "13:00", "14:40", "16:20", "18:00", "19:40", "21:20", "22:00"]
PAUTAS_EV = Path(__file__).resolve().parent.parent / "dados" / "pautas_evergreen.json"


def ler_pautas_ev():
    try:
        return json.loads(PAUTAS_EV.read_text())
    except Exception:  # noqa: BLE001
        return {"pautas": []}


def marcar_pauta_ev(pid, quando, obs=""):
    d = ler_pautas_ev()
    for x in d["pautas"]:
        if x["id"] == pid:
            x["feito"] = quando
            if obs:
                x["obs"] = obs
    PAUTAS_EV.write_text(json.dumps(d, ensure_ascii=False, indent=1))


def cmd_evergreen(a):
    """Pautas evergreen do dia dos clubes sem divisão: uma por clube, os mais buscados primeiro."""
    n = int(opc(a, "--n") or 6)
    if "--pular" in a:
        pid = a[a.index("--pular") + 1]
        marcar_pauta_ev(pid, "pulada " + agora().strftime("%Y-%m-%d"), opc(a, "--motivo") or "")
        print(f"pauta {pid} marcada como pulada")
        return
    h = historico()["itens"]
    lim = (agora() - datetime.timedelta(days=6)).strftime("%Y-%m-%d")
    recentes = {i["clube"] for i in h if i.get("tipo") == "historia" and i["publish_at"] >= lim}
    hoje = agora().strftime("%Y-%m-%d")
    feitas_hoje = sum(1 for x in ler_pautas_ev()["pautas"] if str(x.get("feito", "")).startswith(hoje))
    pend = [x for x in ler_pautas_ev()["pautas"] if not x.get("feito")]
    pend.sort(key=lambda x: (x["ordem"], -x["buscas_site"]))
    out, vistos = [], set()
    for x in pend:
        if x["clube"] in vistos or x["clube"] in recentes:
            continue
        vistos.add(x["clube"])
        out.append(x)
        if len(out) >= max(0, n - feitas_hoje):
            break
    print(f"Evergreen dos clubes sem divisão: {feitas_hoje} feitas hoje, meta 6. Pendentes no total: {len(pend)}.")
    if not out:
        print("nenhuma pauta disponível agora (meta do dia cumprida ou clubes com matéria nos últimos 6 dias)")
    for x in out:
        print(f"- pauta_evergreen: {x['id']} | {x['clube_nome']} ({x['clube']}) | tema: {x['tema']} | foco: {x['foco']} | título sugerido: {x['titulo_sugerido']} | intenção: {x['intencao']}")


def cmd_historico(a):
    slug = a[0]
    c = achar_clube(slug)
    print(f"== {c['nome']} ({slug}) | cidade: {c['cidade']} | site: {c['site_oficial']} | jornais: {', '.join(c['jornais_locais'])}")
    print("Matérias no site (mais recentes):")
    for m in materias_site(slug, 25):
        print(f"- {m['date'][:10]} | {re.sub('<[^>]+>', '', m['title']['rendered'])} | {m['link']}")
    print("Matérias da Máquina (título | palavra-chave | tipo):")
    for i in historico()["itens"]:
        if i["clube"] == slug:
            print(f"- {i['publish_at'][:10]} | {i['titulo']} | {i['foco']} | {i['tipo']}")


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(ch for ch in s if unicodedata.category(ch) != "Mn"))


MAQ_AUTORES = {3, 39}  # Máquina e Redação TSP: matérias delas não geram versões


def termos_times(ids):
    if not ids:
        return {}
    url = "https://tudosobrepaulista.com.br/wp-json/wp/v2/times?per_page=100&_fields=id,slug,name&include=" + ",".join(str(i) for i in ids)
    return {t["id"]: t for t in baixar(url)}


def cmd_versoes_pendentes(a):
    horas = int(a[a.index("--horas") + 1]) if "--horas" in a else 36
    depois = (agora() - datetime.timedelta(hours=horas)).strftime("%Y-%m-%dT%H:%M:%S")
    ms = baixar(f"https://tudosobrepaulista.com.br/wp-json/wp/v2/materia?after={depois}&per_page=100&_fields=id,date,author,times,title,link")
    feitos = {(i.get("versao_de"), i["clube"]) for i in historico()["itens"] if i.get("tipo") == "versao"}
    ms = [m for m in ms if m["author"] not in MAQ_AUTORES and len(m.get("times") or []) >= 2]
    tt = termos_times(sorted({t for m in ms for t in m["times"]}))
    total = 0
    for m in sorted(ms, key=lambda x: x["date"]):
        tit = re.sub("<[^>]+>", "", m["title"]["rendered"])
        nt = norm(tit)
        clubes_m = [tt[t] for t in m["times"] if t in tt]
        pos = sorted(clubes_m, key=lambda c: (nt.find(norm(c["name"])) if norm(c["name"]) in nt else 9999))
        principal = pos[0]
        faltam = [c for c in clubes_m if c["id"] != principal["id"] and (m["id"], c["slug"]) not in feitos]
        if not faltam:
            continue
        total += len(faltam)
        print(f"- matéria {m['id']} | {m['date'][:16]} | {tit}")
        print(f"  {m['link']}")
        print(f"  ótica original: {principal['name']} ({principal['slug']}) | versões que faltam: " + ", ".join(f"{c['name']} ({c['slug']})" for c in faltam))
    print(f"\n{total} versão(ões) pendente(s)." if total else "nenhuma")


def checar_citacoes(corpo):
    """Boas práticas (08/11/2026): fonte vai no rodapé (campo fontes), não repetida no texto."""
    txt = " ".join(str(b.get("p", "")) for b in corpo if isinstance(b, dict))
    t = _sem_acento(txt)
    e = []
    if re.search(r"(tambem foi confirmad|confirmad[oa]s? (tambem )?(por|pelo|pela)|duas fontes|fontes consultadas|segundo as fontes|de acordo com as fontes|checad[oa] (em|com))", t):
        e.append("não escreva sobre a checagem no texto ('confirmado também por X', 'duas fontes'): as fontes já aparecem no rodapé da matéria")
    n = len(re.findall(r"\b(segundo|de acordo com|conforme)\b", t))
    # 28/12/2026 (Thiago: "excesso de citação de outros veículos, algo muito robótico"): conta também os nomes de veículo
    # e os verbos de relato ("o jornal lembra", "o Metrópoles informa", "diz que") no texto.
    veic = re.findall(r"\b(ge|globo esporte|uol|espn|lance|gazeta esportiva|cnn( brasil)?|portal terra|estadao|folha|o globo|agencia brasil|metropoles|"
                      r"o povo|itatiaia|super radio tupi|radio tupi|jovem pan|band|record|sportv|premiere|futebol interior|dgabc|diario do nordeste|"
                      r"estado de minas|gazeta do povo|zero hora|jornal do commercio|o jornal|a reportagem|o portal|o site|a emissora|a radio)\b", t)
    relato = re.findall(r"\b(informa|informou|diz que|disse que|afirma|lembra|lembrou|destaca|destacou|aponta|apontou|apurou|noticiou|publicou|chama de|reportagens?)\b", t)
    if n > 2:
        e.append(f"excesso de atribuição ({n}x 'segundo/de acordo com/conforme'): no máximo 2")
    if len(veic) > 2:
        e.append(f"o texto cita veículos {len(veic)} vezes ({', '.join(sorted(set(v[0] if isinstance(v, tuple) else v for v in veic)))}): fato público (data, horário, local, quem joga, preço oficial) não precisa de crédito no texto; "
                 "as fontes já estão no rodapé. Cite um veículo no máximo 2 vezes, de forma natural, só quando a informação for dele (exclusiva) ou quando a notícia é o que ele publicou")
    if len(relato) > 3:
        e.append(f"texto com cara de relatório ({len(relato)} verbos de relato: 'informa', 'diz que', 'lembra'...): conte a notícia com a voz do TSP, explique o que ela significa para o clube e o torcedor")
    return e
    return e


def _sem_acento(t):
    import unicodedata
    return "".join(ch for ch in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(ch) != "Mn")


def checar_mostra(foto, titulo, nome_clube, tipo=""):
    """Critério de foto (08/11/2026): a foto tem que mostrar exatamente o assunto da matéria."""
    m = _sem_acento(foto.get("mostra", ""))
    t = _sem_acento(titulo)
    if len(m) < 25:
        return ["foto.mostra obrigatório: descreva em uma frase o que a foto mostra (quem, qual jogo/momento, quando). Ex.: \"Jogadores do Novorizontino e do Criciúma disputam bola no Jorjão, 21/07/2026\""]
    e = []
    palavras = [w for w in re.findall(r"[a-z]{4,}", _sem_acento(nome_clube)) if w not in ("clube", "esporte", "futebol", "associacao", "atletico", "sport", "feminino")]
    if palavras and not any(w in m for w in palavras):
        e.append(f"foto.mostra precisa citar o clube ({nome_clube}): a foto tem que ser do clube da matéria")
    if re.search(r"titulo|campe|acesso|conquist", t) and not re.search(r"decid|busca|pode |briga|sonha|disputa|rumo|luta|vai |precisa|chance", t) and not re.search(r"titulo|campe|taca|trofeu|comemor|festa|acesso|conquist", m):
        e.append("matéria de título/acesso/conquista: a foto tem que ser da conquista (taça, comemoração), não foto genérica")
    if re.search(r" x |contra |decide|enfrenta|duelo|jogo|partida|rodada", t) and not re.search(r" x |jogo|partida|lance|disputa|gol|rodada|campo|treino|escala", m) and not re.search(r"titulo|campe|comemor", m) \
            and not re.search(r"coletiva|entrevista", m):  # 13/12/2026: fala de coletiva (estilo de jogo etc.) usa o print da coletiva
        e.append("matéria de jogo: a foto tem que ser de jogo (de preferência entre os mesmos times), não retrato, estádio vazio ou arte")
    # 04/12/2026: em história de clube o escudo vale (regra 20); arte, montagem e card continuam proibidos em tudo
    if re.search(r"\barte\b|montagem|card |banner", m) or (tipo != "historia" and re.search(r"logo|escudo", m)):
        e.append("arte, escudo, logo ou montagem não servem como foto principal (escudo só em história de clube)")
    return e


def cmd_publicar_rascunhos(a):
    """24/11/2026: rascunhos da Máquina que só esperavam foto recebem a foto de arquivo do clube e são publicados."""
    raise SystemExit("DESLIGADO (13/12/2026, regra 31 do Thiago): a Máquina não publica nada; um redator valida, põe a foto e publica.")
    dias = int(opc(a, "--dias") or 3)
    lim = (agora() - datetime.timedelta(days=dias)).strftime("%Y-%m-%d")
    h = historico()["itens"]
    n = 0
    cache = {}
    for i in h:
        if not i.get("rascunho") or i.get("publish_at", "") < lim or i.get("rascunho_solto"):
            continue
        cl = i.get("clube", "")
        fa = foto_de_arquivo(cl, titulo=i.get("titulo", ""))  # uma foto diferente e da mesma categoria para cada matéria
        if not fa:
            print(f"- sem foto de arquivo: {cl} | {i.get('titulo', '')[:70]}")
            continue
        nome_c = (achar_clube(cl) or {}).get("nome", cl) if cl else cl
        foto = dict(fa, mostra=f"Foto de arquivo do {nome_c}, usada em outra matéria do TSP ({fa['credito']})")
        # 29/11/2026: matéria agendada (plantão) não pode sair antes da hora: a troca com publicação vai no horário dela
        slot = max(agora().strftime("%Y-%m-%d %H:%M"), i.get("publish_at", ""))
        it = {"id": "f" + hashlib.md5((i["id"] + foto["url"]).encode()).hexdigest()[:12], "tipo": "troca_foto", "alvo": i["id"], "foto": foto, "publicar": True}
        z = base64.b64encode(gzip.compress(json.dumps(it, ensure_ascii=False).encode("utf-8"))).decode()
        nome = f"{slot.replace('-', '').replace(' ', '-').replace(':', '')}-foto-{i['id']}.json"
        gravar(FILA / nome, {"v": 1, "id": it["id"], "publish_at": slot, "z": z})
        i["rascunho_solto"] = slot
        n += 1
        print(f"- solto: {cl} | {i.get('titulo', '')[:70]}")
    gravar(M / "historico.json", {"itens": h})
    escrever_indice()
    print(f"{n} rascunho(s) com foto de arquivo na fila para publicar. Commit, push e avisar-site.")


def cmd_lixeira(a):
    """lixeira MAQ_ID: manda para a lixeira o RASCUNHO dessa matéria da Máquina (publicada não é tocada)."""
    alvo = a[0]
    slot = agora().strftime("%Y-%m-%d %H:%M")
    it = {"id": "x" + hashlib.md5(alvo.encode()).hexdigest()[:12], "tipo": "lixeira", "alvo": alvo}
    z = base64.b64encode(gzip.compress(json.dumps(it).encode("utf-8"))).decode()
    nome = f"{slot.replace('-', '').replace(' ', '-').replace(':', '')}-lixeira-{alvo}.json"
    gravar(FILA / nome, {"v": 1, "id": it["id"], "publish_at": slot, "z": z})
    escrever_indice()
    print(f"OK: {nome}. Commit, push e avisar-site.")


def cmd_despublicar(a):
    """despublicar MAQ_ID --motivo "texto": tira do ar (volta a rascunho) uma matéria PUBLICADA pela Máquina (plugin 1.9.3+)."""
    alvo = a[0]
    motivo = a[a.index("--motivo") + 1] if "--motivo" in a else ""
    if not any(i["id"] == alvo for i in historico()["itens"]):
        raise SystemExit(f"ERRO: {alvo} não é matéria da Máquina (matéria de redator não se mexe por aqui)")
    slot = agora().strftime("%Y-%m-%d %H:%M")
    it = {"id": "d" + hashlib.md5(alvo.encode()).hexdigest()[:12], "tipo": "despublicar", "alvo": alvo, "motivo": motivo}
    z = base64.b64encode(gzip.compress(json.dumps(it, ensure_ascii=False).encode("utf-8"))).decode()
    nome = f"{slot.replace('-', '').replace(' ', '-').replace(':', '')}-despublicar-{alvo}.json"
    gravar(FILA / nome, {"v": 1, "id": it["id"], "publish_at": slot, "z": z})
    escrever_indice()
    print(f"OK: {nome}. Commit, push e avisar-site.")


def cmd_corrigir(a):
    """corrigir MAQ_ID --de "texto" --para "texto": troca um nome/termo errado em matéria da Máquina (texto, título, resumo,
    FAQ, fontes, SEO e alt da foto). Só com pedido do Thiago ou do Vinicius (plugin 1.9.9+)."""
    alvo = a[0]
    de, para = a[a.index("--de") + 1], a[a.index("--para") + 1]
    if not any(i["id"] == alvo for i in historico()["itens"]):
        raise SystemExit(f"ERRO: {alvo} não é matéria da Máquina")
    slot = agora().strftime("%Y-%m-%d %H:%M")
    it = {"id": "c" + hashlib.md5((alvo + de + para).encode()).hexdigest()[:12], "tipo": "corrigir_texto", "alvo": alvo, "de": de, "para": para}
    z = base64.b64encode(gzip.compress(json.dumps(it, ensure_ascii=False).encode("utf-8"))).decode()
    nome = f"{slot.replace('-', '').replace(' ', '-').replace(':', '')}-corrigir-{alvo}-{it['id'][:5]}.json"
    gravar(FILA / nome, {"v": 1, "id": it["id"], "publish_at": slot, "z": z})
    escrever_indice()
    print(f"OK: {nome}. Commit, push e avisar-site.")


def foto_escolhida_por_redator(titulo):
    """01/12/2026 (Thiago: "atualizamos a foto e você voltou pra antiga"): a Máquina NUNCA troca uma foto que uma pessoa
    da redação pôs na matéria. Foto enviada pela Máquina tem autor 0 na biblioteca; qualquer outro autor = foto de gente.
    Devolve o motivo da recusa (texto) ou "" se pode trocar. Sem acesso ao site, recusa (use --forcar só com ordem do Thiago)."""
    import html as _h
    import urllib.parse as _u
    try:
        ms = baixar(f"{SITE}materia?search={_u.quote(titulo[:80])}&per_page=5&_fields=id,title,featured_media")
    except Exception as e:  # noqa: BLE001
        return f"não consegui conferir no site quem pôs a foto atual ({e}); sem conferir, não troco (regra de 01/12/2026)"
    for m in ms:
        if norm(_h.unescape((m.get("title") or {}).get("rendered", ""))) != norm(titulo):
            continue
        if not m.get("featured_media"):
            return ""
        try:
            md = baixar(f"{SITE}media/{m['featured_media']}?_fields=id,author")
        except Exception:  # noqa: BLE001
            return "não consegui ler a foto atual da matéria no site; sem conferir, não troco"
        if int(md.get("author") or 0) != 0:
            return (f"a foto atual da matéria (mídia {md.get('id')}) foi posta por uma pessoa da redação: a Máquina não troca "
                    "foto escolhida por gente (regra do Thiago, 01/12/2026)")
        return ""
    return ""


def cmd_trocar_foto(a):
    alvo = a[0]
    def opt(n):
        return a[a.index(n) + 1] if n in a else ""
    foto = {"url": opt("--url"), "credito": opt("--credito"), "fonte": opt("--fonte"), "alt": opt("--alt"), "mostra": opt("--mostra")}
    if not FOTO_OK.match(foto["url"]) or not foto["credito"] or not foto["fonte"]:
        raise SystemExit("ERRO: --url (https), --credito, --fonte e --mostra são obrigatórios")
    if AGENCIA.search(" ".join(foto.values())):
        raise SystemExit("ERRO: " + MSG_AGENCIA)
    h = next((i for i in historico()["itens"] if i["id"] == alvo), None)
    cl = next((k for k in json.loads((RAIZ / "maquina" / "clubes.json").read_text(encoding="utf-8"))["clubes"] if h and k["slug"] == h.get("clube")), {})
    err = checar_mostra(foto, (h or {}).get("titulo", ""), cl.get("nome", ""))
    if err:
        raise SystemExit("ERRO:\n" + "\n".join(err))
    if not any(i["id"] == alvo for i in historico()["itens"]):
        raise SystemExit(f"ERRO: matéria {alvo} não está no histórico da Máquina")
    if "--forcar" not in a:
        dono = foto_escolhida_por_redator((h or {}).get("titulo", ""))
        if dono:
            raise SystemExit("ERRO: " + dono)
    slot = agora().strftime("%Y-%m-%d %H:%M")
    it = {"id": "f" + hashlib.md5((alvo + foto["url"]).encode()).hexdigest()[:12], "tipo": "troca_foto", "alvo": alvo, "foto": foto}
    if "--publicar" in a:
        print("AVISO: --publicar ignorado (regra 31, 13/12/2026): a matéria continua em rascunho para um redator publicar.")  # rascunho que só esperava a foto é publicado na hora (02/12/2026)
    z = base64.b64encode(gzip.compress(json.dumps(it, ensure_ascii=False).encode("utf-8"))).decode()
    nome = f"{slot.replace('-', '').replace(' ', '-').replace(':', '')}-foto-{alvo}.json"
    gravar(FILA / nome, {"v": 1, "id": it["id"], "publish_at": slot, "z": z})
    escrever_indice()
    print(f"OK: troca de foto na fila ({nome}). Commit, push e avisar-site.")


BLOCOS = {"A1": ["botafogosp", "capivariano", "corinthians", "ferroviaria", "guarani", "juventus", "mirassol", "noroeste", "novorizontino", "palmeiras", "portuguesa", "primavera", "bragantino", "santos", "saobernardo", "saopaulo"], "A2": ["aguasanta", "interdelimeira", "ituano", "linense", "marilia", "monteazul", "osasco-sporting", "pontepreta", "portuguesasantista", "santoandre", "saojose", "sertaozinho", "taubate", "veloclube", "votuporanguense", "xvdepiracicaba"], "A3": ["bandeirante", "catanduva", "ec-sao-bernardo", "francana", "prudente", "inter-de-bebedouro", "itapirense", "paulista-jundiai", "penapolense", "rio-branco", "rioclaro", "rio-preto", "saobento", "uniao-barbarense", "uniao-sao-joao", "xv-de-jau"]}


def ultima_materia_de(slugs):
    """Matéria mais recente do site entre os clubes (slugs da classificação Times): (horas, título, data)."""
    ts = baixar("https://tudosobrepaulista.com.br/wp-json/wp/v2/times?per_page=100&_fields=id,slug&slug=" + ",".join(slugs))
    ids = [str(t["id"]) for t in ts]
    if not ids:
        return 999, "(nenhuma)"
    ms = baixar("https://tudosobrepaulista.com.br/wp-json/wp/v2/materia?per_page=1&_fields=date,title&times=" + ",".join(ids))
    if not ms:
        return 999, "(nenhuma)"
    d = datetime.datetime.fromisoformat(ms[0]["date"]).replace(tzinfo=BR)
    return (agora() - d).total_seconds() / 3600, re.sub("<[^>]+>", "", ms[0]["title"]["rendered"])


def pautas_de(slugs):
    try:
        d = json.loads((RAIZ / "api" / "pautas.json").read_text(encoding="utf-8"))
    except Exception:  # noqa
        return []
    lim = (agora() - datetime.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M")
    return [x for x in d.get("itens", []) if x.get("clube") in slugs and str(x.get("gerado") or x.get("quando") or "") >= lim]


def rascunho_recente(slugs, horas):
    """Matéria da Máquina mandada sem foto (rascunho para redator) nas últimas `horas` para estes clubes."""
    lim = (agora() - datetime.timedelta(hours=horas)).strftime("%Y-%m-%d %H:%M")
    return next((i for i in reversed(historico()["itens"]) if i.get("rascunho") and i["clube"] in slugs and i["publish_at"] >= lim), None)


def cmd_cobertura(a):
    """Clubes paulistas das Séries A e B sem matéria no site há 6 horas ou mais."""
    limite = float(a[a.index("--horas") + 1]) if "--horas" in a else 6
    t = agora()
    out = []
    for c in clubes()["clubes"]:
        if c.get("grupo") != "nacional":
            continue
        ms = materias_site(c["slug"], 1)
        if ms:
            d = datetime.datetime.fromisoformat(ms[0]["date"]).replace(tzinfo=BR)
            h = (t - d).total_seconds() / 3600
            tit = re.sub("<[^>]+>", "", ms[0]["title"]["rendered"])
        else:
            h, tit = 999, "(nenhuma)"
        r = rascunho_recente([c["slug"]], limite)
        if h >= limite and r:
            print(f"- {c['slug']} | rascunho da Máquina esperando foto do redator: {r['titulo']} (não escreva outra)")
        elif h >= limite:
            out.append((h, c, tit))
    # Blocos da home do Paulistão A1, A2 e A3 (redação): das 8h às 23h59, nenhum bloco fica 6h sem matéria nova
    nac = {c["slug"] for c in clubes()["clubes"] if c.get("grupo") == "nacional"}
    blocos = []
    if 8 <= t.hour <= 23:
        for nome, slugs in BLOCOS.items():
            sl = [x for x in slugs if x not in nac]
            h, tit = ultima_materia_de(sl)
            r = rascunho_recente(sl, limite)
            if h >= limite and r:
                print(f"- BLOCO Paulistão {nome} | rascunho da Máquina esperando foto do redator: {r['titulo']} (não escreva outra)")
            elif h >= limite:
                esquec = []
                for x in sl:
                    hx, _ = ultima_materia_de([x])
                    esquec.append((hx, x))
                esquec.sort(reverse=True)
                blocos.append((nome, h, tit, [x for _, x in esquec[:4]], pautas_de(sl)))
    for h, c, tit in sorted(out, key=lambda x: -x[0]):
        print(f"- {c['slug']} | {c['nome']} ({c.get('divisao', '')}) | última matéria há {h:.1f}h: {tit}")
        for p in pautas_de([c["slug"]])[:2]:
            print(f"    pauta da redação: {p['titulo']} | fontes: " + ", ".join(f['url'] for f in p.get('fontes', [])))
    for nome, h, tit, esq, ps in blocos:
        print(f"- BLOCO Paulistão {nome} | última matéria do bloco há {h:.1f}h: {tit}")
        print(f"    clubes mais esquecidos: {', '.join(esq)} (escreva 1 matéria para o bloco, de preferência de uma pauta abaixo)")
        for p in ps[:4]:
            print(f"    pauta da redação ({p['clube']}): {p['titulo']} | fontes: " + ", ".join(f['url'] for f in p.get('fontes', [])))
    if not out and not blocos:
        print("nenhum")


def cmd_original(a):
    m = baixar(f"https://tudosobrepaulista.com.br/wp-json/wp/v2/materia/{int(a[0])}?_fields=id,date,link,title,content,times")
    import html as _h
    txt = re.sub(r"<(script|style|figure)[^>]*>.*?</\1>", " ", m["content"]["rendered"], flags=re.S)
    txt = re.sub(r"</(p|h2|h3|li|blockquote)>", "\n", txt)
    txt = _h.unescape(re.sub(r"<[^>]+>", "", txt))
    print(f"ID {m['id']} | {m['date'][:16]} | {m['link']}")
    print(_h.unescape(m["title"]["rendered"]))
    print("clubes marcados:", ", ".join(f"{t['name']} ({t['slug']})" for t in termos_times(m.get("times") or []).values()))
    print("-" * 60)
    print(re.sub(r"\n\s*\n+", "\n\n", txt).strip())


def adicionar_versao(it):
    erros = []
    for k in ("versao_de", "clube", "clube_nome", "titulo", "subtitulo", "corpo", "resumo", "foco", "meta_title", "meta_desc", "tags", "fontes"):
        if not it.get(k):
            erros.append(f"falta '{k}'")
    if sum(1 for b in it.get("corpo", []) if isinstance(b, dict) and b.get("p")) < 4:
        erros.append("corpo precisa de pelo menos 4 parágrafos")
    for b in it.get("corpo", []):
        if not (isinstance(b, dict) and len(b) == 1 and (list(b)[0] in ("p", "h2", "h3", "citacao", "tabela") or (list(b)[0] == "link" and str(b["link"].get("url", "")).startswith("https://tudosobrepaulista.com.br/")))):
            erros.append(f"bloco mal formado {b!r}")
    if len(it.get("titulo", "")) > 100 or len(it.get("meta_title", "")) > 65 or len(it.get("meta_desc", "")) > 160:
        erros.append("titulo (100), meta_title (65) ou meta_desc (160) longos demais")
    if norm(it.get("clube_nome", "x")).split()[0] not in norm(it.get("titulo", "")):
        erros.append("o nome do clube da versão precisa estar no título")
    if not any(f"tudosobrepaulista.com.br" in str(f.get("url", "")) for f in it.get("fontes", [])):
        erros.append("a 1ª fonte é a matéria original do redator (link do TSP)")
    # 29/11/2026 (Thiago): matéria sobre a história do CLUBE (fundação, títulos, campanhas, como nasceu) leva escudo,
    # mascote, estádio, sede, taça ou torcida na foto. Nunca o retrato de um jogador qualquer.
    if it.get("tipo") == "historia" and foto and re.search(r"hist[óo]ria|funda[çc][ãa]o|t[íi]tulos|campanhas|como nasceu|quem criou", it.get("titulo", ""), re.I) \
            and not re.search(r"escudo|mascote|est[áa]dio|arquibancada|sede|ta[çc]a|trof[ée]u|torcida|bandeira|time posado|elenco campe[ãa]o", foto.get("mostra", ""), re.I):
        erros.append("história de clube: a foto tem que ser o escudo, o mascote, o estádio, a sede, a taça ou a torcida (diga isso em foto.mostra), "
                     "nunca um jogador qualquer (regra do Thiago, 29/11/2026). Escudo: página do clube na Wikipédia/Commons ou site oficial")
    if PROIBIDO.search(json.dumps(it, ensure_ascii=False)):
        erros.append("conteúdo de aposta não pode")
    h = historico()["itens"]
    if any(i.get("tipo") == "versao" and i.get("versao_de") == it.get("versao_de") and i["clube"] == it.get("clube") for i in h):
        erros.append("esta versão já existe")
    if erros:
        raise SystemExit("ERRO:\n" + "\n".join(erros))
    slot = agora().strftime("%Y-%m-%d %H:%M")
    it["publish_at"] = slot
    it["tipo"] = "versao"
    it["id"] = "v" + hashlib.md5(f"{it['versao_de']}-{it['clube']}".encode()).hexdigest()[:12]
    FILA.mkdir(parents=True, exist_ok=True)
    z = base64.b64encode(gzip.compress(json.dumps(it, ensure_ascii=False).encode("utf-8"))).decode()
    nome = f"{slot.replace('-', '').replace(' ', '-').replace(':', '')}-v{it['versao_de']}-{it['clube']}.json"
    gravar(FILA / nome, {"v": 1, "id": it["id"], "publish_at": slot, "z": z})
    escrever_indice()
    d = historico()
    d["itens"].append({"id": it["id"], "clube": it["clube"], "titulo": it["titulo"], "foco": it["foco"], "tipo": "versao", "publish_at": slot, "foto": True, "versao_de": it["versao_de"]})
    d["itens"] = d["itens"][-2000:]
    gravar(M / "historico.json", d)
    print(f"OK: versão de {it['clube']} da matéria {it['versao_de']} na fila ({nome}). Commit, push e avisar-site.")


FOTOS_USADAS = M / "fotos_usadas.json"


def fotos_usadas():
    try:
        return json.loads(FOTOS_USADAS.read_text())
    except Exception:  # noqa: BLE001
        return {}


def categoria_foto(titulo, slugs=()):
    """25/11/2026 (Thiago: foto do profissional na matéria da base): 'pro', 'sub20', 'sub17'... + '-fem' quando feminino."""
    t = _sem_acento(titulo or "")
    sl = " ".join(slugs or [])
    m_ = re.search(r"\bsub[\s-]?(\d{2})\b", t) or re.search(r"sub-?(\d{2})", sl)
    if m_:
        c = "sub" + m_.group(1)
    elif re.search(r"copinha|copa sao paulo de futebol j", t):
        c = "sub20"
    else:
        c = "pro"
    if re.search(r"feminin|\bmeninas\b|bragantinas|sereias|brabas|guerreiras", t + " " + sl):
        c += "-fem"
    return c


def foto_do_banco(slug):
    """08/12/2026: foto provisória do banco de imagens (dados/banco_imagens.json): estádio ou time do clube primeiro, escudo por último."""
    try:
        imgs = json.load(open(RAIZ / "dados" / "banco_imagens.json", encoding="utf-8"))["imagens"]
    except Exception:  # noqa: BLE001
        return None
    cand = [x for x in imgs if slug in (x.get("clubes") or []) and x.get("conferida")]
    cand.sort(key=lambda x: {"estadio": 0, "time": 1, "torcida": 2, "escudo": 9}.get(x.get("tipo", ""), 5))
    for x in cand:
        return {"url": x["url"], "credito": x["credito"], "fonte": x.get("fonte", ""), "alt": x.get("mostra", "")[:120],
                "mostra": "Foto provisória do banco de imagens do TSP: " + x.get("mostra", ""), "licenca": x.get("licenca", ""), "arquivo": True}
    return None


def anotar_foto_a_trocar(it):
    """08/12/2026: lista das matérias que subiram com foto provisória (a redação troca no site depois)."""
    arq = RAIZ / "maquina" / "fotos_a_trocar.json"
    try:
        lst = json.load(open(arq, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        lst = []
    lst.append({"id": it.get("id", ""), "titulo": it.get("titulo", ""), "clube": it.get("clube", ""), "publish_at": it.get("publish_at", ""),
                "foto_provisoria": (it.get("foto") or {}).get("url", ""), "falta": it.get("foto_pendente_original", "")})
    gravar(arq, lst[-300:])


def foto_de_arquivo(slug, marcar=True, titulo="", repetir=False):
    """24/11/2026: matéria sem foto conferida não fica mais presa como rascunho. Usa a foto de outra matéria do mesmo clube,
    com o crédito da legenda. Pula reprodução de vídeo, arte e imagem gerada.
    Correção 24/11 (Thiago: "três fotos repetidas e que não conecta com a matéria"):
      - só vale matéria marcada SÓ com esse clube, e a foto tem de ter sido enviada para aquela matéria (original);
      - a legenda não pode citar outro clube;
      - nunca repete: cada foto usada fica em maquina/fotos_usadas.json e não volta a ser escolhida."""
    import html as _h
    tid = termos().get(slug)
    if not tid:
        return None
    usadas = fotos_usadas()
    nome = ((achar_clube(slug) or {}).get("nome") or slug).lower()
    outros = [x["nome"].lower() for x in clubes()["clubes"] if x.get("slug") != slug and len(x.get("nome", "")) > 4 and x["nome"].lower() not in nome]
    for pg in (1, 2, 3):
        try:
            ms = baixar(f"{SITE}materia?times={tid}&per_page=30&page={pg}&_fields=id,featured_media,link,times,author,title")
        except Exception:  # noqa: BLE001
            break
        for x in ms:
            if not x.get("featured_media") or list(x.get("times") or []) != [tid] or x.get("author") == 3:
                continue  # 25/11: nunca de matéria da Máquina (evita foto de arquivo de foto de arquivo)
            if categoria_foto(_h.unescape((x.get("title") or {}).get("rendered", "")), [slug]) != categoria_foto(titulo, [slug]):
                continue  # 25/11: base só com foto da mesma categoria; profissional nunca com foto da base; feminino só feminino
            try:
                md = baixar(f"{SITE}media/{x['featured_media']}?_fields=source_url,caption,alt_text,media_details,post")
            except Exception:  # noqa: BLE001
                continue
            url = md.get("source_url", "")
            if not url or (url in usadas and not repetir) or md.get("post") != x["id"] or re.search(r"\.avif(\?|$)", url, re.I):
                continue
            cap = _h.unescape(re.sub(r"<[^>]+>", "", (md.get("caption") or {}).get("rendered", ""))).strip()
            w = int((md.get("media_details") or {}).get("width") or 0)
            if w < 900 or not cap or re.search(r"chatgpt|dall-?e|gemini|midjourney|\bia\b|arte|card|screenshot|formato-novo", url + " " + cap, re.I):
                continue
            if re.search(r"reprodu[cç][aã]o|youtube|instagram", cap, re.I) or AGENCIA.search(cap + " " + url):
                continue
            txt = (cap + " " + (md.get("alt_text") or "")).lower()
            if any(re.search(r"(^|\W)" + re.escape(o) + r"(\W|$)", txt) for o in outros):
                continue
            cred = cap if cap.lower().startswith("foto") else "Foto: " + cap.rstrip(".")
            if marcar:
                usadas[url] = {"clube": slug, "em": agora().strftime("%Y-%m-%d %H:%M")}
                gravar(FOTOS_USADAS, usadas)
            return {"url": url, "credito": cred, "fonte": x.get("link", ""), "alt": md.get("alt_text") or f"Foto de arquivo do clube ({cred})",
                    "mostra": f"Foto de arquivo do clube usada em outra matéria do TSP ({cred})", "arquivo": True}
    return None


def cmd_adicionar(a):
    it = json.loads(Path(a[0]).read_text(encoding="utf-8"))
    if it.get("tipo") == "versao":
        return adicionar_versao(it)
    erros = []
    posjogo = it.get("tipo") == "posjogo"
    video = it.get("tipo") == "video"
    if posjogo and not it.get("pedido"):
        raise SystemExit("ERRO: 13/12/2026 (Thiago): pós-jogo dos clubes paulistas é do REDATOR (quadro de pós-jogos no painel). "
                         "A Máquina só escreve se o Thiago ou o Vinicius pedirem (\"pedido\": true).")
    direto = e_direto(it)
    if not direto and not it.get("atualiza"):
        est, origem = estoque_site()
        if est >= ESTOQUE_MAX:
            raise SystemExit(f"ERRO: estoque cheio: {est} matérias da Máquina esperando redator ({origem}); o máximo é {ESTOQUE_MAX}. Não escreva mais até baixar.")
        nt, ini_t = turno_atual()
        if nt >= TURNO_MAX:
            raise SystemExit(f"ERRO: o turno de {ini_t:%Hh} já tem {nt} matérias novas (máximo {TURNO_MAX} por turno de 4h). Espere o próximo turno.")
    dd = it.get("desdobramento") or {}
    if dd:
        # 13/12/2026 (Thiago): 4 desdobramentos por vídeo de coletiva/entrevista (ferramentas/coletivas.py)
        if it.get("tipo") != "coletiva":
            erros.append("desdobramento: tipo 'coletiva'")
        if not (RAIZ / "maquina" / "transcricoes" / f"{dd.get('video', '')}.txt").exists():
            erros.append("desdobramento: falta a transcrição em maquina/transcricoes/<ID>.txt (`coletivas.py transcricao ID`)")
        try:
            ag = datetime.datetime.strptime(dd.get("agendar_em", ""), "%Y-%m-%d %H:%M").replace(tzinfo=BR)
            if ag < agora() + datetime.timedelta(hours=2):
                erros.append("desdobramento: agendar_em precisa estar pelo menos 2h no futuro (use `coletivas.py plano`)")
            it["publish_at"] = dd["agendar_em"]
        except ValueError:
            erros.append("desdobramento: agendar_em = 'AAAA-MM-DD HH:MM' (use `coletivas.py plano`)")
        if f"i.ytimg.com/vi/{dd.get('video', '')}/" not in str((it.get("foto") or {}).get("url", "")):
            erros.append("desdobramento: foto = print do próprio vídeo (i.ytimg.com/vi/ID/maxres1.jpg, maxres2, maxres3 ou sddefault)")
        if not any(f"youtube.com/watch?v={dd.get('video', '')}" in json.dumps(b) for b in it.get("corpo", [])):
            erros.append("desdobramento: o vídeo entra no meio do texto ({\"p\": \"https://www.youtube.com/watch?v=ID\"})")
    if posjogo:
        c, erro_pj = checar_posjogo(it)
        erros += erro_pj
    elif it.get("agenda_mundo"):
        # 01/12/2026 (Thiago): matéria "AGENDA DE JOGOS PELO MUNDO - <DIA> - <DD MMM AAAA>", publicada à 0h04
        c = {"slug": "mundo", "nome": "Jogos pelo mundo", "grupo": "internacional"}
        if not it.get("titulo", "").startswith("AGENDA DE JOGOS PELO MUNDO"):
            erros.append("título: 'AGENDA DE JOGOS PELO MUNDO - <DIA> - <DD MMM AAAA>' (use `pelo_mundo.py agenda-materia`)")
        if any(i.get("agenda_mundo") == it["agenda_mundo"] for i in historico()["itens"]):
            erros.append(f"já existe a agenda de {it['agenda_mundo']}")
        it["campeonatos"] = sorted(set((it.get("campeonatos") or []) + ["futebol-internacional"]))
    elif it.get("noticia_mundo"):
        # 08/12/2026 (Thiago): notícia de clube das ligas internacionais (sem jogo), com cota por liga (cotas-mundo)
        c = {"slug": "mundo", "nome": "Futebol internacional", "grupo": "internacional"}
        if it["noticia_mundo"] not in MUNDO_COTA:
            erros.append("noticia_mundo: use o slug da liga (" + ", ".join(MUNDO_COTA) + ")")
        it["campeonatos"] = sorted(set((it.get("campeonatos") or []) + [it["noticia_mundo"], "futebol-internacional"]))
    elif it.get("jogo_mundo"):
        # 01/12/2026 (Thiago): pré e pós-jogo dos 10 a 20 jogos do dia em destaque na página Futebol internacional
        c, erro_jm = checar_jogo_mundo(it)
        erros += erro_jm
    elif it.get("pedido") and not any(x["slug"] == it.get("clube") for x in clubes()["clubes"]):
        # Pedido do Thiago sobre clube fora da lista da Máquina (ex.: Palmeiras): vale com o endereço do clube no site
        slug = it.get("clube", "")
        c = {"slug": slug, "nome": it.get("clube_nome") or slug.replace("-", " ").title(), "grupo": ""}
    else:
        c = achar_clube(it.get("clube", ""))
    for k in ("titulo", "subtitulo", "corpo", "resumo", "faq", "meta_title", "meta_desc", "foco", "tags", "fontes", "tipo"):
        if not it.get(k):
            erros.append(f"falta '{k}'")
    if it.get("tipo") not in ("noticia", "historia", "coletiva", "posjogo", "video"):
        erros.append("tipo: noticia, historia, coletiva, posjogo ou video")
    if video:
        v = it.get("video") or {}
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(v.get("id", ""))) or not v.get("canal"):
            erros.append("video: {id: 'ID de 11 letras do YouTube', canal: 'nome do canal oficial'}")
        elif any(i.get("video") == v["id"] for i in historico()["itens"]):
            erros.append("este vídeo já tem matéria")
        elif not any(v["id"] in f.get("url", "") for f in it.get("fontes", [])):
            erros.append("a 1ª fonte é o próprio vídeo (https://www.youtube.com/watch?v=ID)")
        if "youtube" not in json.dumps(it.get("foto") or {}).lower() and "ytimg" not in json.dumps(it.get("foto") or {}):
            erros.append("foto de vídeo: print do próprio vídeo (miniatura i.ytimg.com/vi/ID/sddefault.jpg), crédito 'Foto: Divulgação/Clube (vídeo oficial)'")
        # 10/12/2026: vídeo novo não tem maxresdefault (o YouTube devolve um quadro cinza); use sddefault
        if "maxresdefault" in json.dumps(it.get("foto") or {}):
            erros.append("foto de vídeo: use sddefault.jpg (maxresdefault sai cinza em vídeo novo)")
    if it.get("coletiva_divisao"):
        # 10/12/2026 (Thiago): 4 coletivas/entrevistas em vídeo por divisão por dia, citando o canal
        if it["coletiva_divisao"] not in ("A1", "A2", "A3", "A4", "feminino"):
            erros.append("coletiva_divisao: A1, A2, A3, A4 ou feminino")
        if not video:
            erros.append("coletiva da cota de vídeo: tipo 'video' com o campo video {id, canal}")
        elif (it.get("video") or {}).get("canal", "").lower() not in norm(" ".join(str(list(b.values())[0]) for b in it.get("corpo", []) if isinstance(b, dict) and b)) \
                and (it.get("video") or {}).get("canal", "") not in " ".join(str(list(b.values())[0]) for b in it.get("corpo", []) if isinstance(b, dict) and b):
            erros.append("cite o canal do vídeo no texto (ex.: 'no canal oficial do clube no YouTube, a TV Galo')")
    if len(it.get("titulo", "")) > 100 or len(it.get("meta_title", "")) > 65 or len(it.get("meta_desc", "")) > 160:
        erros.append("titulo (100), meta_title (65) ou meta_desc (160) longos demais")
    if not posjogo and not it.get("jogo_mundo") and not it.get("agenda_mundo") and c["nome"].split()[0].lower() not in norm(it.get("titulo", "")) and norm(c["nome"]).split()[0] not in norm(it.get("titulo", "")):
        erros.append("o nome do clube precisa estar no título")
    corpo = it.get("corpo", [])
    # 21/11/2026: Chefe de Redação (subagente que não escreveu o texto) confere cada fato antes de publicar
    rv = it.get("revisao") or {}
    if True:
        if rv.get("veredito") != "aprovado" or len(rv.get("conferidos") or []) < 3:
            erros.append("falta a revisão do Chefe de Redação: campo 'revisao' com veredito 'aprovado' e pelo menos 3 fatos conferidos (diretrizes/chefe-de-redacao.md)")
    texto_todo = " ".join([it.get("titulo", ""), it.get("subtitulo", ""), " ".join(str(x) for x in (it.get("resumo") or []))] + [str(list(b.values())[0]) if isinstance(b, dict) and b else "" for b in corpo])
    # 24/11/2026 (Thiago): base feminina não é mais coberta (o bloco saiu da home)
    # 29/11/2026 (Thiago): base feminina NUNCA se mistura com o feminino profissional. Copinha Feminina, Sub-20, Sub-17...
    # do feminino vão para "Categorias de base": título com "Copinha Feminina" ou "Sub-XX", e conta na cota da base.
    if re.search(r"copinha feminina|\bsub[- ]?(11|13|14|15|17|20)\b|categorias? de base", texto_todo, re.I) and (
            re.search(r"feminin|bragantinas|sereias|brabas|meninas", texto_todo, re.I) or str(it.get("clube", "")).endswith("-feminino")) \
            and not re.search(r"copinha feminina|\bsub[- ]?\d{2}\b", it.get("titulo", ""), re.I):
        erros.append("base feminina (Copinha Feminina, Sub-20, Sub-17...): ponha 'Copinha Feminina' ou 'Sub-20' no TÍTULO para a matéria ir para "
                     "Categorias de base e nunca para o bloco do feminino profissional (regra do Thiago, 29/11/2026)")
    # 28/12/2026 (Thiago): "não cobrimos basquete; deixa fora basquete e outros esportes". O TSP é só futebol de campo
    # (masculino, feminino e base). Basquete (NBB, LNB), vôlei (Superliga), futsal, handebol etc. são recusados.
    _outro = re.search(r"\b(basquete|basketball|nbb|lnb|nba|wnba|v[oô]lei|voleibol|futsal|liga nacional de futsal|handebol|hand?ball|"
                       r"beach soccer|futebol de areia|futebol americano|f[oó]rmula ?1|\bf1\b|t[eê]nis de mesa|nata[cç][aã]o|atletismo|"
                       r"\bmma\b|\bufc\b|boxe|e-?sports?|skate|surfe|j[uú]d[oô]|gin[aá]stica)\b", " ".join([it.get("titulo", ""), it.get("subtitulo", ""), texto_todo[:1500]]), re.I)
    if _outro:
        erros.append(f"outro esporte ('{_outro.group(0)}'): o TSP cobre só futebol (regra do Thiago, 28/12/2026). Não escreva esta pauta")
    if re.search(r"\bbezinha\b", texto_todo, re.I):
        erros.append("não use o apelido 'Bezinha': escreva 'Segunda Divisão' (5º nível, Sub-23). A Série A4 é outra divisão")
    for num in re.findall(r"\b(\d+) d[oa]s (\d+)\b", it.get("titulo", "")):
        if " ".join(num) and f"{num[0]} dos {num[1]}" not in texto_todo.replace(it.get("titulo", ""), "", 1) and f"{num[0]} das {num[1]}" not in texto_todo.replace(it.get("titulo", ""), "", 1):
            erros.append(f"o título promete '{num[0]} de {num[1]}': repita e detalhe no texto")
    if re.search(r"veja a lista|veja quem|quem são", it.get("titulo", ""), re.I) and sum(1 for b in corpo if b.get("p")) < 3:
        erros.append("o título promete uma lista: ela precisa estar completa no corpo")
    if sum(1 for b in corpo if b.get("p")) < (4 if video else 5):
        erros.append("corpo precisa de pelo menos 5 parágrafos (vídeo: 4)")
    erros += checar_citacoes(corpo)
    if not any(b.get("h2") for b in corpo):
        erros.append("corpo precisa de 1 a 3 intertítulos (h2) em forma de pergunta")
    for b in corpo:
        if not (isinstance(b, dict) and len(b) == 1 and (list(b)[0] in ("p", "h2", "h3", "citacao", "tabela") or (list(b)[0] == "link" and str(b["link"].get("url", "")).startswith("https://tudosobrepaulista.com.br/")))):
            erros.append(f"bloco mal formado {b!r}")
    if not (3 <= len(it.get("faq", [])) <= 5):
        erros.append("faq: 3 a 5 perguntas")
    fontes = it.get("fontes", [])
    if it.get("tipo") in ("noticia", "posjogo") and len({f.get("url") for f in fontes}) < 2:
        # 30/11/2026 (Thiago): sem 2ª fonte, 1 de veículo confiável ou do site/rede oficial do clube basta
        sys.path.insert(0, str(RAIZ / "ferramentas"))
        from tsp import fontes_ok as _fok  # noqa: E402
        if not _fok([f.get("url", "") for f in fontes], bool(it.get("fonte_oficial"))):
            erros.append("notícia precisa de 2 fontes independentes, ou 1 de veículo confiável (lista do CLAUDE.md) "
                         "ou do site/rede oficial do clube (marque \"fonte_oficial\": true)")
    if it.get("tipo") in ("historia", "coletiva", "video") and len(fontes) < 1:
        erros.append("precisa de fonte")
    for f in fontes:
        if not str(f.get("url", "")).startswith("https://") or FONTE_PROIBIDA.search(f.get("url", "")):
            erros.append(f"fonte inválida/proibida: {f}")
        elif len(re.sub(r"^https://[^/]+/?", "", f["url"]).strip("/")) < 3:
            erros.append(f"fonte precisa ser o link da matéria/post exato, não a página inicial: {f['url']}")
        if not f.get("nome"):
            erros.append(f"fonte sem nome do veículo: {f.get('url')}")
    foto = it.get("foto") or {}
    pend = str(it.get("foto_pendente") or "").strip()
    # 24/11/2026 (Thiago: a máquina não pode ficar parada esperando foto): sem foto conferida, foto de arquivo do clube
    if pend and not foto and not it.get("so_rascunho") and not it.get("efemeride"):
        # 08/12/2026 (Thiago: "subir tudo e trocar fotos no site"): sem foto nova, a matéria SOBE com foto provisória
        # autorizada do clube, nesta ordem: arquivo inédito → arquivo já usado (repete) → banco de imagens (escudo/estádio).
        # Fica em maquina/fotos_a_trocar.json para a redação trocar no site.
        fa = foto_de_arquivo(it.get("clube", ""), titulo=it.get("titulo", "")) or \
            foto_de_arquivo(it.get("clube", ""), titulo=it.get("titulo", ""), repetir=True, marcar=False) or \
            foto_do_banco(it.get("clube", ""))
        if fa:
            it["foto_provisoria"] = True
            fa["mostra"] = f"Foto de arquivo do {c.get('nome', '')}, usada em outra matéria do TSP ({fa['credito']})"
            it["foto"] = foto = fa
            it["foto_pendente_original"] = pend
            it.pop("foto_pendente", None)
            pend = ""
    if foto and pend:
        erros.append("use 'foto' OU 'foto_pendente', não os dois")
    if pend and len(pend) < 40:
        erros.append("foto_pendente: diga ao redator que foto falta e onde procurar (links e crédito sugerido), pelo menos 40 letras")
    if not posjogo and not foto and not pend:
        erros.append("foto obrigatória (07/11/2026): ache a foto ANTES de escrever")
    if pend and not foto and not it.get("so_rascunho"):
        # 02/12/2026 (Thiago): "pauta → foto que condiz com a pauta → matéria." Desde 08/12 só chega aqui o clube SEM
        # nenhuma foto autorizada (nem arquivo, nem banco de imagens): ponha uma no banco (`banco_imagens.py`) e tente de novo.
        erros.append("pauta sem foto não vira matéria (regra de 02/12/2026): primeiro ache uma foto autorizada (regra 25) que mostre o fato da pauta; sem foto, troque de pauta")
    pedido = bool(it.get("pedido"))  # matéria pedida pelo Thiago: fora da cota e dos limites de evergreen
    intc = it.get("intencao") or {}
    if intc:
        # 12/11/2026: matéria de intenção de busca de um jogo (raio-x, escalacoes, onde-assistir): fora da cota
        if intc.get("tipo") not in INTENCOES or not intc.get("jogo"):
            erros.append("intencao = {\"jogo\": ID, \"tipo\": \"raio-x\" | \"escalacoes\" | \"onde-assistir\"}")
        elif any(i.get("intencao_jogo") == intc["jogo"] and i.get("intencao") == intc["tipo"] for i in historico()["itens"]):
            erros.append(f"já existe a matéria '{intc['tipo']}' do jogo {intc['jogo']}")
        if not it.get("publish_at"):
            erros.append("intenção de busca precisa de publish_at (horário que `intencoes` mostrou)")
        pedido = True
    if not posjogo and not video and not pedido and c.get("grupo") in COTA:
        dia_c = (it.get("publish_at") or proximo_slot())[:10]
        if cota_do_dia(dia_c)[c["grupo"]] >= COTA[c["grupo"]]:
            erros.append(f"a cota de {dia_c} para este grupo ({COTA[c['grupo']]} matérias) já está completa: escolha um clube de outro grupo")
    if foto:
        if re.search(r"\.avif(\?|$)", foto.get("url", ""), re.I):
            erros.append("foto em AVIF não entra no site (02/12/2026): use a versão JPG/PNG/WebP da mesma foto")
        if not FOTO_OK.match(foto.get("url", "")):
            erros.append("foto.url precisa ser https de site permitido")
        if not foto.get("credito") or not foto.get("fonte"):
            erros.append("foto precisa de credito e fonte (página de onde veio)")
        if AGENCIA.search(" ".join(str(foto.get(k, "")) for k in ("url", "credito", "alt", "mostra"))):
            erros.append(MSG_AGENCIA)
        card = "tudosobrepaulista.com.br/tsp-card/" in foto.get("url", "")
        # 01/01/2027 (Thiago): pré-jogo da Copinha com a montagem dos escudos feita pelo TSP (como no card do Inglês)
        if foto.get("arte_autorizada") == "Thiago Barbalho" and (it.get("intencao") or it.get("tipo") == "prejogo" or it.get("raio_x_grupo")):
            card = True
        if card and not (it.get("jogo_mundo") or it.get("noticia_mundo")):
            # 08/12/2026 (Thiago): nos jogos paulistas o card é PROVISÓRIO até entrar o print do lance da FPF ou a foto do clube
            it["foto_provisoria"] = True
            it.setdefault("foto_pendente_original", "print de lance da transmissão da FPF ou foto da assessoria do clube")
        if card:
            foto.setdefault("credito", "Arte: TSP")  # 08/12/2026 (Thiago): card do jogo no pré/pós internacional
        elif not foto.get("arquivo"):  # foto de arquivo do clube: crédito original, sem exigir que mostre o assunto exato
            erros += checar_mostra(foto, it.get("titulo", ""), c.get("nome", ""), it.get("tipo", ""))
    if PROIBIDO.search(json.dumps(it, ensure_ascii=False)):
        erros.append("conteúdo de aposta não pode")
    h = historico()["itens"]
    nt = norm(it.get("titulo", ""))
    if it.get("jogo_mundo") and any(i.get("jogo_mundo") == it["jogo_mundo"] and i.get("jm_tipo") == it.get("jm_tipo") for i in h):
        erros.append(f"este jogo do mundo já tem matéria de {'pós' if it.get('jm_tipo') == 'pos' else 'pré'}-jogo")
    for i in h:
        if c["slug"] and i["clube"] == c["slug"] and (norm(i["titulo"]) == nt or norm(i["foco"]) == norm(it.get("foco", ""))):
            erros.append(f"repetido: já existe '{i['titulo']}' (foco '{i['foco']}')")
    efem = it.get("efemeride") or {}
    if efem:
        # "Neste dia" (08/11/2026): 1 por dia, jogo de 10, 15, 20, 25... anos atrás na mesma data, de qualquer divisão
        dia_pub = (it.get("publish_at") or proximo_slot())[:10]
        try:
            dj = datetime.date.fromisoformat(str(efem.get("data", "")))
            dp = datetime.date.fromisoformat(dia_pub)
            if (dj.month, dj.day) != (dp.month, dp.day) or (dp.year - dj.year) % 5 or dp.year - dj.year < 5:
                erros.append(f"efeméride: o jogo ({dj}) precisa ser no mesmo dia e mês da publicação ({dp}), há 5, 10, 15, 20... anos")
        except ValueError:
            erros.append("efeméride: data = 'AAAA-MM-DD' do jogo histórico")
        # 02/12/2026 (Thiago): nada de "Neste dia" de derrota de clube paulista para time de fora do estado
        if efem.get("resultado") not in ("vitoria", "empate", "derrota") or not isinstance(efem.get("adversario_paulista"), bool):
            erros.append("efeméride: informe 'resultado' (vitoria, empate ou derrota, do ponto de vista do clube) e 'adversario_paulista' (true/false)")
        elif efem["resultado"] == "derrota" and not efem["adversario_paulista"]:
            erros.append("efeméride: derrota de clube paulista para time de fora não vira matéria (regra de 02/12/2026); escolha outro jogo")
        if it.get("tipo") != "historia" or len(fontes) < 1:
            erros.append("efeméride: tipo 'historia' com pelo menos 1 fonte (jornal da época, site oficial, FPF, Wikipédia)")
        if any(i.get("efemeride") and i["publish_at"][:10] == dia_pub for i in historico()["itens"]):
            erros.append(f"já há matéria 'Neste dia' para {dia_pub}")
    a23 = c["slug"] in BLOCOS["A2"] + BLOCOS["A3"] and c.get("grupo") == "redacao"
    if c.get("grupo") in ("nacional", "redacao") and it.get("tipo") not in ("noticia", "coletiva", "video") and not posjogo and not pedido and not efem and not (a23 and it.get("tipo") == "historia"):
        erros.append("clube da redação (Séries A/B, A1 a A3): só notícia ou coletiva atualizada (nada de evergreen)")
    if c.get("grupo") in ("nacional", "redacao") and not it.get("publish_at"):
        it["publish_at"] = (agora() + datetime.timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M")
    if it.get("tipo") == "historia" and not pedido and not efem:
        dia = (it.get("publish_at") or proximo_slot())[:10]
        hist_dia = [i for i in h if i.get("tipo") == "historia" and not i.get("pedido") and i["publish_at"][:10] == dia]
        sd_dia = [i for i in hist_dia if grupo_de(i["clube"]) == "sem_divisao"]
        # Evergreen (08/11/2026, fora de temporada A4 e sem divisão quase não têm notícia): até 4 de sem divisão + 4 da A4 + 2 do feminino por dia
        lim_g = {"sem_divisao": 8, "a4": 4, "feminino": 2}.get(c.get("grupo"), 0)  # 24/11/2026: sem divisão 6 a 8 por dia (pautas_evergreen)
        do_grupo = [i for i in hist_dia if grupo_de(i["clube"]) == c.get("grupo")]
        for bl in ("A2", "A3"):  # 12/11/2026: A2 e A3 sem notícia → até 2 histórias por bloco por dia
            if c["slug"] in BLOCOS[bl]:
                lim_g = 2
                do_grupo = [i for i in hist_dia if i["clube"] in BLOCOS[bl]]
        if len(do_grupo) >= lim_g:
            erros.append(f"já há {len(do_grupo)} matérias evergreen deste grupo para {dia} (máximo 4 sem divisão, 4 A4, 2 feminino): "
                         "use `sem-pauta CLUBE --motivo ... --sugestao ...` pedindo uma pauta à redação e passe ao próximo clube")
        dias_int = 6 if c.get("grupo") == "sem_divisao" else 14
        lim = (agora() - datetime.timedelta(days=dias_int)).strftime("%Y-%m-%d")
        if any(i["clube"] == c["slug"] and i.get("tipo") == "historia" and not i.get("pedido") and i["publish_at"] >= lim for i in h):
            erros.append(f"este clube já teve matéria histórica nos últimos {dias_int} dias: peça uma pauta com `sem-pauta` em vez de outra história")
        if c.get("grupo") == "sem_divisao" and it.get("pauta_evergreen"):
            pe = {x["id"]: x for x in ler_pautas_ev()["pautas"]}
            if it["pauta_evergreen"] not in pe:
                erros.append("pauta_evergreen desconhecida: use o id que `maquina.py evergreen` mostra")
            elif pe[it["pauta_evergreen"]].get("feito"):
                erros.append("esta pauta evergreen já foi feita: pegue outra em `maquina.py evergreen`")
    if video:
        slot = (agora() + datetime.timedelta(minutes=3)).strftime("%Y-%m-%d %H:%M")
    elif posjogo:
        slot = agora().strftime("%Y-%m-%d %H:%M")
        # 04/12/2026: "substitui": id da matéria antiga deste jogo que foi para a lixeira (troca de versão, sem duplicar)
        if any(i.get("jogo") == it["jogo"] and i.get("id") != it.get("substitui") for i in h):
            erros.append("este jogo já tem matéria pós-jogo (se for troca de versão, mande a antiga para a lixeira e use \"substitui\": ID)")
        elif it.get("substitui") and not any((M / "fila").glob(f"*-lixeira-{it['substitui']}.json")):
                erros.append("\"substitui\": rode antes `maquina.py lixeira ID` da matéria antiga")
    else:
        slot = it.get("publish_at") or proximo_slot()
        if slot in {i["publish_at"] for i in h if i.get("tipo") != "posjogo"}:
            erros.append(f"horário {slot} já ocupado; use `proximo`")
    # 03/12/2026: Manual de Compliance (diretrizes/compliance.md). Falha fechada; tema sensível = rascunho para o Thiago.
    sys.path.insert(0, str(RAIZ / "ferramentas"))
    import compliance as _comp  # noqa: E402
    erros_c, reg_c = _comp.avaliar(it, texto_todo, foto, fontes, extra_ok=not any("fonte" in e for e in erros))
    erros += erros_c
    # 06/12/2026 (Thiago): "atualiza": ID da matéria já publicada (ex.: pré-jogo ao vivo da final). Mesmo endereço, texto novo,
    # mesma revisão do Chefe e mesmo check de compliance; tema sensível não atualiza (vira erro: mande nova matéria para o Thiago).
    if it.get("atualiza"):
        alvo = it["atualiza"]
        ha = next((i for i in h if i.get("id") == alvo), {})
        if not (ha.get("intencao") or ha.get("jm_tipo") == "pre" or ha.get("tipo") == "prejogo"):
            raise SystemExit("ERRO: regra 31 (13/12/2026): a Máquina só melhora matéria publicada de PRÉ-JOGO (página pilar). Para o resto, mande matéria nova (rascunho) ou peça ao redator.")
        if not any(i.get("id") == alvo for i in h):
            erros.append(f"atualiza: {alvo} não está no histórico da Máquina")
        erros = [e for e in erros if "já ocupado" not in e and "já existe" not in e.lower() and "já teve" not in e]
        if not erros and reg_c["decisao"] == "REVISAO_HUMANA":
            erros.append("atualização com tema sensível: não atualiza sozinha (o Thiago precisa ver)")
        if "--teste" not in a and not erros:
            it["compliance"] = reg_c
            it["tipo_fila"] = "atualiza_texto"
            it["alvo"] = alvo
            carimbo = agora().strftime("%Y%m%d-%H%M%S")
            it["id"] = f"{alvo}-u{carimbo}"
            FILA.mkdir(parents=True, exist_ok=True)
            z = base64.b64encode(gzip.compress(json.dumps(it, ensure_ascii=False).encode("utf-8"))).decode()
            nome = f"{carimbo}-atualiza-{alvo}.json"
            gravar(FILA / nome, {"v": 1, "id": it["id"], "publish_at": agora().strftime("%Y-%m-%d %H:%M"), "z": z})
            escrever_indice()
            print(f"OK: atualização de {alvo} na fila ({nome}). Agora: commit + push e `maquina.py avisar-site`.")
            return
    if "--teste" in a:
        print(json.dumps({"decisao": "BLOQUEADO" if erros else reg_c["decisao"], "erros": erros, "motivos_revisao": reg_c["motivos_revisao"],
                          "checks": {c_["id"]: c_["ok"] for c_ in reg_c["checks"]}}, ensure_ascii=False))
        return
    if erros:
        raise SystemExit("ERRO:\n" + "\n".join(erros))
    it["compliance"] = reg_c
    if direto and reg_c["decisao"] != "REVISAO_HUMANA":
        it["publicar_direto"] = True  # plugin 1.9.9: coletiva/vídeo e pré-jogo vão ao ar sem esperar redator
    if reg_c["decisao"] == "REVISAO_HUMANA":
        it["revisao_humana"] = reg_c["motivos_revisao"]
        # Plugin até 1.9.3 não conhece revisao_humana: sem 'foto' ele já deixa em rascunho. O 1.9.4 devolve a foto (foto_analise).
        if it.get("foto"):
            it["foto_analise"] = it.pop("foto")
        it["foto_pendente"] = "⚖️ ANÁLISE HUMANA (só o Thiago publica): " + "; ".join(reg_c["motivos_revisao"])[:500]
    it["publish_at"] = slot
    it["fase"] = clubes().get("fase", 1)
    it["id"] = "m" + hashlib.md5((c["slug"] + it["titulo"]).encode()).hexdigest()[:12]
    FILA.mkdir(parents=True, exist_ok=True)
    z = base64.b64encode(gzip.compress(json.dumps(it, ensure_ascii=False).encode("utf-8"))).decode()
    nome = f"{slot.replace('-', '').replace(' ', '-').replace(':', '')}-{c['slug']}{'-v' + it['video']['id'] if video else ''}.json"
    gravar(FILA / nome, {"v": 1, "id": it["id"], "publish_at": slot, "z": z})
    escrever_indice()
    d = historico()
    d["itens"].append({"id": it["id"], "clube": c["slug"], "titulo": it["titulo"], "foco": it["foco"], "tipo": it["tipo"], "publish_at": slot, "foto": bool(foto) or bool(it.get("foto_do_jogo")), "rascunho": None if it.get("publicar_direto") else True, "direto": True if it.get("publicar_direto") else None, "criado": agora().strftime("%Y-%m-%d %H:%M"), "jogo": it.get("jogo"), "pedido": pedido or None, "video": (it.get("video") or {}).get("id"), "efemeride": (it.get("efemeride") or {}).get("data"), "intencao": (it.get("intencao") or {}).get("tipo"), "intencao_jogo": (it.get("intencao") or {}).get("jogo"), "jogo_mundo": it.get("jogo_mundo"), "jm_tipo": it.get("jm_tipo"), "agenda_mundo": it.get("agenda_mundo"), "revisao_humana": True if it.get("revisao_humana") else None, "desdobramento": (it.get("desdobramento") or {}).get("video")})
    d["itens"] = d["itens"][-2000:]
    gravar(M / "historico.json", d)
    if it.get("pauta_evergreen"):
        marcar_pauta_ev(it["pauta_evergreen"], str(slot))
    if it.get("revisao_humana"):
        print("⚖️  ANÁLISE HUMANA: vai como RASCUNHO e só o Thiago publica. Motivos: " + "; ".join(it["revisao_humana"]))
    if it.get("foto_provisoria"):
        it.setdefault("publish_at", slot)
        anotar_foto_a_trocar(it)
        print("   foto PROVISÓRIA do clube (arquivo/banco): anotada em maquina/fotos_a_trocar.json para a redação trocar no site")
    print(f"OK: {nome} na fila ({slot} = horário sugerido). " + ("PUBLICA DIRETO (exceção: coletiva/vídeo ou pré-jogo)." if it.get("publicar_direto") else f"Vai como RASCUNHO (regra 31): um redator valida o texto, analisa/põe a foto e publica ({'foto sugerida na Biblioteca de Mídia' if foto else 'sem foto sugerida'})."))
    if posjogo:
        print("Agora: commit + push e depois `python3 ferramentas/maquina.py avisar-site` (publica em ~1 minuto).")


def checar_jogo_mundo(it):
    """Jogo do mundo (dados/jogos_mundo.json): jogo_mundo = "AAAA-MM-DD|slug-casa|slug-fora", jm_tipo = "pre" ou "pos".
    Pré: publica até o início do jogo. Pós: só depois do jogo (início + 2h, com placar no título)."""
    erros = []
    ch = str(it.get("jogo_mundo", ""))
    p = ch.split("|")
    if len(p) != 3:
        return {"slug": "", "nome": "", "grupo": "internacional"}, ["jogo_mundo = 'AAAA-MM-DD|slug-casa|slug-fora' (veja `pelo_mundo.py destaques`)"]
    jm = ler(RAIZ / "dados" / "jogos_mundo.json", {})
    sys.path.insert(0, str(RAIZ / "ferramentas"))
    from pelo_mundo import slug  # noqa: E402  (mesmo endereço das páginas /clube-mundo/)
    jogo = None
    for g in jm.get("dias", {}).get(p[0], []):
        if slug(g["casa"]) == p[1] and slug(g["fora"]) == p[2]:
            jogo = g
    if not jogo:
        return {"slug": "", "nome": "", "grupo": "internacional"}, [f"jogo {ch} não está em dados/jogos_mundo.json"]
    c = {"slug": "mundo", "nome": f"{jogo['casa']} {jogo['fora']}", "grupo": "internacional"}
    tipo = it.get("jm_tipo")
    if tipo not in ("pre", "pos"):
        erros.append("jm_tipo: 'pre' ou 'pos'")
    tn = norm(it.get("titulo", ""))
    if norm(jogo["casa"]).split()[0] not in tn and norm(jogo["fora"]).split()[0] not in tn:
        erros.append("o título precisa citar os times do jogo")
    ini = datetime.datetime.fromisoformat(f"{p[0]} {jogo.get('hora') or '00:00'}")
    pub = it.get("publish_at") or agora().strftime("%Y-%m-%d %H:%M")
    if tipo == "pre" and pub > ini.strftime("%Y-%m-%d %H:%M"):
        erros.append(f"pré-jogo precisa sair antes do início ({ini:%d/%m %H:%M})")
    if tipo == "pos":
        if agora().replace(tzinfo=None) < ini + datetime.timedelta(hours=2):
            erros.append("pós-jogo só depois do fim do jogo")
        if not re.search(r"\d+ ?(x|a) ?\d+", it.get("titulo", "") + " " + it.get("subtitulo", "")):
            erros.append("pós-jogo: placar no título ou no subtítulo (ex.: 2 a 1)")
        it["publish_at"] = (agora() + datetime.timedelta(minutes=2)).strftime("%Y-%m-%d %H:%M")
    liga = jogo.get("liga") or ""
    it["campeonatos"] = sorted({x for x in (it.get("campeonatos") or []) + [liga, "futebol-internacional"] if x})
    return c, erros


def escrever_indice():
    # 31/12/2026: antes eram os 60 últimos pelo nome; rascunhos agendados para 2027 empurravam as matérias de hoje para fora do índice
    corte = (agora() - datetime.timedelta(days=3)).strftime("%Y%m%d")
    arqs = sorted(f.name for f in FILA.glob("*.json") if f.name != "indice.json" and f.name[:8] >= corte)[-400:]
    gravar(FILA / "indice.json", {"gerado": agora().isoformat(timespec="minutes"), "arquivos": arqs})


def base_jogos():
    sys.path.insert(0, str(RAIZ / "ferramentas"))
    import tsp  # noqa: E402
    return tsp


def checar_posjogo(it):
    """Confere o pós-jogo contra a base: jogo encerrado, placar no título/subtítulo, times certos."""
    tsp = base_jogos()
    erros = []
    try:
        comp, _d, j = tsp.achar(it.get("jogo", 0))
    except SystemExit as e:
        return {"slug": "", "nome": ""}, [str(e)]
    tm = tsp.times()
    casa, fora = tm.get(j["casa"], {}), tm.get(j["fora"], {})
    if j["status"] != "encerrado" or j["gols_casa"] is None:
        erros.append("o jogo ainda não está encerrado na base: registre o resultado com `tsp.py resultado` (2 fontes) antes")
    else:
        alvo = norm(it.get("titulo", "") + " " + it.get("subtitulo", ""))
        gc, gf = j["gols_casa"], j["gols_fora"]
        if not any(x in alvo for x in (f"{gc} a {gf}", f"{gf} a {gc}", f"{gc}x{gf}", f"{gc} x {gf}")):
            erros.append(f"o placar {gc}x{gf} precisa aparecer no título ou subtítulo (ex.: '{gc} a {gf}')")
    # Botafogo do Rio sempre identificado, para o leitor paulista não confundir com o Botafogo-SP
    if "botafogo" in (j["casa"], j["fora"]):
        tt = norm(it.get("titulo", ""))
        if "botafogo" in tt and not any(x in tt for x in ("botafogo rj", "botafogorj", "botafogo do rio", "alvinegro carioca")):
            erros.append("Botafogo do Rio: escreva 'Botafogo-RJ' no título (o leitor do TSP pensa no Botafogo-SP)")
    slug = it.get("clube") or casa.get("slug_tsp") or fora.get("slug_tsp") or ""
    it["clube"] = slug
    it["clubes"] = list(dict.fromkeys([x for x in (casa.get("slug_tsp"), fora.get("slug_tsp"), it.get("clube")) if x]))
    if str(comp).startswith("fem_") and it.get("clube") and it["clube"].endswith("-feminino"):
        it["clubes"] = [it["clube"]]  # feminino: só a página/bloco do time feminino, não o masculino
    it["competicao"] = comp
    return {"slug": slug or f"jogo-{j['id']}", "nome": casa.get("nome", "")}, erros


def cmd_posjogo_pendentes(_a):
    tsp = base_jogos()
    tm = tsp.times()
    feitos = {i.get("jogo") for i in historico()["itens"] if i.get("tipo") == "posjogo"}
    t = agora()
    out = []
    for comp, j in tsp.todos_os_jogos():
        ini = datetime.datetime.fromisoformat(j["data"])
        fim = ini + datetime.timedelta(minutes=110)
        if fim <= t <= ini + datetime.timedelta(hours=30) and j["id"] not in feitos and j["status"] not in ("adiado", "cancelado"):
            out.append((ini, comp, j))
    if not out:
        print("nenhum")
        return
    for ini, comp, j in sorted(out, key=lambda x: x[0]):
        c, f = tm.get(j["casa"], {}).get("nome", j["casa"]), tm.get(j["fora"], {}).get("nome", j["fora"])
        pl = f"{j['gols_casa']}x{j['gols_fora']}" if j["gols_casa"] is not None else "SEM RESULTADO"
        print(f"- jogo {j['id']} | {comp} rodada {j['rodada'] or j['fase']} | {ini:%d/%m %H:%M} | {c} {pl} {f} | {j['status']} | {j['estadio']}")


def cmd_avisar_site(_a):
    try:
        req = urllib.request.Request("https://tudosobrepaulista.com.br/wp-json/tsp/v1/maquina-ler?x=" + str(int(agora().timestamp())), headers={"User-Agent": "TSP-Maquina/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            print("site:", r.read().decode()[:300])
    except urllib.error.HTTPError as e:
        print("site respondeu", e.code, "(o site lê a fila sozinho em até 15 min)")
    except Exception as e:  # noqa: BLE001
        print("não consegui avisar o site:", e, "(o site lê a fila sozinho em até 15 min)")


UA_YT = {"User-Agent": "Mozilla/5.0 (TSP-Maquina)"}
ENTREVISTA = re.compile(r"coletiva|entrevista|\bfala\b|falou|pronunciamento|apresentac|zona mista|exclusiv|bate-papo|papo com|conversa|declarac|apos (a )?(vitoria|derrota|empate|jogo)|pos-jogo|pre-jogo")
NAO_ENTREVISTA = re.compile(r"ao vivo com imagens|narracao|jogo completo|melhores momentos|\bgols\b|torcedor|torcida|#shorts|sorteio|promoc|loja|camisa nova|unboxing")


def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA_YT), timeout=30) as r:
        return r.read().decode("utf-8", "replace"), r.geturl()


def cmd_youtube_canal(a):
    """youtube-canal SLUG URL_DO_CANAL  (ex.: https://www.youtube.com/@saopaulofc). Grava o canal oficial do clube."""
    slug, url = a[0], a[1]
    html_, final = _get(url)
    m = re.search(r'https://www\.youtube\.com/channel/(UC[A-Za-z0-9_-]{22})', html_) or re.search(r'"channelId":"(UC[A-Za-z0-9_-]{22})"', html_)
    if not m:
        raise SystemExit("não achei o ID do canal nessa página")
    cid = m.group(1)
    feed, _ = _get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}")
    nome = html.unescape(re.search(r"<title>(.*?)</title>", feed).group(1))
    datas = re.findall(r"<entry>.*?<published>(.*?)</published>", feed, re.S)
    if not datas or datas[0][:10] < (agora() - datetime.timedelta(days=60)).strftime("%Y-%m-%d"):
        raise SystemExit(f"canal '{nome}' parado (último vídeo: {datas[0][:10] if datas else 'nenhum'}): não é o canal oficial ativo; procure o link do YouTube no site oficial do clube")
    d = clubes()
    for k in d["clubes"]:
        if k["slug"] == slug:
            k["youtube"] = {"id": cid, "nome": nome, "url": final}
            gravar(M / "clubes.json", d)
            print(f"OK: {slug} → {nome} ({cid}). Confira se é o canal OFICIAL do clube.")
            return
    raise SystemExit(f"clube {slug} não está em maquina/clubes.json")


def cmd_videos(a):
    """videos [--horas 36]: vídeos novos dos canais oficiais (sem matéria ainda), do mais antigo para o mais novo."""
    horas = int(opc(a, "--horas", "36"))
    lim = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=horas)
    feitos = {i.get("video") for i in historico()["itens"] if i.get("video")}
    achados, sem = [], []
    for k in clubes()["clubes"]:
        yt = k.get("youtube")
        if not yt:
            sem.append(k["slug"])
            continue
        try:
            feed, _ = _get(f"https://www.youtube.com/feeds/videos.xml?channel_id={yt['id']}")
        except Exception as e:  # noqa: BLE001
            print(f"! {k['slug']}: feed falhou ({e})")
            continue
        for ent in re.findall(r"<entry>(.*?)</entry>", feed, re.S):
            vid = re.search(r"<yt:videoId>(.*?)</yt:videoId>", ent).group(1)
            pub = datetime.datetime.fromisoformat(re.search(r"<published>(.*?)</published>", ent).group(1))
            link = re.search(r'<link rel="alternate" href="([^"]+)"', ent).group(1)
            if pub < lim or vid in feitos or "/shorts/" in link:
                continue
            tit = html.unescape(re.search(r"<title>(.*?)</title>", ent).group(1))
            # Só entrevista/coletiva (regra de 08/11/2026): torcida, história, lives e gols ficam de fora
            if not ENTREVISTA.search(_sem_acento(tit)) or NAO_ENTREVISTA.search(_sem_acento(tit)):
                continue
            desc = html.unescape((re.search(r"<media:description>(.*?)</media:description>", ent, re.S) or re.search(r"()", "")).group(1))
            achados.append((pub, k["slug"], yt["nome"], vid, tit, desc))
    achados.sort()
    if not achados:
        print("nenhum")
    for pub, slug, canal, vid, tit, desc in achados:
        print("=" * 70)
        print(f"{slug} | canal: {canal} | {pub.astimezone(BR).strftime('%d/%m %H:%M')} | https://www.youtube.com/watch?v={vid}")
        print(f"  {tit}")
        if desc.strip():
            print("  descrição: " + re.sub(r"\s+", " ", desc)[:600])
    print("(Só entrevistas e coletivas aparecem aqui. Feminino: use o clube '<clube>-feminino'. Base: 'Sub-20', 'Sub-17'... no título.)")
    print(f"\n{len(achados)} vídeo(s) novos. Clubes sem canal cadastrado ({len(sem)}): {', '.join(sem[:60])}")


GRANDES = ("palmeiras", "corinthians", "saopaulo", "santos")


# 08/12/2026 (Thiago): com os nacionais parados, crescer com as ligas internacionais. Notícias dos principais clubes por
# dia, em cada liga, além do pré e pós-jogo dos jogos desses clubes (diretrizes/jogos-mundo-materias.md, "Ligas internacionais").
MUNDO_COTA = {
    "campeonato-ingles": 4, "campeonato-espanhol": 4, "campeonato-italiano": 4, "campeonato-alemao": 4,
    "campeonato-frances": 4, "campeonato-portugues": 4, "campeonato-holandes": 2, "campeonato-argentino": 4,
    "campeonato-uruguaio": 2, "campeonato-chileno": 2, "campeonato-colombiano": 2, "campeonato-paraguaio": 2,
    "campeonato-equatoriano": 2, "campeonato-peruano": 2,
}


def cmd_cotas_mundo(a):
    """cotas-mundo: notícias de clube (noticia_mundo) e pré/pós (jogo_mundo) da Máquina hoje, por liga, contra a meta."""
    t_ = agora()
    dia = t_.strftime("%Y-%m-%d")
    frac = 1.0 if t_.hour >= 21 else max(0.0, min(1.0, (t_.hour + t_.minute / 60 - 6) / 14))
    itens = [i for i in historico()["itens"] if i.get("publish_at", "")[:10] == dia and i.get("tipo") != "versao"]
    falta = []
    for liga, meta in MUNDO_COTA.items():
        n = sum(1 for i in itens if i.get("noticia_mundo") == liga)
        pj = sum(1 for i in itens if i.get("jogo_mundo") and liga in (i.get("campeonatos") or []))
        alvo = math.ceil(meta * frac)
        print(f"- {liga}: notícias {n}/{meta} (meta até agora {alvo}) · pré/pós {pj}")
        if n < alvo:
            falta.append((n - alvo, liga))
    if falta:
        print("→ PRÓXIMAS: " + ", ".join(l for _, l in sorted(falta)))
    else:
        print("Ligas internacionais em dia.")


def cmd_grandes(a):
    """grandes: horas desde a última matéria de cada um dos 4 grandes (qualquer autor), o mais esquecido primeiro,
    com as pautas das últimas 24h de cada um. Regra (09/11/2026): 1 matéria dos 4 grandes a cada 1h30."""
    linhas = []
    for s in GRANDES:
        try:
            h, t = ultima_materia_de([s])
        except Exception as e:  # noqa: BLE001
            h, t = 99, f"(não consegui ler o site: {e})"
        linhas.append((h, s, t))
    linhas.sort(reverse=True)
    # 07/12/2026 (Thiago): Corinthians, Santos e São Paulo têm meta de 4 matérias de CADA um por dia (o Palmeiras está no
    # especial da Intercontinental). Antes, qualquer matéria do Palmeiras deixava a rotina "em dia" e os outros ficavam para trás.
    t_ = agora()
    frac = 1.0 if t_.hour >= 21 else max(0.0, min(1.0, (t_.hour + t_.minute / 60 - 6) / 14))
    alvo = math.ceil(4 * frac)
    # 07/12 15h52: 4 matérias DA MÁQUINA de cada um dos 4 grandes por dia (16), fora as da redação humana
    dia = t_.strftime("%Y-%m-%d")
    cont = {g: sum(1 for i in historico()["itens"] if i.get("clube") == g and i.get("publish_at", "")[:10] == dia and i.get("tipo") != "versao") for g in GRANDES}
    atras = sorted([g for g in GRANDES if cont[g] < alvo], key=lambda g: (cont[g], -dict((s_, h_) for h_, s_, _ in linhas).get(g, 0)))
    print("Hoje (Máquina): " + ", ".join(f"{g} {cont[g]}/4" for g in GRANDES) + f" · meta até agora: {alvo} de cada")
    if atras:
        print(f"→ PUBLICAR 1 agora de: {atras[0]} (atrasados: {', '.join(atras)}). 🚨 URGENTE se faltar no fim do dia.")
    else:
        mais_recente = min(x[0] for x in linhas)
        print(f"Três grandes na meta. Última matéria dos 4 grandes: há {mais_recente:.1f}h" + ("  → em dia, pode terminar" if mais_recente < 1.33 else "  → PUBLICAR 1 agora (o mais esquecido)"))
    for h, s, t in linhas:
        print(f"- {s}: {h:.1f}h sem matéria | última: {t}")
        for p_ in pautas_de([s])[:4]:
            print(f"    pauta {p_.get('quando', '')}: {p_['titulo']} | " + " ".join(f['url'] for f in p_.get('fontes', [])))


def opc(a, n, p=""):
    return a[a.index(n) + 1] if n in a and a.index(n) + 1 < len(a) else p


def cmd_sem_pauta(a):
    c = achar_clube(a[0])
    av = ler(RAIZ / "api" / "maquina-avisos.json", {"avisos": []})
    av["avisos"].append({"clube": c["slug"], "nome": c["nome"], "quando": agora().isoformat(timespec="minutes"), "motivo": opc(a, "--motivo"), "sugestao": opc(a, "--sugestao")})
    av["avisos"] = av["avisos"][-60:]
    av["gerado"] = agora().isoformat(timespec="minutes")
    gravar(RAIZ / "api" / "maquina-avisos.json", av)
    print(f"OK: aviso registrado para {c['nome']}")


def cmd_clube(a):
    d = clubes()
    for c in d["clubes"]:
        if c["slug"] == a[0]:
            if opc(a, "--cidade"):
                c["cidade"] = opc(a, "--cidade")
            if opc(a, "--site"):
                c["site_oficial"] = opc(a, "--site")
            if opc(a, "--jornais"):
                c["jornais_locais"] = [x.strip() for x in opc(a, "--jornais").split(",") if x.strip()]
            if opc(a, "--redes"):
                c["redes"] = [x.strip() for x in opc(a, "--redes").split(",") if x.strip()]
            gravar(M / "clubes.json", d)
            print(f"OK: {c['nome']} atualizado")
            return
    raise SystemExit("ERRO: clube não encontrado")


def cmd_limpar(_a):
    lim = (agora() - datetime.timedelta(days=3)).strftime("%Y%m%d")
    n = 0
    for f in FILA.glob("*.json"):
        if f.name != "indice.json" and f.name[:8] < lim:
            f.unlink()
            n += 1
    escrever_indice()
    print(f"OK: {n} arquivo(s) antigos apagados")



# ---------- Cotas diárias por bloco da home (11-12/11/2026, regra do Thiago) ----------
# Conta TUDO o que saiu no site hoje (redação + Máquina). Se a redação não fez, a Máquina completa.
BASE_RE = re.compile(r"\bsub[- ]?(11|13|14|15|17|20|23)\b|categorias? de base", re.I)


# Clubes com obrigação de 2 matérias por dia, independente da divisão e do redator (regra do Thiago, 14/11/2026)
PRIORITARIOS = ["guarani", "pontepreta", "xvdepiracicaba", "portuguesa", "bragantino", "novorizontino", "mirassol",
                "botafogosp", "comercial"]


def achar_slug(cs, s):
    return any(c["slug"] == s for c in cs)


def blocos_cota():
    """07/12/2026, 15h52 (regra do Thiago, plano 20x). Cada bloco: (nome, clubes, mínimo, ideal, tipo, regra).
    tipo "clube": mínimo/ideal POR CLUBE (dict slug -> (min, ideal)); tipo "total": mínimo/ideal do bloco inteiro.
    "maquina": conta só as matérias da Máquina (os 4 grandes: 16 por dia da Máquina, fora as da redação humana)."""
    cs = clubes()["clubes"]
    a4 = [c["slug"] for c in cs if c.get("grupo") == "a4"]
    a1 = [x for x in BLOCOS["A1"] if x not in GRANDES]
    a1_mais = ("guarani", "mirassol", "botafogosp", "bragantino")
    a2_mais = ("pontepreta", "xvdepiracicaba", "ituano", "santoandre", "interdelimeira", "saojose")
    return [
        ("4 grandes (Máquina, URGENTE)", list(GRANDES), {g: (4, 4) for g in GRANDES}, None, "maquina",
         "4 matérias da MÁQUINA de cada um por dia (16), fora as da redação humana; faltou = aviso urgente"),
        ("Paulistão A1", a1, {x: ((2, 3) if x in a1_mais else (2, 2)) for x in a1}, None, "clube",
         "2 de cada clube por dia; Guarani, Mirassol, Botafogo-SP e Bragantino entre 2 e 3"),
        ("Paulistão A2", list(BLOCOS["A2"]), {x: ((3, 3) if x in a2_mais else (1, 2)) for x in BLOCOS["A2"]}, None, "clube",
         "3 por dia de Ponte Preta, XV de Piracicaba, Ituano, Santo André, Inter de Limeira e São José; os demais entre 1 e 2"),
        ("Paulistão A3", list(BLOCOS["A3"]), {x: (1, 2) for x in BLOCOS["A3"]}, None, "clube", "entre 1 e 2 de cada clube por dia"),
        ("Paulistão A4", a4, {x: (1, 1) for x in a4}, None, "clube", "1 de cada clube por dia"),
        ("Futebol feminino (profissional)", [c["slug"] for c in cs if c.get("grupo") == "feminino"], 3, 6, "total",
         "entre 3 e 6 por dia no total, variando entre as equipes; pós-jogo e painel no mesmo dia do jogo"),
        ("Copinha (Guia)", [], 6, 6, "copinha", "6 por dia até a Copinha começar (título com 'Copinha', masculina)"),
        ("Base masculina", [], 8, 8, "base", "8 por dia no total (Sub-11 ao Sub-20 masculino; categoria no título)"),
        # 10/12/2026 (Thiago): base feminina com bloco próprio de 5 espaços na home e 5 notícias variadas por dia
        ("Base feminina", [], 5, 5, "base_fem", "5 por dia, variando clubes e categorias (Sub-20 F, Sub-17 F...; 'feminino/feminina' e categoria no título)"),
        # 10/12/2026 (Thiago): "times de férias" (Segunda Divisão e clubes sem divisão) com pelo menos 4 por dia
        ("Times de férias (Bezinha e sem divisão)", [c["slug"] for c in cs if c.get("grupo") == "sem_divisao"], 4, 6, "total",
         "pelo menos 4 por dia, cada uma de um clube diferente (o mais esquecido primeiro)"),
        # 10/12/2026 (Thiago): coletivas/entrevistas com o VÍDEO do clube, citando o canal; 4 por divisão por dia
        ("Coletivas em vídeo (A1, A2, A3, A4 e feminino)", [], 4, 4, "coletivas",
         "4 por dia de CADA divisão (A1, A2, A3, A4 e feminino): coletiva ou entrevista mais recente com o vídeo do canal oficial e o canal citado"),
    ]


GRANDES_COTA = ("corinthians", "santos", "saopaulo")  # 07/12 14h (substituído às 15h52 pelos 4 grandes da Máquina; usado em `grandes`)


def contagem_7_dias():
    """Matérias por clube (slug) nos últimos 7 dias, qualquer autor: base do equilíbrio da cobertura."""
    ini = (agora() - datetime.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S")
    inv = {v: k for k, v in termos().items()}
    cont = {}
    for pag in range(1, 15):
        try:
            ms = baixar(f"{SITE}materia?after={ini}&per_page=100&page={pag}&_fields=times")
        except Exception:  # noqa: BLE001
            break
        for m in ms:
            for t in m.get("times") or []:
                s = inv.get(t, "")
                cont[s] = cont.get(s, 0) + 1
        if len(ms) < 100:
            break
    return cont


def materias_de_hoje():
    """Tudo o que foi publicado hoje no site (qualquer autor): lista de (slugs dos clubes, título, hora)."""
    ini = agora().strftime("%Y-%m-%dT00:00:00")
    inv = {v: k for k, v in termos().items()}
    out = []
    for tipo in ("materia", "posts"):
        for pag in range(1, 6):
            try:
                ms = baixar(f"{SITE}{tipo}?after={ini}&per_page=100&page={pag}&_fields=date,title,times")
            except Exception:  # noqa: BLE001
                break
            for m in ms:
                out.append(({inv.get(t, "") for t in (m.get("times") or [])}, re.sub("<[^>]+>", "", m["title"]["rendered"]), m["date"][11:16]))
            if len(ms) < 100:
                break
    return out


def coletivas_hoje():
    """Coletivas em vídeo da Máquina hoje por divisão (item com coletiva_divisao)."""
    dia = agora().strftime("%Y-%m-%d")
    out = {}
    for i in historico()["itens"]:
        if i.get("publish_at", "")[:10] == dia and i.get("coletiva_divisao"):
            out[i["coletiva_divisao"]] = out.get(i["coletiva_divisao"], 0) + 1
    return out


def cmd_cotas(a):
    """cotas: placar do dia de cada bloco (regra de 07/12/2026, 15h52) e o que falta AGORA, com os clubes mais esquecidos."""
    t = agora()
    hoje = materias_de_hoje()
    dia = t.strftime("%Y-%m-%d")
    maq = {}
    for i in historico()["itens"]:
        if i.get("publish_at", "")[:10] == dia and i.get("tipo") not in ("versao",):
            maq[i.get("clube", "")] = maq.get(i.get("clube", ""), 0) + 1
    # a meta cresce ao longo do dia (8h → 0, 21h → cheia)
    frac = 1.0 if t.hour >= 21 else max(0.0, min(1.0, (t.hour + t.minute / 60 - 6) / 14))
    sete = contagem_7_dias()
    falta_total, urgentes, extras = 0, [], []
    print(f"Cotas de {t:%d/%m} às {t:%H:%M} (redação + Máquina; os 4 grandes contam só a Máquina)")
    est, origem = estoque_site()
    nt, ini_t = turno_atual()
    print(f"ESTOQUE (regra 31): {est}/{ESTOQUE_MAX} matérias da Máquina esperando redator ({origem}) · turno das {ini_t:%Hh}: {nt}/{TURNO_MAX} novas"
          + (" → ESTOQUE CHEIO: não escreva (só coletiva/vídeo e pré-jogo, que publicam direto)" if est >= ESTOQUE_MAX else f" → pode escrever até {min(ESTOQUE_MAX - est, TURNO_MAX - nt)} agora"))
    print(f"Prioridade: {PRIORIDADE}. Pós-jogo de clube paulista é do redator (quadro de pós-jogos).")
    for nome, slugs, minimo, ideal, tipo, regra in blocos_cota():
        if tipo in ("clube", "maquina"):
            cont = {x: (maq.get(x, 0) if tipo == "maquina" else sum(1 for cl, _, _ in hoje if x in cl)) for x in slugs}
            faltam, sobra = [], []
            for x in slugs:
                mn, idl = minimo[x]
                alvo = math.ceil(mn * frac)
                if cont[x] < alvo:
                    faltam.append((x, alvo - cont[x]))
                elif cont[x] < idl and mn < idl:
                    sobra.append(x)
            faltam.sort(key=lambda z: (-z[1], cont[z[0]], sete.get(z[0], 0)))
            n = sum(q for _, q in faltam)
            st = ", ".join(f"{x} {cont[x]}/{minimo[x][0]}" + (f"-{minimo[x][1]}" if minimo[x][1] > minimo[x][0] else "") for x in slugs)
            print(f"\n## {nome}: {st} · regra: {regra}" + (f" → FALTAM {n} AGORA" if n else " → mínimo em dia"))
            if nome == "Paulistão A4" and len(faltam) >= 8:
                urgentes.append(f"A4 atrasada: {len(faltam)} clubes sem a matéria do dia (regra: 1 de cada por dia)")
            if tipo == "maquina" and faltam:
                urgentes.append(", ".join(f"{x} ({cont[x]} da Máquina até agora, meta 4/dia)" for x, _ in faltam))
            for x, q in faltam[:max(4, len(faltam))]:
                ps = pautas_de([x])[:2]
                print(f"- {x}: falta {q} ({cont[x]} hoje, {sete.get(x, 0)} em 7 dias)" + ("" if ps else " · sem pauta da redação"))
                for p_ in ps:
                    print(f"    pauta {p_.get('quando', '')}: {p_['titulo']} | " + " ".join(f['url'] for f in p_.get('fontes', [])))
            if sobra:
                extras.append(f"{nome}: " + ", ".join(sobra))
        else:
            if tipo == "total":
                feito = sum(1 for cl, _, _ in hoje if cl & set(slugs))
            elif tipo == "copinha":
                feito = sum(1 for _, tit, _ in hoje if re.search(r"\bcopinha\b|copa s[ãa]o paulo de futebol j[úu]nior", tit, re.I) and not re.search(r"feminin", tit, re.I))
            elif tipo == "base_fem":
                feito = sum(1 for _, tit, _ in hoje if (BASE_RE.search(tit) and re.search(r"feminin", tit, re.I)) or re.search(r"copinha feminina", tit, re.I))
            elif tipo == "coletivas":
                feito = None
                partes, n = [], 0
                cont = coletivas_hoje()
                for div in ("A1", "A2", "A3", "A4", "feminino"):
                    a_ = math.ceil(4 * frac)
                    partes.append(f"{div} {cont.get(div, 0)}/4")
                    n += max(0, a_ - cont.get(div, 0))
                print(f"\n## {nome}: " + ", ".join(partes) + f" · regra: {regra}" + (f" → FALTAM {n} AGORA" if n else " → mínimo em dia"))
                if n:
                    print("- como fazer: diretrizes/cotas.md, seção 'Coletivas em vídeo' (item com \"video\" e \"coletiva_divisao\")")
                falta_total += n
                continue
            else:
                feito = sum(1 for _, tit, _ in hoje if BASE_RE.search(tit) and not re.search(r"feminin", tit, re.I))
            alvo = math.ceil(minimo * frac)
            n = max(0, alvo - feito)
            print(f"\n## {nome}: {feito}/{minimo}" + (f"-{ideal}" if ideal and ideal > minimo else "") + f" hoje · regra: {regra}" + (f" → FALTAM {n} AGORA" if n else " → mínimo em dia"))
            if not n and ideal and feito < ideal:
                extras.append(f"{nome}: até {ideal - feito} a mais")
            if n and nome.startswith("Futebol feminino"):
                urgentes.append(f"feminino profissional com {feito} matéria(s) hoje (mínimo {minimo}; o Thiago cobrou em 10/12: dois dias sem feminino)")
            if n and slugs:
                ordem = sorted(slugs, key=lambda x: (sum(1 for cl, _, _ in hoje if x in cl), sete.get(x, 0)))
                print("- clubes com menos matérias: " + ", ".join(ordem[:6]))
        falta_total += n
    print(f"\nTOTAL QUE FALTA AGORA (mínimo): {falta_total}" + ("  → mínimos em dia" if not falta_total else ""))
    if extras and not falta_total:
        print("Com tempo e notícia boa (até o ideal): " + " | ".join(extras))
    if urgentes:
        print("\n🚨 URGENTE: " + " | ".join(urgentes)
              + ". Escreva ESTES primeiro e, se no fim da execução ainda faltar, avise o Thiago (resumo começando com 🚨 URGENTE).")


# ---------- Intenções de busca antes de cada jogo de clube paulista (12/11/2026, regra do Thiago) ----------
# (restaurado em 08/12/2026: as duas constantes tinham sumido no commit fa6397a8)
INTENCOES = ("raio-x", "escalacoes", "onde-assistir")
PONTAS = ((6, 0), (12, 0), (23, 59))


def _pontas_entre(ini, fim):
    out = []
    d = ini.date()
    while d <= fim.date():
        for h, m in PONTAS:
            x = datetime.datetime(d.year, d.month, d.day, h, m, tzinfo=BR)
            if ini <= x <= fim:
                out.append(x)
        d += datetime.timedelta(days=1)
    return out


def plano_intencoes(dias=5):
    d = ler(RAIZ / "api" / "tsp.json", {})
    times = d.get("times", {})
    jogos = d.get("jogos", [])
    t = agora()
    sp = lambda tid: (times.get(str(tid)) or {}).get("slug_tsp", "")  # noqa: E731
    por_time = {}
    for g in jogos:
        for lado in ("home", "away"):
            por_time.setdefault(g["teams"][lado]["id"], []).append(g)
    feitos = {(i.get("intencao_jogo"), i.get("intencao")) for i in historico()["itens"] if i.get("intencao")}
    plano = []
    for g in jogos:
        ts = g["fixture"]["timestamp"]
        k = datetime.datetime.fromtimestamp(ts, BR)
        if g["fixture"]["status"]["short"] not in ("NS", "TBD") or not (t < k <= t + datetime.timedelta(days=dias)):
            continue
        clubes_sp = [sp(g["teams"][l]["id"]) for l in ("home", "away") if sp(g["teams"][l]["id"])]
        if not clubes_sp:
            continue
        # janela: do fim do jogo anterior (de qualquer um dos dois times) + 3h até 2h antes deste jogo
        ant = 0
        for l in ("home", "away"):
            for o in por_time.get(g["teams"][l]["id"], []):
                ot = o["fixture"]["timestamp"]
                if ot < ts and o["fixture"]["id"] != g["fixture"]["id"]:
                    ant = max(ant, ot)
        ini = max(t + datetime.timedelta(minutes=20), k - datetime.timedelta(hours=96),  # 13/12/2026: pré-jogo 4 dias antes
                  datetime.datetime.fromtimestamp(ant, BR) + datetime.timedelta(hours=5) if ant else t)
        fim = k - datetime.timedelta(hours=2)
        pts = _pontas_entre(ini, fim)
        if not pts:
            continue
        # raio-x no 1º horário, escalações no penúltimo, onde assistir no último (com 1 horário só, só onde assistir)
        alvo = {"onde-assistir": pts[-1]}
        if len(pts) >= 2:
            alvo["escalacoes"] = pts[-2]
        if len(pts) >= 3:
            alvo["raio-x"] = pts[0]
        casa, fora = g["teams"]["home"]["name"], g["teams"]["away"]["name"]
        for it in INTENCOES:
            if it in alvo and (g["fixture"]["id"], it) not in feitos:
                plano.append({"jogo": g["fixture"]["id"], "intencao": it, "quando": alvo[it], "casa": casa, "fora": fora,
                              "liga": g.get("liga", ""), "rodada": g.get("league", {}).get("round", ""), "inicio": k,
                              "estadio": (g["fixture"].get("venue") or {}).get("name", ""), "clube": clubes_sp[0],
                              "prejogo": g.get("prejogo") or {}})
    plano.sort(key=lambda x: (x["quando"], x["inicio"]))
    return plano


def cmd_intencoes(a):
    """intencoes [--dias 5] [--horas 30]: matérias de intenção de busca que faltam para os próximos jogos de clubes paulistas."""
    dias = int(opc(a, "--dias", "5"))
    horas = float(opc(a, "--horas", "30"))  # só o que sai nas próximas N horas (informação fresca)
    pl = [x for x in plano_intencoes(dias) if x["quando"] <= agora() + datetime.timedelta(hours=horas)]
    if not pl:
        print("nenhuma")
        return
    usados = {}
    print(f"{len(pl)} matéria(s) de intenção de busca a fazer (horário = publish_at; some +3 min se já usado):")
    for x in pl:
        q = x["quando"].strftime("%Y-%m-%d %H:%M")
        n = usados.get(q, 0)
        usados[q] = n + 1
        q2 = (x["quando"] + datetime.timedelta(minutes=3 * n) if x["quando"].hour != 23 else x["quando"] - datetime.timedelta(minutes=3 * n)).strftime("%Y-%m-%d %H:%M")
        pj = x["prejogo"]
        tem = ", ".join(k for k in ("analise", "provaveis", "onde_assistir", "retrospecto", "arbitro") if pj.get(k)) or "nada na base"
        print(f"- {q2} | {x['intencao']} | jogo {x['jogo']} | {x['casa']} x {x['fora']} | {x['liga']} {x['rodada']} | {x['inicio']:%d/%m %H:%M} {x['estadio']} | clube: {x['clube']} | base tem: {tem}")


def cmd_ja_tem(a):
    """ja-tem "palavras": matérias do site das últimas 48h sobre o mesmo assunto (para não repetir)."""
    import urllib.parse
    termo = " ".join(a).strip()
    ini = (agora() - datetime.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%S")
    achou = []
    for tipo in ("materia", "posts"):
        try:
            achou += baixar(f"{SITE}{tipo}?search={urllib.parse.quote(termo)}&after={ini}&per_page=10&_fields=date,title,link")
        except Exception:  # noqa: BLE001
            pass
    if not achou:
        print("nada: pode escrever")
        return
    for m in achou:
        print(f"- {m['date'][:16]} | {re.sub('<[^>]+>', '', m['title']['rendered'])} | {m['link']}")
    print("JÁ EXISTE matéria parecida: escolha outro assunto ou outro clube")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"proximo": cmd_proximo, "historico": cmd_historico, "adicionar": cmd_adicionar, "sem-pauta": cmd_sem_pauta,
     "clube": cmd_clube, "limpar": cmd_limpar,
     "posjogo-pendentes": cmd_posjogo_pendentes, "avisar-site": cmd_avisar_site, "versoes-pendentes": cmd_versoes_pendentes, "original": cmd_original, "trocar-foto": cmd_trocar_foto, "cobertura-6h": cmd_cobertura, "youtube-canal": cmd_youtube_canal, "videos": cmd_videos, "lixeira": cmd_lixeira, "despublicar": cmd_despublicar, "corrigir": cmd_corrigir, "grandes": cmd_grandes, "cotas-mundo": cmd_cotas_mundo, "cotas": cmd_cotas, "intencoes": cmd_intencoes, "ja-tem": cmd_ja_tem, "evergreen": cmd_evergreen, "publicar-rascunhos": cmd_publicar_rascunhos}.get(cmd, lambda a: print(__doc__))(sys.argv[2:])
