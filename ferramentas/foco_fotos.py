#!/usr/bin/env python3
"""Foco das fotos (13/12/2026, Thiago: "jamais uma foto que tem uma cabeça pode enquadrar assim").

Acha o rosto na foto de destaque das matérias recentes e grava o ponto em api/foco_fotos.json
({"fotos": {"<id da mídia>": [x%, y%]}}; null = sem rosto). O tema (1.29.5+) usa esse ponto para
enquadrar a foto nos cards (object-position), com o rosto na parte de cima, longe do título.

  python3 ferramentas/foco_fotos.py [--n 100] [--refazer]
Depois: commit/push e /wp-admin/?tsp_reler=foco_fotos.json
"""
import json, os, sys, urllib.request, urllib.parse, argparse
import numpy as np, cv2

AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(AQUI, '..', 'api', 'foco_fotos.json')
SITE = 'https://tudosobrepaulista.com.br/wp-json/wp/v2'
UA = {'User-Agent': 'Mozilla/5.0 (TSP foco)'}
import threading
_TL = threading.local()


def casc():
    # um par de detectores por linha de execução (o detector do OpenCV não pode ser dividido entre threads)
    if not hasattr(_TL, 'c'):
        _TL.c = [cv2.CascadeClassifier(os.path.join(AQUI, 'modelos', f'haarcascade_{n}.xml')) for n in ('frontalface_default', 'profileface')]
    return _TL.c


def pega(url, binario=False):
    with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(url, safe=':/?=&%#'), headers=UA), timeout=30) as r:
        b = r.read()
    return b if binario else json.loads(b)


def rosto(img):
    h, w = img.shape[:2]
    esc = 900 / max(h, w) if max(h, w) > 900 else 1
    if esc != 1:
        img = cv2.resize(img, (int(w * esc), int(h * esc)), interpolation=cv2.INTER_AREA)
    g = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    gh, gw = g.shape
    minimo = max(24, int(min(gh, gw) * 0.06))
    achados = []
    for i, c in enumerate(casc()):
        for flip in ((False, True) if i == 1 else (False,)):
            gg = cv2.flip(g, 1) if flip else g
            for (x, y, fw, fh) in c.detectMultiScale(gg, 1.1, 6, minSize=(minimo, minimo)):
                if flip:
                    x = gw - x - fw
                achados.append((fw * fh, x + fw / 2, y + fh / 2, fh))
    if not achados:
        return None
    # Vários rostos de tamanho parecido (lance com várias jogadoras): centro na média e altura da cabeça mais alta,
    # para nenhuma cabeça ficar cortada.
    maior = max(a[0] for a in achados)
    bons = [a for a in achados if a[0] >= 0.4 * maior]
    cx = sum(a[1] for a in bons) / len(bons)
    alto = min(bons, key=lambda a: a[2])  # rosto mais alto da foto
    # [x do centro, y do rosto mais alto, altura do rosto] em % da foto: o tema usa a altura para nunca cortar o topo da cabeça
    return [round(100 * cx / gw, 1), round(100 * alto[2] / gh, 1), round(100 * alto[3] / gh, 1)]


def main():
    from concurrent.futures import ThreadPoolExecutor
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=100)
    ap.add_argument('--refazer', action='store_true')
    a = ap.parse_args()
    d = json.load(open(ARQ)) if os.path.exists(ARQ) else {'_leia': __doc__.strip().split('\n')[0], 'fotos': {}}
    fotos = d.setdefault('fotos', {})
    manual = set(d.get('manual', []))
    # URLs das fotos de 100 em 100 matérias (com _embed), sem uma chamada por foto
    alvos, pag = {}, 1
    while len(alvos) < a.n:
        try:
            lote = pega(f'{SITE}/materia?per_page=100&page={pag}&_fields=id,featured_media,_links,_embedded&_embed=wp:featuredmedia')
        except Exception as e:
            print('parou na página', pag, e, file=sys.stderr)
            break
        if not lote:
            break
        for x in lote:
            mid = x.get('featured_media')
            emb = ((x.get('_embedded') or {}).get('wp:featuredmedia') or [{}])[0]
            if not mid or not emb.get('source_url'):
                continue
            tam = (emb.get('media_details') or {}).get('sizes') or {}
            alvos[str(mid)] = (tam.get('large') or tam.get('medium_large') or {}).get('source_url') or emb['source_url']
        pag += 1
    fila = [(k, u) for k, u in list(alvos.items())[:a.n] if k not in manual and (a.refazer or k not in fotos)]

    def um(item):
        k, u = item
        try:
            img = cv2.imdecode(np.frombuffer(pega(u, True), np.uint8), cv2.IMREAD_COLOR)
            if img is None or min(img.shape[:2]) < 60:
                return k, None, None
            return k, rosto(img), None
        except Exception as e:
            return k, None, str(e)

    novos = 0
    with ThreadPoolExecutor(8) as ex:
        for k, r, err in ex.map(um, fila):
            if err:
                print('pulou', k, err, file=sys.stderr)
                continue
            fotos[k] = r
            novos += 1
            if novos % 100 == 0:
                json.dump(d, open(ARQ, 'w'), ensure_ascii=False, indent=0)
                print('...', novos, flush=True)
    json.dump(d, open(ARQ, 'w'), ensure_ascii=False, indent=0)
    com = sum(1 for v in fotos.values() if v)
    print(f'OK: {novos} fotos analisadas; {com} com rosto de {len(fotos)} no arquivo')


if __name__ == '__main__':
    main()
