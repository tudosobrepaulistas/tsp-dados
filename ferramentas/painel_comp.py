#!/usr/bin/env python3
"""Painel das competições (17/12/2026, Thiago): gera api/painel_comp.json para o tema.

- stats: os 12 indicadores (pares complementares) de cada competição, só com jogos concluídos da temporada:
  ambas marcam sim/não, mais/menos de 0,5 gol no 1º tempo, mais/menos de 1,5 / 2,5 / 3,5 gols no jogo e
  mais/menos de 0,5 gol no 2º tempo. Ligas do mundo: chave = slug da página (campeonato-ingles). Competições da base:
  chave = chave da competição (serie_a, paulistao_a1...). 1º e 2º tempo só nos jogos com placar do intervalo.
- paulistas: classificação (ordem alfabética antes do 1º jogo) e rodadas do Paulistão A1, A2, A3 e A4 já divulgados.

Roda sozinho no fim de `tsp.py calcular` e de `ligas.py gerar`; à mão: python3 ferramentas/painel_comp.py
Estatística, nunca aposta.
"""
import json, os, datetime

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAS = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom']


def ler(p, padrao=None):
    try:
        return json.load(open(os.path.join(RAIZ, p)))
    except Exception:
        return padrao


def conta(jogos):
    """jogos: lista de (gc, gf, hc, hf) com hc/hf None quando não há placar do intervalo."""
    s = {k: [0, 0] for k in ('btts', 'ht05', 'o15', 'o25', 'o35', 'st05')}
    for gc, gf, hc, hf in jogos:
        t = gc + gf
        s['btts'][1] += 1; s['btts'][0] += gc > 0 and gf > 0
        for k, lim in (('o15', 1), ('o25', 2), ('o35', 3)):
            s[k][1] += 1; s[k][0] += t > lim
        if hc is not None and hf is not None:
            s['ht05'][1] += 1; s['ht05'][0] += hc + hf > 0
            s['st05'][1] += 1; s['st05'][0] += (t - hc - hf) > 0
    return {'n': len(jogos), 'ind': s}


def stats_ligas(out):
    d = ler('api/ligas.json', {}) or {}
    for slug, l in (d.get('ligas') or {}).items():
        js = []
        for r in (l.get('rodadas') or {}).values():
            for j in r:
                if j.get('placar'):
                    iv = j.get('intervalo') or [None, None]
                    js.append((j['placar'][0], j['placar'][1], iv[0], iv[1]))
        if js:
            out[slug] = dict(conta(js), nome=l.get('nome', slug))


def jogos_comp(chave):
    d = ler(f'dados/jogos/{chave}.json', [])
    return d if isinstance(d, list) else (d or {}).get('jogos', [])


def stats_base(out, comps):
    for c in comps:
        ch = c.get('chave')
        js = []
        for j in jogos_comp(ch):
            if j.get('status') != 'encerrado' or j.get('gols_casa') is None:
                continue
            gc, gf = int(j['gols_casa']), int(j['gols_fora'])
            iv = j.get('placar_intervalo') or j.get('intervalo')
            hc = hf = None
            if isinstance(iv, (list, tuple)) and len(iv) == 2:
                hc, hf = int(iv[0]), int(iv[1])
            elif isinstance(iv, str) and 'x' in iv:
                a, b = iv.lower().split('x', 1); hc, hf = int(a), int(b)
            else:  # gols com minuto em todos: dá para saber o 1º tempo
                gl = j.get('gols') or []
                if gl and len(gl) == gc + gf and all(str(g.get('minuto', '')).strip() for g in gl):
                    def m(g):
                        x = str(g['minuto']).split('+')[0].strip().rstrip("'")
                        return int(x) if x.isdigit() else 999
                    if all(m(g) != 999 for g in gl):
                        pt = [g for g in gl if m(g) <= 45 and not (str(g['minuto']).startswith('45+') and g.get('tempo') == 2)]
                        hc = sum(1 for g in pt if (g.get('lado') == 'casa') != (g.get('tipo') == 'contra'))
                        hf = len(pt) - hc
            js.append((gc, gf, hc, hf))
        if js:
            out[ch] = dict(conta(js), nome=c.get('nome', ch))


def paulistas(comps, times):
    out = {}
    for c in comps:
        ch = c.get('chave', '')
        if ch not in ('paulistao_a1', 'paulistao_a2', 'paulistao_a3', 'paulistao_a4'):
            continue
        js = jogos_comp(ch)
        if not js:
            continue
        nome = lambda k: (times.get(k) or {}).get('nome', k)
        slug = lambda k: (times.get(k) or {}).get('slug_tsp', '')
        tab = {}
        for j in js:
            for k in (j['casa'], j['fora']):
                tab.setdefault(k, dict(time=nome(k), slug=slug(k), p=0, j=0, v=0, e=0, d=0, gp=0, gc=0))
            if j.get('status') == 'encerrado' and j.get('gols_casa') is not None:
                a, b = int(j['gols_casa']), int(j['gols_fora'])
                for k, x, y in ((j['casa'], a, b), (j['fora'], b, a)):
                    r = tab[k]; r['j'] += 1; r['gp'] += x; r['gc'] += y
                    if x > y: r['v'] += 1; r['p'] += 3
                    elif x == y: r['e'] += 1; r['p'] += 1
                    else: r['d'] += 1
        L = list(tab.values())
        jogou = any(r['j'] for r in L)
        if jogou:
            L.sort(key=lambda r: (-r['p'], -r['v'], -(r['gp'] - r['gc']), -r['gp'], r['time']))
        else:
            import unicodedata
            L.sort(key=lambda r: unicodedata.normalize('NFD', r['time']).encode('ascii', 'ignore').decode().lower())
        # 27/12/2026 (Thiago): Paulistão A4 2027 em 2 grupos (Grupo 1 e Grupo 2): uma tabela por grupo, cada uma em ordem própria
        gr_de = {}
        for j in js:
            if j.get('grupo'):
                gr_de[j['casa']] = gr_de[j['fora']] = str(j['grupo'])
        grupos = []
        if gr_de:
            for g in sorted(set(gr_de.values())):
                grupos.append(dict(nome='Grupo ' + (g.zfill(2) if g.isdigit() else g), chave=g, tabela=[r for r in L if gr_de.get(next(k for k, v in tab.items() if v is r)) == g]))
        rod = {}
        for j in sorted(js, key=lambda x: x['data']):
            dt = datetime.datetime.fromisoformat(j['data'])
            rod.setdefault(str(j.get('rodada') or ''), []).append(dict(
                id=j.get('id'), data=dt.strftime('%d/%m'), dia=DIAS[dt.weekday()], hora='' if j.get('sem_hora') else dt.strftime('%Hh%M'),
                casa=nome(j['casa']), fora=nome(j['fora']), sc=slug(j['casa']), sf=slug(j['fora']), ic=(times.get(j['casa']) or {}).get('id'), if_=(times.get(j['fora']) or {}).get('id'),
                gc=j.get('gols_casa'), gf=j.get('gols_fora'), status=j.get('status'), estadio=j.get('estadio') or '', g=str(j.get('grupo') or '')))
        chaves = sorted(rod, key=lambda x: int(x) if x.isdigit() else 999)
        atual = next((r for r in chaves if any(g['status'] != 'encerrado' for g in rod[r])), chaves[-1] if chaves else '')
        out[ch] = dict(nome=c.get('nome', ch), temporada=c.get('temporada'), ordem='classificacao' if jogou else 'alfabetica',
                       tabela=L, rodadas={k: rod[k] for k in chaves}, atual=atual, inicio=c.get('inicio', ''),
                       fonte=c.get('fonte_calendario', ''))
        if grupos:
            out[ch]['grupos'] = grupos
    return out


def gerar():
    cp = ler('dados/competicoes.json', {}) or {}
    comps = cp if isinstance(cp, list) else cp.get('competicoes', [])
    times = ler('dados/times.json', {}) or {}
    st = {}
    stats_ligas(st)
    stats_base(st, comps)
    out = dict(gerado=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), stats=st, paulistas=paulistas(comps, times))
    os.makedirs(os.path.join(RAIZ, 'api'), exist_ok=True)
    json.dump(out, open(os.path.join(RAIZ, 'api', 'painel_comp.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    return out


if __name__ == '__main__':
    o = gerar()
    print('stats:', ', '.join(f"{k} ({v['n']} jogos)" for k, v in o['stats'].items()))
    print('paulistas:', ', '.join(f"{k} ({len(v['tabela'])} times, {len(v['rodadas'])} rodadas, ordem {v['ordem']})" for k, v in o['paulistas'].items()))
