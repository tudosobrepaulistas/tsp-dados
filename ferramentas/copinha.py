#!/usr/bin/env python3
"""Guia da Copinha (Copa São Paulo de Futebol Júnior) -> api/copinha.json, que o tema lê na página /campeonato/copinha/
e no bloco da home. Roda sozinho no fim de `tsp.py calcular` (ou: python3 ferramentas/copinha.py).

Fontes:
- Jogos, horários, transmissão: dados/jogos/base_copinha.json (tabela oficial da FPF, conferida em 19/12/2026).
- Escudos: id do clube na FPF (dados/copinha/fpf_clubes.json) -> https://api.fpf.org.br/filiacao/v1/entidades/CLUBE/<id>/escudo
- Histórico das sedes e campeões 2022-2026: dados/copinha/historico_sedes_2022_2026.json (jogos oficiais da FPF).
- Regulamento e ingressos: notícia 33717 da FPF (15/12/2026) e regulamento 33717_1.pdf.
Classificação: só jogos encerrados na base (2 fontes, regra 2). Antes do 1º jogo, ordem alfabética.
"""
import datetime
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
D = RAIZ / "dados"
ESCUDO = "https://api.fpf.org.br/filiacao/v1/entidades/CLUBE/{}/escudo"
FONTE_TABELA = "https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=33717"
FONTE_REG = "https://futebolpaulista.com.br/Repositorio/Noticia/33717/33717_1.pdf"
FONTE_SERVICO = "https://futebolpaulista.com.br/Competicoes/Tabela.aspx"


def norm(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s.upper()).strip()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm(s).lower()).strip("-")


def titulo_cidade(s):
    pequenas = {"de", "da", "do", "das", "dos", "e"}
    out = []
    for i, w in enumerate(s.lower().split()):
        out.append(w if (i and w in pequenas) else w[:1].upper() + w[1:])
    return " ".join(out)


SEDE_HIST = {"IBRACHINA - CAPITAL": "SAO PAULO - IBRACHINA", "JUVENTUS - CAPITAL": "SAO PAULO - JUVENTUS",
             "NACIONAL - CAPITAL": "SAO PAULO - NACIONAL"}
SEDE_NOME = {"CAPITAL - TERCEIRO MILÊNIO": ("São Paulo (Terceiro Milênio)", "São Paulo"),
             "CENTRO OLÍMPICO - CAPITAL": ("São Paulo (Centro Olímpico)", "São Paulo"),
             "NACIONAL - CAPITAL": ("São Paulo (Nacional)", "São Paulo"),
             "JUVENTUS - CAPITAL": ("São Paulo (Juventus)", "São Paulo"),
             "IBRACHINA - CAPITAL": ("São Paulo (Ibrachina)", "São Paulo")}
FASES = {1: "1ª fase", 2: "2ª fase", 3: "3ª fase", 4: "oitavas de final", 5: "quartas de final", 6: "semifinal",
         7: "vice-campeão", 8: "campeão"}


def gerar():
    jogos = json.load(open(D / "jogos" / "base_copinha.json"))["jogos"]
    times = json.load(open(D / "times.json"))
    fpf = json.load(open(D / "copinha" / "fpf_clubes.json"))["m"]
    bruta = json.load(open(D / "copinha" / "fpf_tabela_2027_bruta.json"))
    hist = json.load(open(D / "copinha" / "historico_sedes_2022_2026.json"))
    tmap = json.load(open(D / "copinha" / "times_2027.json"))["m"]
    uf = {}
    for nome_ofc, (limpo, u, chave) in tmap.items():
        uf[chave or slug(limpo)] = u
    # nome popular da FPF (para casar com o histórico)
    nome_fpf = {}
    por_fpf = {j.get("fpf_id"): j for j in jogos}
    for l in open(D / "copinha" / "fpf_servico_2027.txt", encoding="utf-8"):
        p = l.strip().split(";")
        if len(p) < 10:
            continue
        j = por_fpf.get(int(p[9]))
        if j:
            nome_fpf[j["casa"]] = p[4]
            nome_fpf[j["fora"]] = p[5]

    def tinfo(k):
        t = times.get(k, {})
        return {"k": k, "n": t.get("nome", k), "uf": uf.get(k, ""), "e": ESCUDO.format(fpf[k]) if k in fpf else "",
                "s": t.get("slug_tsp", "")}

    # histórico por time (melhor fase 2022-2026, pelo nome da FPF)
    hist_time = defaultdict(list)
    for sede, lst in hist["sedes"].items():
        for ano, g, cid, tab in lst:
            for linha in tab:
                hist_time[norm(linha[0])].append((ano, linha[8]))
    for ano, (campeao, placar, a, b) in hist["camp"].items():
        pass

    # jogos
    J = []
    for j in sorted(jogos, key=lambda x: (x["data"], int(re.search(r"Jogo (\d+)", x["obs"]).group(1)))):
        n = int(re.search(r"Jogo (\d+)", j["obs"]).group(1))
        tv = j["obs"].split("Transmissão: ")[-1].rstrip(".")
        J.append({"id": j["id"], "n": n, "g": int(j["grupo"]), "r": int(j["rodada"]), "d": j["data"][:10],
                  "h": "" if j.get("sem_hora") else j["data"][11:16], "c": j["casa"], "f": j["fora"],
                  "gc": j.get("gols_casa"), "gf": j.get("gols_fora"), "st": j["status"], "tv": tv,
                  "est": j.get("estadio", ""), "cid": j.get("cidade", ""), "fase": j.get("fase", "1ª fase")})

    # grupos + classificação
    G = {}
    for g, (cid, est) in bruta["g"].items():
        nome, cidade = SEDE_NOME.get(cid, (titulo_cidade(cid), titulo_cidade(cid)))
        G[int(g)] = {"g": int(g), "sede": nome, "cidade": cidade, "estadio": est.replace(" . ", ". "), "t": {}}
    for j in J:
        if j["fase"] != "1ª fase":
            continue
        for k in (j["c"], j["f"]):
            G[j["g"]]["t"].setdefault(k, [0, 0, 0, 0, 0, 0, 0])
        if j["st"] == "encerrado" and j["gc"] is not None:
            for a, b, ga, gb in ((j["c"], j["f"], j["gc"], j["gf"]), (j["f"], j["c"], j["gf"], j["gc"])):
                T = G[j["g"]]["t"][a]
                T[1] += 1
                T[5] += ga
                T[6] += gb
                if ga > gb:
                    T[0] += 3
                    T[2] += 1
                elif ga == gb:
                    T[0] += 1
                    T[3] += 1
                else:
                    T[4] += 1
    comecou = any(j["st"] == "encerrado" for j in J)
    grupos = []
    for g in sorted(G):
        o = G[g]
        linhas = [[k] + v for k, v in o["t"].items()]
        if comecou:
            # Regulamento: pontos, vitórias, saldo, gols pró (cartões e confronto direto: a conferir na tabela oficial)
            linhas.sort(key=lambda x: (-x[1], -x[3], -(x[6] - x[7]), -x[6], times.get(x[0], {}).get("nome", x[0])))
        else:
            linhas.sort(key=lambda x: norm(times.get(x[0], {}).get("nome", x[0])))
        grupos.append({"g": g, "sede": o["sede"], "cidade": o["cidade"], "estadio": o["estadio"],
                       "tab": [[l[0], l[1], l[2], l[3], l[4], l[5], l[6], l[7], l[6] - l[7]] for l in linhas]})

    # sedes: grupos de 2027 por cidade + histórico 2022-2026
    sedes = {}
    for g in sorted(G):
        cid = bruta["g"][str(g)][0]
        chave_h = SEDE_HIST.get(cid, norm(cid))
        nome = G[g]["sede"]
        s = sedes.setdefault(slug(nome), {"slug": slug(nome), "nome": nome, "cidade": G[g]["cidade"],
                                          "estadio": G[g]["estadio"], "grupos": [], "hist": []})
        s["grupos"].append(g)
        for ano, gg, cidades, tab in hist["sedes"].get(chave_h, []):
            s["hist"].append({"ano": ano, "g": gg, "cidades": cidades,
                              "tab": [[l[0]] + l[1:8] + [FASES.get(l[8], "")] for l in tab],
                              "avancaram": [l[0] for l in tab if l[8] >= 2],
                              "melhor": max(tab, key=lambda l: l[8])[0], "melhor_fase": FASES.get(max(l[8] for l in tab), "")})
        s["hist"].sort(key=lambda h: (-h["ano"], h["g"]))

    # times
    T = {}
    for g in grupos:
        for l in g["tab"]:
            k = l[0]
            info = tinfo(k)
            info["g"] = g["g"]
            info["sede"] = g["sede"]
            nf = norm(nome_fpf.get(k, ""))
            hh = sorted(hist_time.get(nf, []), reverse=True) if nf else []
            info["hist"] = [[a, FASES.get(f, "")] for a, f in hh]
            info["jogos"] = [j["id"] for j in J if k in (j["c"], j["f"])]
            T[k] = info

    tv_cont = defaultdict(int)
    for j in J:
        for c in ("YouTube Paulistão", "CazéTV", "Record", "R7", "RecordPlus"):
            if c in j["tv"]:
                tv_cont[c] += 1

    chave = []
    for k in range(1, 17):
        a, b = 2 * k - 1, 2 * k
        chave.append({"p": a, "a": f"1º do Grupo {a}", "b": f"2º do Grupo {b}", "datas": "12 ou 13/01"})
        chave.append({"p": b, "a": f"1º do Grupo {b}", "b": f"2º do Grupo {a}", "datas": "12 ou 13/01"})
    fases_mata = [
        {"fase": "2ª fase", "datas": "12 e 13 de janeiro", "jogos": "32 jogos (P1 a P32)",
         "regra": "1º de um grupo enfrenta o 2º do grupo vizinho (1º do Grupo 1 x 2º do Grupo 2; 1º do Grupo 2 x 2º do Grupo 1, e assim por diante)."},
        {"fase": "3ª fase", "datas": "14 e 15 de janeiro", "jogos": "16 jogos (P33 a P48)", "regra": "Vencedor do P1 x vencedor do P2, P3 x P4..."},
        {"fase": "Oitavas de final", "datas": "16 e 17 de janeiro", "jogos": "8 jogos (P49 a P56)", "regra": "Vencedor do P33 x vencedor do P34..."},
        {"fase": "Quartas de final", "datas": "18 e 19 de janeiro", "jogos": "4 jogos (P57 a P60)", "regra": "Vencedor do P49 x vencedor do P50..."},
        {"fase": "Semifinais", "datas": "21 e 22 de janeiro", "jogos": "2 jogos (P61 e P62)", "regra": "P61: vencedor do P57 x vencedor do P58. P62: vencedor do P59 x vencedor do P60."},
        {"fase": "Final", "datas": "25 de janeiro (aniversário de São Paulo)", "jogos": "1 jogo (P63)", "regra": "Vencedor do P61 x vencedor do P62, no Mercado Livre Arena Pacaembu."},
    ]

    campeoes = [{"ano": int(a), "campeao": v[0], "final": f"{v[2]} {v[1]} {v[3]}"} for a, v in sorted(hist["camp"].items(), reverse=True)]

    datas = sorted({j["d"] for j in J})
    out = {
        "gerado": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).isoformat(timespec="minutes"),
        "edicao": "57ª Copa São Paulo de Futebol Júnior SIL 2027",
        "inicio": "2027-01-02", "fim": "2027-01-25",
        "numeros": {"clubes": len(T), "grupos": len(grupos), "jogos_1a_fase": len(J), "jogos_total": 255,
                    "cidades": len({g["cidade"] for g in grupos}), "sedes": len(sedes)},
        "abertura": next(({"c": j["c"], "f": j["f"], "d": j["d"], "h": j["h"], "est": j["est"], "cid": j["cid"]} for j in J), {}),
        "final": {"d": "2027-01-25", "est": "Mercado Livre Arena Pacaembu", "cid": "São Paulo"},
        "atual_campeao": {"time": "Cruzeiro", "ano": 2026, "vice": "São Paulo", "placar": "2 a 1"},
        "maior_campeao": {"time": "Corinthians", "titulos": 11},
        "campeoes": campeoes,
        "datas": datas,
        "jogos": J,
        "grupos": grupos,
        "times": T,
        "sedes": sorted(sedes.values(), key=lambda s: min(s["grupos"])),
        "chave": chave,
        "fases_mata": fases_mata,
        "tv": {"canais": [
            {"nome": "YouTube (canal Paulistão)", "jogos": tv_cont["YouTube Paulistão"], "tipo": "Internet, de graça"},
            {"nome": "CazéTV", "jogos": tv_cont["CazéTV"], "tipo": "YouTube, de graça (jogos em conjunto com o canal Paulistão)"},
            {"nome": "Record (TV aberta)", "jogos": tv_cont["Record"], "tipo": "TV aberta, com R7 e RecordPlus"},
            {"nome": "RecordPlus e R7", "jogos": tv_cont["RecordPlus"], "tipo": "Internet"}],
            "obs": "Transmissões da tabela oficial da FPF. Podem mudar por pedido das emissoras."},
        "regulamento": [
            "128 clubes em 32 grupos de 4. Todos jogam contra os rivais do grupo uma vez (3 rodadas).",
            "Os 2 primeiros de cada grupo avançam para a 2ª fase. Do mata-mata em diante, jogo único.",
            "Empate no mata-mata vai direto para os pênaltis.",
            "Desempate na 1ª fase: número de vitórias, saldo de gols, gols marcados, menos cartões vermelhos, menos cartões amarelos, confronto direto (só entre 2 clubes) e sorteio.",
            "Cada clube inscreve até 30 atletas, com até 7 estrangeiros, e pode fazer 6 substituições em 3 paradas.",
            "Final em 25 de janeiro de 2027, no Mercado Livre Arena Pacaembu, em São Paulo."],
        "ingressos": {
            "site": "https://fpf.soudaliga.com.br/",
            "itens": [
                "A venda e a retirada de ingressos da Copinha são feitas pela plataforma oficial da Federação Paulista (fpf.soudaliga.com.br). Para comprar ou retirar, é preciso fazer um cadastro.",
                "Um cadastro pode retirar ingressos para até 5 pessoas; os acompanhantes também precisam estar cadastrados.",
                "O ingresso pode ser impresso ou mostrado no celular (QR Code) na entrada.",
                "Os portões abrem de 1h30 a 2h antes de cada jogo.",
                "Pelo regulamento, a cobrança de ingressos nas sedes só acontece com autorização da FPF, e a venda é feita pela empresa contratada pela federação.",
                "Os preços de 2027 ainda não foram divulgados. O TSP atualiza esta aba assim que a FPF anunciar valores e datas de venda."],
            "status": "Preços e início da venda de 2027: em atualização.",
            "faq": [
                ["Onde comprar ingresso da Copinha 2027?", "Só na plataforma oficial da Federação Paulista, fpf.soudaliga.com.br. Desconfie de perfis e sites que vendem ingresso por fora: o canal oficial é a plataforma da federação."],
                ["Quanto custa o ingresso da Copinha 2027?", "A FPF ainda não divulgou os preços de 2027. Em edições recentes, parte dos jogos da 1ª fase teve entrada gratuita com retirada antecipada pela internet. O TSP atualiza esta resposta assim que a federação anunciar."],
                ["Como fazer o cadastro para retirar o ingresso?", "Acesse fpf.soudaliga.com.br, crie a conta com seus dados pessoais e escolha o jogo. O ingresso fica vinculado ao seu cadastro."],
                ["Posso tirar ingresso para amigos e família?", "Sim, até 5 pessoas por cadastro. Os acompanhantes também precisam estar cadastrados na plataforma."],
                ["Tem meia-entrada na Copinha?", "Quando houver cobrança, a meia-entrada vale para quem a lei garante: estudantes, idosos a partir de 60 anos, pessoas com deficiência (e um acompanhante) e jovens de baixa renda com ID Jovem. Leve o documento que comprova o direito."],
                ["Preciso levar documento?", "Sim. O ingresso é nominal ao cadastro: leve um documento oficial com foto e o ingresso impresso ou no celular (QR Code)."],
                ["Que horas abrem os portões?", "De 1h30 a 2h antes de cada jogo. Chegue cedo: em rodadas com dois jogos no mesmo estádio, a fila se forma antes."],
                ["Dá para comprar na bilheteria do estádio?", "A venda oficial é feita pela empresa contratada pela FPF. Se houver bilheteria em alguma sede, a federação e o clube da cidade avisam antes do jogo; o TSP repete o aviso no pré-jogo."],
                ["Como saber se o ingresso acabou?", "A disponibilidade aparece na própria plataforma da FPF. Jogos dos grandes e clássicos regionais costumam esgotar primeiro."]]},
        "fontes": [FONTE_SERVICO, FONTE_TABELA, FONTE_REG],
    }
    (RAIZ / "api").mkdir(exist_ok=True)
    json.dump(out, open(RAIZ / "api" / "copinha.json", "w"), ensure_ascii=False, separators=(",", ":"))
    return out


if __name__ == "__main__":
    o = gerar()
    print(f"OK: api/copinha.json · {len(o['jogos'])} jogos, {len(o['grupos'])} grupos, {len(o['sedes'])} sedes, "
          f"{sum(1 for s in o['sedes'] if s['hist'])} sedes com histórico, {sum(1 for t in o['times'].values() if t['hist'])} times com histórico")
