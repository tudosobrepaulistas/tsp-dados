#!/usr/bin/env python3
"""Links das transmissões da Federação Paulista no YouTube (canal Paulistão, @paulistao) — regra 18 do CLAUDE.md.

  python3 ferramentas/youtube_fpf.py listar            ao vivo e programados (com link), mais os jogos completos recentes
  python3 ferramentas/youtube_fpf.py achar "Santos" "Mauaense"   link do jogo entre os dois clubes (ou nada)

Lê só a página pública de transmissões do canal (1 página por chamada). Use o link no lide e no "Onde assistir".
"""
import json
import re
import sys
import unicodedata
import urllib.request

CANAL = "https://www.youtube.com/@paulistao/streams"


def norm(s):
    s = unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def videos(url=None, paginas=None):
    req = urllib.request.Request(url or CANAL, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "pt-BR",
                                                 "Cookie": "CONSENT=YES+1; SOCS=CAI"})
    h = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", h)
    if not m:
        raise SystemExit("ERRO: não consegui ler a página do canal")
    out = []

    def walk(o):
        if isinstance(o, dict):
            if "lockupViewModel" in o:
                v = o["lockupViewModel"]
                s = json.dumps(v, ensure_ascii=False)
                t = re.search(r'"title": \{"content": "(.*?)"', s)
                tag = "ao vivo" if '"LIVE' in s or "_LIVE" in s else ("programado" if "UPCOMING" in s else "")
                if v.get("contentId") and t:
                    out.append({"id": v["contentId"], "titulo": t.group(1), "situacao": tag,
                                "link": "https://www.youtube.com/watch?v=" + v["contentId"]})
            for x in o.values():
                walk(x)
        elif isinstance(o, list):
            for x in o:
                walk(x)

    dados = json.loads(m.group(1))
    walk(dados)
    # 02/01/2027 (Thiago: "todos os pré-jogos com o link oficial da transmissão"): a página mostra só 30 transmissões;
    # as demais vêm quando se rola a página (mesma lista pública do canal). Até PAGINAS_MAX páginas.
    chave = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', h)
    ver = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', h)
    tok = _token(dados)
    pag = 0
    while tok and chave and ver and pag < (PAGINAS_MAX if paginas is None else paginas):
        pag += 1
        corpo = json.dumps({"context": {"client": {"clientName": "WEB", "clientVersion": ver.group(1), "hl": "pt", "gl": "BR"}},
                            "continuation": tok}).encode()
        r = urllib.request.Request("https://www.youtube.com/youtubei/v1/browse?key=" + chave.group(1), data=corpo,
                                   headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
        try:
            d = json.loads(urllib.request.urlopen(r, timeout=25).read().decode("utf-8", "ignore"))
        except Exception:  # noqa: BLE001
            break
        walk(d)
        tok = _token(d)
    return out


PAGINAS_MAX = 25


def _token(o):
    if isinstance(o, dict):
        c = o.get("continuationCommand")
        if isinstance(c, dict) and c.get("token"):
            return c["token"]
        for x in o.values():
            t = _token(x)
            if t:
                return t
    elif isinstance(o, list):
        for x in o:
            t = _token(x)
            if t:
                return t
    return None


def achar(a, b):
    a, b = norm(a), norm(b)
    for v in videos():
        t = norm(v["titulo"])
        if a in t and b in t and "melhores momentos" not in t:
            return v
    return None


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("listar", "achar"):
        raise SystemExit(__doc__)
    if sys.argv[1] == "listar":
        for v in videos():
            print(f"{v['situacao'] or '-':10} {v['link']}  {v['titulo']}")
    else:
        v = achar(sys.argv[2], sys.argv[3])
        print(f"{v['link']}  {v['titulo']} ({v['situacao'] or 'gravado'})" if v else "nenhum vídeo do canal Paulistão para esse jogo")


if __name__ == "__main__":
    main()
