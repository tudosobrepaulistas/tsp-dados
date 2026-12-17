#!/usr/bin/env python3
"""Probabilidades de um jogo da Central das ligas (mesma conta do painel do site, tema 1.34+).

Modelo de Poisson (regra 35): gols esperados do mandante = média de gols do mandante na liga
x ataque do mandante em casa x defesa do visitante fora (e o inverso para o visitante).
Amostra pequena é puxada para a média da liga (K=3). Só jogos registrados pelo TSP (recorte, regra 16).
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
        self.base = self.modelo('__c', '__f', 0)['p']

    def jogos(self, time, lado, n):
        out = []
        for j in reversed(self.J):
            if len(out) >= n:
                break
            ht = None if j['hc'] is None else j['hc'] + j['hf']
            if lado == 'casa' and j['c'] == time:
                out.append(dict(gp=j['gc'], gs=j['gf'], ht=ht, esc=j['esc'], car=j['car']))
            if lado == 'fora' and j['f'] == time:
                out.append(dict(gp=j['gf'], gs=j['gc'], ht=ht, esc=j['esc'], car=j['car']))
        return out

    def modelo(self, casa, fora, n):
        enc = lambda s, m, lg: (s + K * lg) / (m + K)
        hc, af = self.jogos(casa, 'casa', n), self.jogos(fora, 'fora', n)
        atkH = enc(sum(g['gp'] for g in hc), len(hc), self.h) / self.h
        defH = enc(sum(g['gs'] for g in hc), len(hc), self.a) / self.a
        atkA = enc(sum(g['gp'] for g in af), len(af), self.a) / self.a
        defA = enc(sum(g['gs'] for g in af), len(af), self.h) / self.h
        lh, la = self.h * atkH * defA, self.a * atkA * defH
        M = [[poi(lh, i) * poi(la, k) for k in range(11)] for i in range(11)]
        soma = lambda fn: sum(M[i][k] for i in range(11) for k in range(11) if fn(i, k))
        lht = (lh + la) * self.ht
        eH = [g['esc'] for g in hc if g['esc'] is not None]; eA = [g['esc'] for g in af if g['esc'] is not None]
        cH = [g['car'] for g in hc if g['car'] is not None]; cA = [g['car'] for g in af if g['car'] is not None]
        lesc = (enc(sum(eH), len(eH), self.esc) + enc(sum(eA), len(eA), self.esc)) / 2
        lcar = (enc(sum(cH), len(cH), self.car) + enc(sum(cA), len(cA), self.car)) / 2
        mais = lambda l, x: 1 - sum(poi(l, q) for q in range(x + 1))
        p = dict(v=soma(lambda a, b: a > b), e=soma(lambda a, b: a == b), d=soma(lambda a, b: a < b),
                 btts=soma(lambda a, b: a > 0 and b > 0), o05=soma(lambda a, b: a + b > 0), o15=soma(lambda a, b: a + b > 1),
                 o25=soma(lambda a, b: a + b > 2), o35=soma(lambda a, b: a + b > 3), mm=1 - poi(lh, 0), vm=1 - poi(la, 0),
                 mcs=poi(la, 0), vcs=poi(lh, 0), ht05=1 - poi(lht, 0), ht15=mais(lht, 1), esc=mais(lesc, 9), car=mais(lcar, 4))
        p['1x'] = p['v'] + p['e']; p['x2'] = p['d'] + p['e']; p['12'] = p['v'] + p['d']; p['u25'] = 1 - p['o25']
        pl = sorted(((i, k, M[i][k]) for i in range(6) for k in range(6)), key=lambda z: -z[2])[:3]
        return dict(lh=lh, la=la, p=p, placar=pl, nh=len(hc), na=len(af), nE=(len(eH), len(eA)), nC=(len(cH), len(cA)))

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
        if min(m['nE']) == 0 or min(m['nC']) == 0:
            print('Aviso: escanteios/cartões com poucos jogos registrados: escreva "Em atualização" nesses indicadores.')
        return
    li = lambda i: f'<li>{dict(IND)[i]}: <strong>{pc(p[i])}%</strong></li>'
    o = [f'<h2>Probabilidades de {casa} x {fora}</h2>',
         f'<p>Pelo cálculo do TSP, {casa} tem <strong>{pc(p["v"])}%</strong> de probabilidade de vitória, o empate tem '
         f'<strong>{pc(p["e"])}%</strong> e {fora} tem <strong>{pc(p["d"])}%</strong>. Os gols esperados são '
         f'{br(m["lh"])} para o {casa} e {br(m["la"])} para o {fora}.</p>']
    if dst:
        o.append('<p><strong>Indicadores que mais se destacam:</strong> ' + '; '.join(f'{a} {b}% (média da {L.nome}: {c}%)' for a, b, c in dst) + '.</p>')
    o.append('<ul>' + ''.join(li(i) for i in ['btts', 'o15', 'o25', 'o35', 'ht05', 'mm', 'vm', 'mcs', 'vcs']) + '</ul>')
    o.append('<p><strong>Placares mais prováveis:</strong> ' + ', '.join(f'{a}x{b} ({round(100*q)}%)' for a, b, q in m['placar']) + '.</p>')
    o.append(f'<p><strong>Como chegamos nesses números:</strong> usamos o modelo de Poisson com os últimos {n} jogos registrados pelo TSP '
             f'na {L.nome} ({m["nh"]} do {casa} em casa e {m["na"]} do {fora} fora). Gols esperados do mandante = média de gols dos '
             f'mandantes na liga ({br(L.h)}) × força de ataque do {casa} em casa × força de defesa do {fora} fora; o inverso para o '
             'visitante (média da liga ' + br(L.a) + '). Com poucos jogos, o número é puxado para a média da liga. '
             'É estatística, não garantia de resultado.</p>')
    o.append(f'<p>Quer as estatísticas de {casa} x {fora} e dos outros jogos do dia? <a href="{WG}" target="_blank" rel="noopener">'
             'Entre no grupo TSP STATS no WhatsApp</a>. Todos os números da liga, com filtros, estão na aba "Números dos jogos" da página do campeonato.</p>')
    print('\n'.join(o))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    a = sp.add_parser('jogo'); a.add_argument('--liga', required=True); a.add_argument('--casa', required=True)
    a.add_argument('--fora', required=True); a.add_argument('--n', type=int, default=10); a.add_argument('--html', action='store_true')
    b = sp.add_parser('proximos'); b.add_argument('--liga', required=True); b.add_argument('--n', type=int, default=10)
    x = ap.parse_args()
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
