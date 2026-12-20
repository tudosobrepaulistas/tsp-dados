#!/usr/bin/env python3
"""Coletivas e entrevistas em vídeo: 1 matéria geral + 4 desdobramentos (13/12/2026, regra do Thiago).

Todo vídeo de coletiva ou entrevista do canal oficial de um clube rende PELO MENOS 5 matérias:
  1. a GERAL sobre o vídeo (tipo "video", título terminado em "assista"): publica direto, foto = print do vídeo;
  2-5. QUATRO DESDOBRAMENTOS, cada um com um tema diferente tirado da fala (tipo "coletiva" + "desdobramento"):
     ficam em RASCUNHO com horário marcado; um redator revisa texto e aspas e clica em Publicar: a matéria
     fica AGENDADA sozinha para o horário marcado (plugin TSP Máquina 2.0.0).

Agenda dos 4 desdobramentos (a partir do dia seguinte ao vídeo):
  - "2+2": 2 no dia seguinte e 2 no outro dia, 10h entre as do mesmo dia (08h e 18h);
  - "1x4": 1 por dia nos 4 dias seguintes, sempre 18h ou mais entre uma e outra (todas às 10h).
  - "2d" (20/12/2026, Thiago: "mais profundidade nas coletivas e matérias agendadas para os próximos dias, de 2 em 2 dias"):
    5 desdobramentos, 1 a cada 2 dias (10h), começando 2 dias depois da coletiva.
  Padrão (`auto`): "2+2" se o clube joga nos próximos 4 dias (a fala esfria rápido), senão "2d".
  GERAL com profundidade: quem é (idade, carreira, números com fonte), o que disse em cada tema (H2 em forma de pergunta),
  contexto do clube (grupo, datas, próximos jogos da base), aspas só da transcrição, links internos.

Fotos: prints do próprio vídeo (YouTube gera quadros do vídeo em 1280x720): geral = maxresdefault,
desdobramentos = maxres1, maxres2, maxres3 (o 4º repete um quadro: a miniatura e o sddefault costumam ser ARTE do clube, que não vale como foto). Crédito: "Foto: Divulgação/<Clube> (reprodução do vídeo oficial)".

Aspas: só da transcrição do vídeo lida no navegador (painel "Transcrição" do YouTube), gravada antes em
maquina/transcricoes/<ID>.txt (`coletivas.py transcricao ID < arquivo`). É legenda automática: corrija só pontuação e
maiúsculas; palavra duvidosa = paráfrase fora das aspas. O Chefe de Redação confere as aspas contra esse arquivo.

Uso:
  python3 ferramentas/coletivas.py plano VIDEO_ID --clube SLUG [--plano auto|2+2|1x4|2d] [--desde AAAA-MM-DD]
  python3 ferramentas/coletivas.py transcricao VIDEO_ID  (lê o texto da transcrição pela entrada padrão)
"""
import datetime
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BR = datetime.timezone(datetime.timedelta(hours=-3))
TRANS = RAIZ / "maquina" / "transcricoes"
FOTOS = ["maxresdefault", "maxres1", "maxres2", "maxres3"]


def opc(a, k, padrao=""):
    return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else padrao


def joga_em_breve(slug, dias=4):
    try:
        d = json.loads((RAIZ / "api" / "tsp.json").read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return False
    ids = {int(k) for k, t in d.get("times", {}).items() if t.get("slug_tsp") == slug}
    agora = datetime.datetime.now(BR).timestamp()
    return any(g["fixture"]["timestamp"] > agora and g["fixture"]["timestamp"] < agora + dias * 86400
               and (g["teams"]["home"]["id"] in ids or g["teams"]["away"]["id"] in ids) for g in d.get("jogos", []))


def horarios(slug, plano, desde=None):
    """Os 4 horários dos desdobramentos. O minuto varia por clube para não bater com outro clube no mesmo horário."""
    m = int(hashlib.md5(slug.encode()).hexdigest(), 16) % 50 + 5
    d0 = desde or (datetime.datetime.now(BR) + datetime.timedelta(days=1)).date()
    dia = lambda n, h: datetime.datetime(d0.year, d0.month, d0.day, h, m, tzinfo=BR) + datetime.timedelta(days=n)  # noqa: E731
    if plano == "2+2":
        hs = [dia(0, 8), dia(0, 18), dia(1, 8), dia(1, 18)]          # 10h entre as do mesmo dia
    elif plano == "2d":
        hs = [dia(1 + 2 * k, 10) for k in range(5)]                  # 1 a cada 2 dias
    else:
        hs = [dia(0, 10), dia(1, 10), dia(2, 10), dia(3, 10)]        # 24h entre uma e outra (mínimo 18h)
    for a, b in zip(hs, hs[1:]):
        gap = (b - a).total_seconds() / 3600
        assert gap >= (10 if a.date() == b.date() else 14 if plano == "2+2" else 18), (a, b)
    return [h.strftime("%Y-%m-%d %H:%M") for h in hs]


def foto_ok(vid, nome):
    try:
        r = urllib.request.urlopen(urllib.request.Request(f"https://i.ytimg.com/vi/{vid}/{nome}.jpg", method="HEAD"), timeout=15)
        return r.status == 200
    except Exception:  # noqa: BLE001
        return False


def cmd_plano(a):
    vid, slug = a[0], opc(a, "--clube")
    if not slug:
        raise SystemExit("ERRO: --clube SLUG")
    plano = opc(a, "--plano", "auto")
    if plano == "auto":
        plano = "2+2" if joga_em_breve(slug) else "2d"
    desde = datetime.date.fromisoformat(opc(a, "--desde")) if opc(a, "--desde") else None
    hs = horarios(slug, plano, desde)
    fotos = [f for f in FOTOS if foto_ok(vid, f)]
    tem_trans = (TRANS / f"{vid}.txt").exists()
    print(f"Vídeo {vid} · clube {slug} · plano {plano} ({'clube joga nos próximos 4 dias' if plano == '2+2' else '1 a cada 2 dias' if plano == '2d' else '1 por dia'})")
    print(f"Transcrição: {'OK em maquina/transcricoes/' + vid + '.txt' if tem_trans else 'FALTA: leia o painel Transcrição do YouTube no navegador e grave com `coletivas.py transcricao ' + vid + '`'}")
    print("1. GERAL (publica direto): tipo video, título terminado em 'assista', foto " + (f"https://i.ytimg.com/vi/{vid}/{fotos[0]}.jpg" if fotos else "?"))
    quadros = [f for f in fotos if f.startswith("maxres") and f != "maxresdefault"] or fotos
    for n, (h, f) in enumerate(zip(hs, quadros * 2), start=2):
        print(f"{n}. DESDOBRAMENTO (rascunho, revisão humana, agenda {h}): foto https://i.ytimg.com/vi/{vid}/{f}.jpg · "
              f"\"desdobramento\": {{\"video\": \"{vid}\", \"n\": {n}, \"agendar_em\": \"{h}\"}}")
    print("Crédito das fotos: 'Foto: Divulgação/<Clube> (reprodução do vídeo oficial)'. Abra cada quadro antes (Read): arte/capa não vale. Temas diferentes em cada desdobramento.")


def cmd_transcricao(a):
    vid = a[0]
    txt = sys.stdin.read().strip()
    if len(txt) < 80:
        raise SystemExit("ERRO: transcrição vazia ou curta demais")
    TRANS.mkdir(parents=True, exist_ok=True)
    (TRANS / f"{vid}.txt").write_text(f"# Transcrição automática do YouTube (painel Transcrição), vídeo https://www.youtube.com/watch?v={vid}\n"
                                      f"# lida em {datetime.datetime.now(BR):%d/%m/%Y %H:%M}\n\n{txt}\n", encoding="utf-8")
    print(f"OK: maquina/transcricoes/{vid}.txt ({len(txt)} letras)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"plano": cmd_plano, "transcricao": cmd_transcricao}.get(cmd, lambda a: print(__doc__))(sys.argv[2:])
