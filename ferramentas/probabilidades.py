#!/usr/bin/env python3
"""Probabilidades de um jogo da Central das ligas (mesma conta do painel do site, tema 1.34+).

Modelo de Dixon-Coles (método-base do mercado, tema 1.37.0): ataque e defesa de cada time com todos os jogos
dele (casa e fora), peso maior para os recentes, vantagem de casa medida na liga e correção de placares baixos. Só jogos registrados pelo TSP (recorte, regra 16).
Estatística pura: nunca odd, aposta, palpite, mercado ou casa de apostas (regra 33).

Uso:
  python3 ferramentas/probabilidades.py jogo --liga campeonato-ingles --casa Arsenal --fora "Manchester United" [--n 10] [--html]
  python3 ferramentas/probabilidades.py proximos --liga campeonato-ingles [--n 10]   # lista os próximos com 3 destaques
A saída --html é o bloco pronto para colar na matéria de onde assistir (seção "Probabilidades do jogo").
"""
import argparse, json, math, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = 3
WG = 'https://chat.whatsapp.com/JA4aMdvP43R7rdVKgFyen6'
IND = [('v', 'Vitória do mandante'), ('e', 'Empate'), ('d', 'Vitória do visitante'), ('1x', 'Mandante vence ou empata'),
       ('x2', 'Visitante vence ou empata'), ('12', 'Jogo com vencedor'), ('btts', 'Ambas marcam'), ('o05', 'Mais de 0,5 gol'),
       ('o15', 'Mais de 1,5 gol'), ('o25', 'Mais de 2,5 gols'), ('o35', 'Mais de 3,5 gols'), ('u25', 'Menos de 2,5 gols'),
       ('ht05', 'Gol no 1º tempo'), ('ht15', 'Mais de 1,5 gol no 1º tempo'), ('mm', 'Mandante marca'), ('vm', 'Visitante marca'),
       ('mcs', 'Mandante não sofre gol'), ('vcs', 'Visitante não sofre gol'), ('esc', 'Mais de 9,5 escanteios'), ('car', 'Mais de 4,5 cartões')]


def media(a):
    return sum(a) / len(a) if a else None


def poi(l, k):
    return math.exp(-l) * l ** k / math.factorial(k)


# Probabilidade TSP (18/12/2026, Thiago): média ponderada de 5 leituras (igual ao painel, tema 1.42.0)
PESOS = dict(cf=5, ge=4, u5cf=3, u5ge=2, mod=6)
K_FREQ = 3
BLEND = ['v', 'e', 'd', 'btts', 'o05', 'o15', 'o25', 'o35', 'ht05', 'ht15', 'mm', 'vm', 'esc', 'car']
_N = lambda f: (lambda g: None if g['ht'] is None else f(g))
FREQ = {
    'v': (lambda g: g['gp'] > g['gs'], lambda g: g['gp'] < g['gs']), 'e': (lambda g: g['gp'] == g['gs'],) * 2,
    'd': (lambda g: g['gp'] < g['gs'], lambda g: g['gp'] > g['gs']), 'btts': (lambda g: g['gp'] > 0 and g['gs'] > 0,) * 2,
    'o05': (lambda g: g['gp'] + g['gs'] > 0,) * 2, 'o15': (lambda g: g['gp'] + g['gs'] > 1,) * 2,
    'o25': (lambda g: g['gp'] + g['gs'] > 2,) * 2, 'o35': (lambda g: g['gp'] + g['gs'] > 3,) * 2,
    'ht05': (_N(lambda g: g['ht'] > 0),) * 2, 'ht15': (_N(lambda g: g['ht'] > 1),) * 2,
    'mm': (lambda g: g['gp'] > 0, lambda g: g['gs'] > 0), 'vm': (lambda g: g['gs'] > 0, lambda g: g['gp'] > 0),
    'esc': (lambda g: None if g['esc'] is None else g['esc'] > 9.5,) * 2, 'car': (lambda g: None if g['car'] is None else g['car'] > 4.5,) * 2,
}


def fr(lista, fn):
    s = n = 0
    for g in lista:
        r = fn(g)
        if r is None:
            continue
        n += 1; s += bool(r)
    return (s, n)


def tau(x, y, lh, la, r):
    if x == 0 and y == 0: return 1 - lh * la * r
    if x == 0 and y == 1: return 1 + lh * r
    if x == 1 and y == 0: return 1 + la * r
    if x == 1 and y == 1: return 1 - r
    return 1


def pc(x):
    return max(1, min(99, round(100 * x)))


class Liga:
    def __init__(self, chave):
        d = json.load(open(os.path.join(RAIZ, 'api', 'ligas.json')))['ligas']
        if chave not in d:
            sys.exit('liga não encontrada: ' + chave + ' (há: ' + ', '.join(d) + ')')
        l = d[chave]
        self.nome = l.get('nome', chave)
        J = []
        for r in l['rodadas'].values():
            for j in r:
                if j.get('placar'):
                    J.append(dict(d=j.get('data') or '', c=j['casa'], f=j['fora'], gc=j['placar'][0], gf=j['placar'][1],
                                  hc=j['intervalo'][0] if j.get('intervalo') else None, hf=j['intervalo'][1] if j.get('intervalo') else None,
                                  esc=sum(j['escanteios']) if j.get('escanteios') else None, car=sum(j['cartoes']) if j.get('cartoes') else None))
        J.sort(key=lambda j: j['d'])
        self.J = J
        self.prox = [j for r in l['rodadas'].values() for j in r if not j.get('placar')]
        self.h = media([j['gc'] for j in J]) or 1.4
        self.a = media([j['gf'] for j in J]) or 1.1
        ht = [j for j in J if j['hc'] is not None]
        self.ht = (sum(j['hc'] + j['hf'] for j in ht) / max(1, sum(j['gc'] + j['gf'] for j in ht))) if ht else 0.44
        self.esc = media([j['esc'] for j in J if j['esc'] is not None]) or 10
        self.car = media([j['car'] for j in J if j['car'] is not None]) or 4.5
        Lh = [dict(gp=j['gc'], gs=j['gf'], ht=None if j['hc'] is None else j['hc'] + j['hf'], esc=j['esc'], car=j['car']) for j in J]
        self.basee = {}
        for idx in BLEND:
            r = fr(Lh, FREQ[idx][0]); self.basee[idx] = r[0] / r[1] if r[1] else 0.5
        self.base = self.modelo('__c', '__f', 38)['p']
        for idx in BLEND:
            self.base[idx] = self.basee[idx]

    def jogos(self, time, lado, n):
        out = []
        for j in reversed(self.J):
            if len(out) >= n:
                break
            ht = None if j['hc'] is None else j['hc'] + j['hf']
            if lado == 'casa' and j['c'] == time:
                out.append(dict(gp=j['gc'], gs=j['gf'], ht=ht, esc=j['esc'], car=j['car'], d=j['d'], adv=j['f'], pl=f"{j['gc']}x{j['gf']}", casa=True))
            if lado in ('fora', 'todos') and j['f'] == time:
                out.append(dict(gp=j['gf'], gs=j['gc'], ht=ht, esc=j['esc'], car=j['car'], d=j['d'], adv=j['c'], pl=f"{j['gc']}x{j['gf']}", casa=False))
            elif lado == 'todos' and j['c'] == time:
                out.append(dict(gp=j['gc'], gs=j['gf'], ht=ht, esc=j['esc'], car=j['car'], d=j['d'], adv=j['f'], pl=f"{j['gc']}x{j['gf']}", casa=True))
        return out

    def ajuste(self, N):
        """Dixon-Coles (igual ao painel, tema 1.37.0): ataque/defesa de cada time com todos os jogos dele (casa e fora),
        peso maior para os recentes (meia-vida 150 dias), vantagem de casa medida na liga e rho para placares baixos."""
        if not hasattr(self, '_fits'):
            self._fits = {}
        if N in self._fits:
            return self._fits[N]
        import datetime as dt
        conta, usa = {}, []
        for j in reversed(self.J):
            nc, nf = conta.get(j['c'], 0), conta.get(j['f'], 0)
            if nc < N or nf < N:
                usa.append(j)
            conta[j['c']] = nc + 1; conta[j['f']] = nf + 1
        times = sorted({j['c'] for j in usa} | {j['f'] for j in usa})
        a = {t: 1.0 for t in times}; d = {t: 1.0 for t in times}
        hoje = dt.date.fromisoformat(self.J[-1]['d']) if self.J else dt.date.today()
        w = [0.5 ** (max(0, (hoje - dt.date.fromisoformat(j['d'])).days) / 150) for j in usa]
        c, H, K2 = self.a, self.h / self.a, 2
        for _ in range(60):
            pr = K2 * c * math.sqrt(H)
            na = {t: pr for t in times}; da = dict(na); nd = dict(na); dd = dict(na)
            for j, W in zip(usa, w):
                na[j['c']] += W * j['gc']; da[j['c']] += W * c * H * d[j['f']]
                na[j['f']] += W * j['gf']; da[j['f']] += W * c * d[j['c']]
                nd[j['f']] += W * j['gc']; dd[j['f']] += W * c * H * a[j['c']]
                nd[j['c']] += W * j['gf']; dd[j['c']] += W * c * a[j['f']]
            for t in times:
                a[t] = na[t] / da[t]; d[t] = nd[t] / dd[t]
            ga = math.exp(sum(math.log(a[t]) for t in times) / len(times)); gd = math.exp(sum(math.log(d[t]) for t in times) / len(times))
            for t in times:
                a[t] /= ga; d[t] /= gd
            sh = sum(W * j['gc'] for j, W in zip(usa, w)); eh = sum(W * a[j['c']] * d[j['f']] for j, W in zip(usa, w))
            sa = sum(W * j['gf'] for j, W in zip(usa, w)); ea = sum(W * a[j['f']] * d[j['c']] for j, W in zip(usa, w))
            if ea > 0 and eh > 0 and sa > 0:
                c = sa / ea; H = (sh / eh) / c
        melhor, rho = -1e18, 0.0
        for k in range(31):
            r = -0.2 + k * 0.01; ll = 0
            for j, W in zip(usa, w):
                t = tau(j['gc'], j['gf'], c * H * a[j['c']] * d[j['f']], c * a[j['f']] * d[j['c']], r)
                ll += W * math.log(t) if t > 0 else -1e9
            if ll > melhor:
                melhor, rho = ll, round(r, 2)
        self._fits[N] = dict(a=a, d=d, c=c, H=H, rho=rho, n=len(usa))
        return self._fits[N]

    def modelo(self, casa, fora, n):
        F = self.ajuste(n or 38)
        aH, dH, aA, dA = F['a'].get(casa, 1), F['d'].get(casa, 1), F['a'].get(fora, 1), F['d'].get(fora, 1)
        lh, la = F['c'] * F['H'] * aH * dA, F['c'] * aA * dH
        M = [[max(0.0, poi(lh, i) * poi(la, k) * tau(i, k, lh, la, F['rho'])) for k in range(11)] for i in range(11)]
        tot = sum(map(sum, M)); M = [[x / tot for x in row] for row in M]
        soma = lambda fn: sum(M[i][k] for i in range(11) for k in range(11) if fn(i, k))
        enc = lambda s, m, lg: (s + 3 * lg) / (m + 3)
        hc, af = self.jogos(casa, 'casa', n), self.jogos(fora, 'fora', n)
        lht = (lh + la) * self.ht
        eH = [g['esc'] for g in hc if g['esc'] is not None]; eA = [g['esc'] for g in af if g['esc'] is not None]
        cH = [g['car'] for g in hc if g['car'] is not None]; cA = [g['car'] for g in af if g['car'] is not None]
        lesc = (enc(sum(eH), len(eH), self.esc) + enc(sum(eA), len(eA), self.esc)) / 2
        lcar = (enc(sum(cH), len(cH), self.car) + enc(sum(cA), len(cA), self.car)) / 2
        mais = lambda l, x: 1 - sum(poi(l, q) for q in range(x + 1))
        p0h, p0a = soma(lambda i, k: i == 0), soma(lambda i, k: k == 0)
        p = dict(v=soma(lambda x, y: x > y), e=soma(lambda x, y: x == y), d=soma(lambda x, y: x < y),
                 btts=soma(lambda x, y: x > 0 and y > 0), o05=soma(lambda x, y: x + y > 0), o15=soma(lambda x, y: x + y > 1),
                 o25=soma(lambda x, y: x + y > 2), o35=soma(lambda x, y: x + y > 3), mm=1 - p0h, vm=1 - p0a,
                 mcs=p0a, vcs=p0h, ht05=1 - poi(lht, 0), ht15=mais(lht, 1), esc=mais(lesc, 9), car=mais(lcar, 4))
        p['1x'] = p['v'] + p['e']; p['x2'] = p['d'] + p['e']; p['12'] = p['v'] + p['d']; p['u25'] = 1 - p['o25']
        pl = sorted(((i, k, M[i][k]) for i in range(6) for k in range(6)), key=lambda z: -z[2])[:3]
        pm = dict(p); comp = {}
        if not casa.startswith('__'):
            gA, gB = self.jogos(casa, 'todos', n or 38), self.jogos(fora, 'todos', n or 38)
            jan = [('Casa/fora', PESOS['cf'], hc, af), ('Geral', PESOS['ge'], gA, gB),
                   ('Últimos 5 casa/fora', PESOS['u5cf'], self.jogos(casa, 'casa', 5), self.jogos(fora, 'fora', 5)),
                   ('Últimos 5 geral', PESOS['u5ge'], self.jogos(casa, 'todos', 5), self.jogos(fora, 'todos', 5))]
            for idx in BLEND:
                fa, fb = FREQ[idx]
                linhas, soma, pes, falta = [], 0.0, 0, False
                for nome, w, la_, lb_ in jan:
                    ra, rb = fr(la_, fa), fr(lb_, fb)
                    if ra[1] < len(la_) or rb[1] < len(lb_) or not (ra[1] + rb[1]):
                        falta = True; continue
                    pr = (ra[0] + rb[0] + K_FREQ * self.basee[idx]) / (ra[1] + rb[1] + K_FREQ)
                    linhas.append((nome, w, ra, rb, pr)); soma += w * pr; pes += w
                linhas.append(('Gols esperados (modelo)', PESOS['mod'], None, None, pm[idx])); soma += PESOS['mod'] * pm[idx]; pes += PESOS['mod']
                comp[idx] = dict(linhas=linhas, falta=falta, p=soma / pes)
                if not falta:
                    p[idx] = soma / pes
            t = p['v'] + p['e'] + p['d']; p['v'] /= t; p['e'] /= t; p['d'] /= t
            p['o15'] = min(p['o15'], p['o05']); p['o25'] = min(p['o25'], p['o15']); p['o35'] = min(p['o35'], p['o25']); p['ht15'] = min(p['ht15'], p['ht05'])
            p['1x'] = p['v'] + p['e']; p['x2'] = p['d'] + p['e']; p['12'] = p['v'] + p['d']; p['u25'] = 1 - p['o25']; p['mcs'] = 1 - p['vm']; p['vcs'] = 1 - p['mm']
        return dict(lh=lh, la=la, p=p, pm=pm, comp=comp, placar=pl, nh=len(hc), na=len(af), nE=(len(eH), len(eA)), nC=(len(cH), len(cA)), F=F)

    def destaques(self, p, qt=3):
        z = [(n, pc(p[i]), pc(self.base[i])) for i, n in IND if pc(p[i]) >= 55 and pc(p[i]) - pc(self.base[i]) >= 5]
        return sorted(z, key=lambda t: -(t[1] - t[2]))[:qt]


def br(x):
    return f'{x:.2f}'.replace('.', ',')


def texto(L, casa, fora, n, html):
    m = L.modelo(casa, fora, n)
    p = m['p']
    dst = L.destaques(p)
    if not html:
        print(f'{casa} x {fora} · {L.nome} · últimos {n} jogos (mandante em casa: {m["nh"]}, visitante fora: {m["na"]})')
        print(f'Gols esperados: {casa} {br(m["lh"])} x {br(m["la"])} {fora}')
        for i, nm in IND:
            print(f'  {nm}: {pc(p[i])}% (média da liga {pc(L.base[i])}%)')
        print('Placares mais prováveis: ' + ', '.join(f'{a}x{b} ({round(100*q)}%)' for a, b, q in m['placar']))
        print('Destaques: ' + ('; '.join(f'{a} {b}% (liga {c}%)' for a, b, c in dst) or 'nenhum acima da média'))
        hc_, af_ = L.jogos(casa, 'casa', n), L.jogos(fora, 'fora', n)
        if not all(g['ht'] is not None for g in hc_ + af_):
            print('Aviso: 1º tempo sem 100% dos dados: NÃO publique os indicadores de 1º tempo (regra 40).')
        if min(m['nE']) == 0 or min(m['nC']) == 0:
            print('Aviso: escanteios/cartões sem 100% dos dados: NÃO publique esses indicadores (regra 40).')
        return
    li = lambda i: f'<li>{dict(IND)[i]}: <strong>{pc(p[i])}%</strong></li>'
    o = [f'<h2>Probabilidades de {casa} x {fora}</h2>',
         f'<p>Pelo cálculo do TSP, {casa} tem <strong>{pc(p["v"])}%</strong> de probabilidade de vitória, o empate tem '
         f'<strong>{pc(p["e"])}%</strong> e {fora} tem <strong>{pc(p["d"])}%</strong>. Os gols esperados são '
         f'{br(m["lh"])} para o {casa} e {br(m["la"])} para o {fora}.</p>']
    if dst:
        o.append('<p><strong>Indicadores que mais se destacam:</strong> ' + '; '.join(f'{a} {b}% (média da {L.nome}: {c}%)' for a, b, c in dst) + '.</p>')
    # Regra 40: só com 100% dos dados (1º tempo só se todos os jogos da amostra tiverem o placar do intervalo)
    hc_, af_ = L.jogos(casa, 'casa', n), L.jogos(fora, 'fora', n)
    ok_ht = all(g['ht'] is not None for g in hc_ + af_)
    o.append('<ul>' + ''.join(li(i) for i in ['btts', 'o15', 'o25', 'o35'] + (['ht05'] if ok_ht else []) + ['mm', 'vm', 'mcs', 'vcs']) + '</ul>')
    o.append('<p><strong>Placares mais prováveis:</strong> ' + ', '.join(f'{a}x{b} ({round(100*q)}%)' for a, b, q in m['placar']) + '.</p>')
    cv = m['comp'].get('v')
    if cv:
        tab = ''.join(f"<tr><td>{nm_}</td><td>{w}</td><td>{(str(ra[0]) + ' de ' + str(ra[1])) if ra else '–'}</td><td>{(str(rb[0]) + ' de ' + str(rb[1])) if rb else '–'}</td><td>{round(100 * pr)}%</td></tr>" for nm_, w, ra, rb, pr in cv['linhas'])
        o.append(f'<p><strong>Probabilidade TSP:</strong> média ponderada de 5 leituras: casa/fora (peso 5), geral (4), últimos 5 casa/fora (3), últimos 5 geral (2) e gols esperados do modelo (6). Exemplo, vitória do {casa}:</p>'
                 f'<table><thead><tr><th>Leitura</th><th>Peso</th><th>{casa}</th><th>{fora}</th><th>Resultado</th></tr></thead><tbody>{tab}</tbody></table>')
    F = m['F']
    o.append(f'<p><strong>A leitura do modelo:</strong> usamos o modelo de Dixon-Coles, método estatístico clássico para estimar resultados, '
             f'só com os jogos da {L.nome} registrados pelo TSP. A força de ataque e de defesa de cada time vem dos últimos {n} jogos dele, em casa e fora, '
             f'com mais peso para os recentes; jogar em casa nesta liga rende {round(100 * (F["H"] - 1))}% a mais de gols. '
             f'Ataque do {casa}: {round(100 * F["a"].get(casa, 1))}% da média; defesa do {fora}: deixa passar {round(100 * F["d"].get(fora, 1))}%. '
             f'Ataque do {fora}: {round(100 * F["a"].get(fora, 1))}%; defesa do {casa}: {round(100 * F["d"].get(casa, 1))}%. '
             'Desses números saem os gols esperados e a chance de cada placar. É probabilidade pura, sem margem, e não garantia de resultado.</p>')
    o.append(f'<p>Quer as estatísticas de {casa} x {fora} e dos outros jogos do dia? <a href="{WG}" target="_blank" rel="noopener">'
             'Entre no grupo TSP STATS no WhatsApp</a>. Todos os números da liga, com filtros, estão na aba "Números dos jogos" da página do campeonato.</p>')
    print('\n'.join(o))


# ---------- Página do jogo (18/12/2026, Thiago): tudo sobre o confronto, para as buscas ----------
def _slug(t):
    import unicodedata, re
    t = unicodedata.normalize('NFD', str(t)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def _nome_ind(i, c, f):
    n = dict(IND)[i]
    return (n.replace('Vitória do mandante', f'Vitória do {c}').replace('Vitória do visitante', f'Vitória do {f}')
             .replace('Mandante vence ou empata', f'{c} vence ou empata').replace('Visitante vence ou empata', f'{f} vence ou empata')
             .replace('Mandante marca', f'{c} marca').replace('Visitante marca', f'{f} marca')
             .replace('Mandante não sofre gol', f'{c} não sofre gol').replace('Visitante não sofre gol', f'{f} não sofre gol'))


def exportar(dias=14):
    """api/jogos_prob.json: próximos jogos de cada liga com Probabilidade TSP, 'como chegamos', forma, tabela e confronto direto."""
    import datetime as dt
    hoje = dt.date.today()
    d = json.load(open(os.path.join(RAIZ, 'api', 'ligas.json')))['ligas']
    out = {'gerado': dt.datetime.now().strftime('%Y-%m-%d %H:%M'), 'jogos': {}}
    for chave, l in d.items():
        try:
            L = Liga(chave)
        except SystemExit:
            continue
        nomes = {j['c'] for j in L.J} | {j['f'] for j in L.J}
        tab = {x['time']: x for x in (l.get('tabela') or [])}
        tms = l.get('times') or {}
        for rod, js in (l.get('rodadas') or {}).items():
            for j in js:
                if j.get('placar') or not j.get('data'):
                    continue
                try:
                    dd = dt.date.fromisoformat(j['data'][:10])
                except ValueError:
                    continue
                if not (hoje - dt.timedelta(days=1) <= dd <= hoje + dt.timedelta(days=dias)):
                    continue
                c, f = j['casa'], j['fora']
                if c not in nomes or f not in nomes:
                    continue
                m = L.modelo(c, f, 38)
                hc_, af_, gA, gB = L.jogos(c, 'casa', 38), L.jogos(f, 'fora', 38), L.jogos(c, 'todos', 38), L.jogos(f, 'todos', 38)
                tudo = lambda k: all(g[k] is not None for g in hc_ + af_ + gA + gB)
                ok = {'ht': tudo('ht'), 'esc': tudo('esc'), 'car': tudo('car')}
                disp = lambda i: ok['ht'] if i in ('ht05', 'ht15') else ok['esc'] if i == 'esc' else ok['car'] if i == 'car' else True
                p = {i: round(100 * m['p'][i]) for i, _ in IND if disp(i)}
                base = {i: round(100 * L.base[i]) for i, _ in IND}
                cand = sorted([i for i in p if i != 'o05' and p[i] >= 55 and p[i] - base[i] >= 3], key=lambda i: -(p[i] - base[i] + 0.3 * (p[i] - 50)))
                fam = {'v': 'r', 'e': 'r', 'd': 'r', '1x': 'r', 'x2': 'r', '12': 'r', 'o15': 'g', 'o25': 'g', 'o35': 'g', 'u25': 'g', 'btts': 'b',
                       'mm': 'm', 'vcs': 'm', 'vm': 'n', 'mcs': 'n', 'ht05': 'h', 'ht15': 'h', 'esc': 'x', 'car': 'y'}
                top, vistos = [], set()
                for i in cand:
                    if fam.get(i) not in vistos and len(top) < 6:
                        vistos.add(fam.get(i)); top.append(i)
                como = {}
                for i in ('v', 'e', 'd', 'btts', 'o15', 'o25', 'o35', 'mm', 'vm'):
                    x = m['comp'].get(i)
                    if x and not x['falta']:
                        como[i] = [[nm_, w, list(ra) if ra else None, list(rb) if rb else None, round(100 * pr)] for nm_, w, ra, rb, pr in x['linhas']]
                ult = lambda lst: [dict(data=g.get('d', ''), adv=g.get('adv', ''), pl=g.get('pl', ''), casa=g.get('casa')) for g in lst[:5]]
                h2h = [dict(data=x['d'], casa=x['c'], fora=x['f'], pl=f"{x['gc']}x{x['gf']}") for x in L.J if {x['c'], x['f']} == {c, f}]
                tc, tf = tab.get(c, {}), tab.get(f, {})
                sc, sf = (tms.get(c) or {}).get('slug') or _slug(c), (tms.get(f) or {}).get('slug') or _slug(f)
                out['jogos'].setdefault(chave, {})[f'{sc}-x-{sf}'] = dict(
                    liga=l.get('nome', chave), rodada=rod, data=j['data'][:10], hora=j.get('hora', ''), tv=j.get('tv', ''), fonte_tv=j.get('fonte_tv', ''),
                    estadio=j.get('estadio', ''), casa=c, fora=f, sc=sc, sf=sf, esc_c=(tms.get(c) or {}).get('escudo', ''), esc_f=(tms.get(f) or {}).get('escudo', ''), wk_c=(tms.get(c) or {}).get('wiki', ''), wk_f=(tms.get(f) or {}).get('wiki', ''), hist_c=[[g['d'], g['adv'], g['gp'], g['gs'], 1 if g['casa'] else 0] for g in L.jogos(c, 'todos', 99)], hist_f=[[g['d'], g['adv'], g['gp'], g['gs'], 1 if g['casa'] else 0] for g in L.jogos(f, 'todos', 99)],
                    lh=round(m['lh'], 2), la=round(m['la'], 2), p=p, base=base, nomes={i: _nome_ind(i, c, f) for i in p},
                    top=top, como=como, ok=ok, placares=[[a, b, round(100 * q)] for a, b, q in m['placar']],
                    tab_c=dict(pos=tc.get('pos'), pts=tc.get('pts'), j=tc.get('j'), v=tc.get('v'), e=tc.get('e'), d=tc.get('d'), gp=tc.get('gp'), gc=tc.get('gc')),
                    tab_f=dict(pos=tf.get('pos'), pts=tf.get('pts'), j=tf.get('j'), v=tf.get('v'), e=tf.get('e'), d=tf.get('d'), gp=tf.get('gp'), gc=tf.get('gc')),
                    ult_c=ult(L.jogos(c, 'casa', 5)), ult_f=ult(L.jogos(f, 'fora', 5)), h2h=h2h[-5:], fontes=j.get('fontes', []), fonte_cal=j.get('fonte_calendario', ''))
    json.dump(out, open(os.path.join(RAIZ, 'api', 'jogos_prob.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    return out


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    a = sp.add_parser('jogo'); a.add_argument('--liga', required=True); a.add_argument('--casa', required=True)
    a.add_argument('--fora', required=True); a.add_argument('--n', type=int, default=38); a.add_argument('--html', action='store_true')
    sp.add_parser('exportar')
    b = sp.add_parser('proximos'); b.add_argument('--liga', required=True); b.add_argument('--n', type=int, default=38)
    x = ap.parse_args()
    if x.cmd == 'exportar':
        o = exportar(); print('jogos:', sum(len(v) for v in o['jogos'].values())); return
    L = Liga(x.liga)
    if x.cmd == 'jogo':
        nomes = {j['c'] for j in L.J} | {j['f'] for j in L.J}
        for t in (x.casa, x.fora):
            if t not in nomes:
                sys.exit(f'time "{t}" sem jogos registrados nesta liga (use o nome igual ao de api/ligas.json)')
        texto(L, x.casa, x.fora, x.n, x.html)
    else:
        for j in L.prox[:20]:
            m = L.modelo(j['casa'], j['fora'], x.n)
            d = L.destaques(m['p'])
            print(f"{j.get('data','')} {j['casa']} x {j['fora']}: {pc(m['p']['v'])}/{pc(m['p']['e'])}/{pc(m['p']['d'])} · "
                  + ('; '.join(f'{a} {b}%' for a, b, c in d) or 'sem destaque'))


if __name__ == '__main__':
    main()
