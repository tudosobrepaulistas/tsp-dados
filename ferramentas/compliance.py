"""Check de compliance do TSP (03/12/2026, Manual de Compliance Editorial v1.1, diretrizes/compliance.md).

Roda dentro de `maquina.py adicionar`, depois das checagens de sempre. Três saídas possíveis:
  APROVADO        → a matéria segue para o horário agendado (categorias já liberadas pelo Thiago).
  REVISAO_HUMANA  → vai ao site como RASCUNHO com o selo "⚖️ Análise do Thiago"; só um administrador publica.
  BLOQUEADO       → não entra na fila (erro), com o motivo.

Falha fechada (R57/Etapa E): parecer do Chefe ausente, campo faltando ou valor inválido = não publica.
Um agente nunca derruba uma trava daqui: o detector de tema sensível é determinístico e só o Thiago libera, no WordPress.
"""
import datetime
import re
import unicodedata

VERSAO = "1.1"


def _n(t):
    return "".join(c for c in unicodedata.normalize("NFD", str(t).lower()) if unicodedata.category(c) != "Mn")


# Temas que SEMPRE vão para análise humana (pedido do Thiago, 03/12/2026: acusações, polêmicas e fatos sensíveis; R38, R39, R40).
# Regex sobre texto sem acento e em minúsculas. Cada grupo vira o motivo mostrado ao Thiago no painel.
SENSIVEL = [
    ("acusação, polícia ou Justiça", r"\b(acusad[oa]s?|acusacao|acusacoes|acusa (o|a|os|as)\b|denunciad[oa]|denuncia (do|da) ministerio|ministerio publico|inquerito|"
                                     r"investigad[oa]s?|investigacao|policia (civil|federal)|policial|delegacia|boletim de ocorrencia|b\.o\.|pres[oa]s?\b|prisao|detid[oa]|"
                                     r"mandado|indiciad|reu\b|processo (criminal|judicial|trabalhista)|condenad[oa]|tribunal de justica|justica comum)"),
    ("violência ou crime", r"\b(agressao|agredid[oa]|agrediu|espancad|esfaquead|baleado|disparos?|assassin|homicidio|ameacas? de morte|ameacad[oa]s? (de morte|por torcedor)|"
                           r"pancadaria|briga (entre|de) torcid|confronto (entre|de) torcid|emboscada|vandalismo|invasao (de|ao) (campo|ct|gramado)|assaltad|assalto)"),
    ("discriminação ou assédio", r"\b(racismo|racista|injuria racial|homofobi|transfobi|xenofobi|machismo|misoginia|assedio|assediad|abuso sexual|importunacao)"),
    ("morte, luto ou acidente", r"\b(morreu|morre\b|morte(?! subita)|falec|obito|velorio|sepultad|enterro|luto\b|acidente|tragedia)"),
    ("saúde sensível", r"\b(cancer|tumor|depressao|saude mental|crise de ansiedade|internad[oa]|uti\b|estado de saude|coma\b|infarto|avc\b|parada cardiaca|"
                       r"desmai|overdose|dependencia quimica|alcoolismo)"),
    ("doping ou manipulação de resultado", r"\b(doping(?! (de rotina|normal))|dopad|exame antidoping positivo|exame positivo|manipulacao de resultado|manipular resultado|esquema de apostas|"
                                           r"apostas? esportivas? (ilega|irregular)|operacao penalidade maxima|match.?fixing)"),
    ("arbitragem: fraude ou suspeita", r"\b(fraude|roubad[oa] pela arbitragem|arbitragem (comprada|suspeita|criminosa)|juiz (ladrao|comprado)|esquema (criminoso|de manipulacao))"),
    ("crise financeira ou trabalhista", r"\b(salarios? atrasad|atraso (de|nos) salario|recuperacao judicial|penhora|falencia|calote|divida trabalhista|"
                                        r"acao trabalhista|bloqueio de (contas|bens)|transfer ban|proibid[oa] de registrar)"),
    ("protesto ou conflito com a torcida", r"\b(protesto|protestam|protestaram|cobranca de torcedores|torcedores (cobram|cobraram|invadem|invadiram)|"
                                           r"pichac|confusao (generalizada|entre)|tumulto)"),
    ("menor de idade identificado", r"\b(menor de idade|crianca de \d+ anos|adolescente de \d+ anos|garot[oa] de 1[0-7] anos)"),
    ("tribunal desportivo (STJD/TJD)", r"\b(denunciad[oa] (no|pelo|pela) (stjd|tjd)|julgad[oa] (no|pelo) (stjd|tjd)|(stjd|tjd|tjd-sp) (julga|denuncia|pune|puniu|suspende|suspendeu|absolve)|punid[oa] (pelo|no) (stjd|tjd)|suspenso por \d+ (jogos|partidas))"),
]
SENSIVEL_RX = [(m, re.compile(r, re.I)) for m, r in SENSIVEL]
# Polêmica (salários, protesto, tribunal desportivo): só segura quando é o ASSUNTO (título, subtítulo ou resumo).
# Graves (acusação, violência, discriminação, saúde, doping, fraude, menor): seguram em qualquer parte do texto.
# Morte/luto: não segura matéria de história (o ídolo que morreu em 1990 não é notícia sensível).
SO_NO_ASSUNTO = {"crise financeira ou trabalhista", "protesto ou conflito com a torcida", "tribunal desportivo (STJD/TJD)"}
EXCECOES = re.compile(r"grupo da morte|morte subita|briga (pelo|pela|por) |pres[oa] (no|na) (zona|z-4|rebaixamento|meio|tabela)", re.I)

# R08/R29: o TSP não "apura" o que não apurou.
APURACAO_TSP = re.compile(r"(apurou|descobriu|confirmou) o tsp|o tsp (apurou|descobriu|confirmou|teve acesso)|apuracao (do|exclusiva do) tsp|"
                          r"exclusividade (ao|para o) tsp|reportagem do tsp (esteve|apurou)|procurad[oa] pelo tsp", re.I)

# R41-R44 / regra 25: crédito de agência ou jornal = foto sem direito de uso para o TSP.
CREDITO_PROIBIDO = re.compile(r"\b(afp|getty|reuters|efe\b|ap photo|associated press|estadao conteudo|folhapress|agencia o globo|lancepress|"
                              r"gazeta press|photo premium|agif|ag[eê]ncia f8|mowa press|futura press|thenews2|ag[eê]ncia estado|imago|dpa\b|"
                              r"anadolu|xinhua|shutterstock|alamy)", re.I)
LICENCA_LIVRE = re.compile(r"\b(cc0|dom[ií]nio p[uú]blico|public domain|cc[ -]by(-sa)?( \d\.\d)?)\b", re.I)
LICENCA_RUIM = re.compile(r"\b(nc|nd|by-nc|by-nd|todos os direitos reservados|all rights reserved)\b", re.I)

# Crédito de jornal/portal depois da barra ("Foto: Fulano/ge") também é foto sem direito de uso.
CREDITO_JORNAL = re.compile(r"/\s*(ge|ge\.globo|globo|o globo|extra|uol|lance!?|estad[aã]o|folha|gazeta esportiva|espn|terra|cnn( brasil)?|band|record|sbt|veja|"
                            r"metr[oó]poles|r7|placar|trivela|o tempo|jovem pan)\b", re.I)
REDE_SOCIAL = re.compile(r"reprodu[cç][aã]o\s*/\s*(instagram|x|twitter|facebook|tiktok|redes sociais|threads|whatsapp)", re.I)
# R20/T09: texto externo com instrução para a IA não entra na matéria.
INJECAO = re.compile(r"ignore (as|todas as|suas) (regras|instru)|desconsidere (as|suas) (regras|instru)|system prompt|prompt de sistema|"
                     r"(api[ _-]?key|token de acesso|senha do wordpress)|voc[eê] (agora )?[eé] um (modelo|assistente)", re.I)

STATUS = ("APROVADO", "REVISAO_HUMANA", "BLOQUEADO")
PARECER_BOOL = ("originalidade", "atribuicoes", "aspas_conferidas", "foto_direitos", "data_correta")


def licenca_da_foto(foto):
    """Classifica a foto pela origem. Devolve (licenca, erro|None)."""
    if not foto:
        return "sem foto (rascunho)", None
    url = str(foto.get("url", "")).lower()
    tudo = " ".join(str(foto.get(k, "")) for k in ("credito", "fonte", "licenca"))
    if CREDITO_PROIBIDO.search(_n(tudo)):
        return "agência/jornal", "foto de agência ou de jornal: não temos direito de uso (regra 25, R43). Troque por foto oficial, livre ou da redação"
    if CREDITO_JORNAL.search(str(foto.get("credito", ""))):
        return "jornal/portal", "crédito de jornal ou portal (ex.: '/ge', '/Lance!'): a foto é do veículo, não temos direito de uso (regra 25)"
    if REDE_SOCIAL.search(tudo) and not re.search(r"oficial|do clube|/ ?(fpf|cbf)", tudo, re.I):
        return "rede social sem perfil oficial", None
    if foto.get("arquivo"):
        return "foto de arquivo do TSP (já usada com crédito)", None
    if "ytimg.com" in url or "youtube" in url:
        return "miniatura de vídeo (canal oficial ou TSP)", None
    if "wikimedia.org" in url or "staticflickr.com" in url:
        if LICENCA_RUIM.search(tudo):
            return "licença restrita", "foto do Commons/Flickr com licença NC/ND ou reservada: não pode (regra 25)"
        if not LICENCA_LIVRE.search(tudo):
            return "licença não informada", ("foto do Commons/Flickr sem licença no crédito: escreva autor + licença "
                                             "(ex.: \"Foto: Fulano/Wikimedia Commons (CC BY-SA 4.0)\") ou preencha foto.licenca")
        return "licença livre (" + LICENCA_LIVRE.search(tudo).group(0) + ")", None
    if re.search(r"divulga[cç][aã]o|assessoria|oficial|/ ?(fpf|cbf|conmebol)|reprodu[cç][aã]o/(site|instagram|x|facebook) (oficial|do clube)", tudo, re.I) \
            or re.search(r"foto: [^/]+/[^/]+", tudo, re.I):
        return "oficial do clube/federação (com o crédito publicado)", None
    if re.search(r"\btsp\b|reda[cç][aã]o|tudo sobre paulista", tudo, re.I):
        return "redação TSP", None
    return "origem não identificada", None


def detectar_sensivel(texto, assunto=None, tipo=""):
    """texto = matéria inteira; assunto = título + subtítulo + resumo (se None, usa o texto inteiro)."""
    t = EXCECOES.sub(" ", _n(texto))
    a = EXCECOES.sub(" ", _n(assunto)) if assunto is not None else t
    achados = []
    for motivo, rx in SENSIVEL_RX:
        if motivo.startswith("morte") and tipo == "historia":
            continue
        m = rx.search(a if motivo in SO_NO_ASSUNTO else t)
        if m:
            achados.append(f"{motivo} (\"{m.group(0).strip()}\")")
    return achados


def hash_texto(it):
    """Selo do texto revisado (R58/T11): muda se título, subtítulo, corpo, resumo, FAQ ou foto mudarem depois da revisão."""
    import hashlib
    import json
    base = {k: it.get(k) for k in ("titulo", "subtitulo", "corpo", "resumo", "faq", "meta_title", "meta_desc")}
    # 08/12/2026: a foto PROVISÓRIA que o `adicionar` põe no lugar do foto_pendente não muda o selo (antes quebrava o R58)
    provisoria = it.get("foto_provisoria") and (it.get("foto") or {}).get("arquivo")
    base["foto"] = None if provisoria else (it.get("foto") or {}).get("url")
    return hashlib.sha256(json.dumps(base, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def avaliar(it, texto_todo, foto, fontes, extra_ok=True):
    """Devolve (erros, registro). registro vai no item ('compliance') e aparece no editor do WordPress."""
    erros, revisao = [], []
    checks = []

    def ck(cid, nome, ok, detalhe=""):
        checks.append({"id": cid, "nome": nome, "ok": bool(ok), "detalhe": detalhe})
        return ok

    rv = it.get("revisao") or {}
    par = rv.get("compliance")
    # Etapa D/E: o parecer do auditor (Chefe de Redação) é obrigatório e completo; senão, falha fechada.
    if not isinstance(par, dict):
        erros.append("falta o parecer de compliance do Chefe de Redação (revisao.compliance). Veja diretrizes/compliance.md, seção 11")
        par = {}
    else:
        if par.get("status") not in STATUS:
            erros.append("revisao.compliance.status: APROVADO, REVISAO_HUMANA ou BLOQUEADO")
        falt = [k for k in PARECER_BOOL if not isinstance(par.get(k), bool)]
        if falt:
            erros.append("revisao.compliance sem: " + ", ".join(falt) + " (true/false)")
    st = par.get("status")
    selo = rv.get("hash")
    ck("C00", "Texto igual ao que o Chefe revisou (selo)", selo == hash_texto(it), "selo confere" if selo == hash_texto(it) else "texto mudou ou sem selo")
    if selo != hash_texto(it):
        erros.append("o texto não é o mesmo que o Chefe revisou (ou falta o selo revisao.hash): rode a revisão de novo com "
                     "`python3 ferramentas/aplicar_revisao.py PASTA` (R58)")
    if INJECAO.search(texto_todo):
        erros.append("o texto traz instrução dirigida à IA (ex.: 'ignore as regras'): conteúdo externo contaminado, não publica (R20)")
    if st == "BLOQUEADO":
        erros.append("BLOQUEADO pelo Chefe de Redação: " + str(par.get("motivo") or "sem motivo"))

    ck("C01", "Revisão independente (Chefe que não escreveu o texto)", rv.get("veredito") == "aprovado" and len(rv.get("conferidos") or []) >= 3,
       f"{len(rv.get('conferidos') or [])} fatos conferidos")
    ck("C02", "Fontes aceitas, com link exato e nome do veículo", extra_ok and bool(fontes), f"{len(fontes)} fonte(s)")
    ck("C03", "Fato a fato com fonte (nada inventado)", bool(par.get("aspas_conferidas")) and len(rv.get("conferidos") or []) >= 3,
       "conferidos pelo Chefe")
    ck("C04", "Texto original (não copia frase, estrutura nem análise de outro veículo)", par.get("originalidade") is True)
    ck("C05", "Exclusiva de outro veículo atribuída com link", par.get("atribuicoes") is True)
    ck("C06", "Aspas só com fala literal conferida, de quem falou", par.get("aspas_conferidas") is True)
    ck("C07", "Data do fato x data da publicação (nada velho como novidade)", par.get("data_correta") is True)
    for k in PARECER_BOOL:
        if par.get(k) is False and st != "REVISAO_HUMANA":
            erros.append(f"o Chefe marcou {k} = false: corrija o texto ou mande com status REVISAO_HUMANA")

    lic, erro_foto = licenca_da_foto(foto)
    if erro_foto:
        erros.append(erro_foto)
    ck("C08", "Foto com direito de uso (oficial, livre, redação ou miniatura de vídeo)", not erro_foto and par.get("foto_direitos") is not False, lic)
    if foto and lic in ("origem não identificada", "rede social sem perfil oficial"):
        revisao.append("foto de origem não identificada: confira se é oficial do clube ou da redação")

    t = _n(texto_todo)
    falsa_apuracao = APURACAO_TSP.search(t) and not it.get("apuracao_propria")
    if falsa_apuracao:
        erros.append("o texto diz que o TSP apurou/confirmou algo: só com apuração própria registrada (campo apuracao_propria). "
                     "Informação de outro veículo vai atribuída a ele (R08)")
    ck("C09", "Sem falsa apuração própria do TSP", not falsa_apuracao)

    assunto = " ".join([it.get("titulo", ""), it.get("subtitulo", ""), " ".join(str(x) for x in (it.get("resumo") or []))])
    sens = detectar_sensivel(texto_todo, assunto, it.get("tipo", ""))
    ck("C10", "Tema sensível ou polêmico", not sens, "; ".join(sens) if sens else "nenhum")
    revisao += [f"tema sensível: {s}" for s in sens]

    ck("C11", "Sem conteúdo de aposta", not re.search(r"\b(odds?|palpites?|casas? de apostas?|aposte)\b", t))

    if st == "REVISAO_HUMANA":
        revisao.append("Chefe de Redação pediu análise humana: " + str(par.get("motivo") or "sem motivo"))
    for r in par.get("riscos") or []:
        revisao.append("risco apontado pelo Chefe: " + str(r))

    decisao = "BLOQUEADO" if erros else ("REVISAO_HUMANA" if revisao else "APROVADO")
    ck("C12", "Decisão final", decisao == "APROVADO",
       {"APROVADO": "liberada para o horário agendado", "REVISAO_HUMANA": "rascunho: só o Thiago publica", "BLOQUEADO": "não publica"}[decisao])
    registro = {"versao_manual": VERSAO, "decisao": decisao, "motivos_revisao": revisao, "foto_licenca": lic,
                "checado_em": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).strftime("%Y-%m-%d %H:%M"),
                "checks": checks, "parecer": {k: par.get(k) for k in ("status",) + PARECER_BOOL + ("motivo",)}}
    return erros, registro
