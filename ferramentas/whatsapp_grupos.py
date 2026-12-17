#!/usr/bin/env python3
"""Entradas, saídas e membros dos grupos de WhatsApp do TSP (17/12/2026, Thiago: "tudo tem que ser medido").

O painel "Cliques WhatsApp" do site cruza estes números com os cliques e com o status do link.
Arquivo: api/whatsapp_grupos.json  {"atualizado": "...", "grupos": {slug: {"membros": N, "dias": {"AAAA-MM-DD": {"entraram": n, "sairam": n, "membros": n}}}}}
Slugs = os do tema (inc/whatsapp-grupos.php): palmeiras, corinthians, santos, saopaulo, botafogosp, ... e "tsp-stats".

Uso:
  python3 ferramentas/whatsapp_grupos.py registrar --json /tmp/wpp.json
     /tmp/wpp.json = {"data": "2026-12-17", "grupos": {"guarani": {"membros": 40, "entraram": 3, "sairam": 1}, ...}}
     Entraram/saíram: só contagem certa dos avisos do WhatsApp ("entrou usando o link de convite", "foi adicionado", "saiu", "removeu").
     Sem certeza: deixe o campo de fora (nunca estime).
  python3 ferramentas/whatsapp_grupos.py resumo [--dias 7]
"""
import argparse, json, os, datetime

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ = os.path.join(RAIZ, 'api', 'whatsapp_grupos.json')


def ler():
    try:
        return json.load(open(ARQ))
    except FileNotFoundError:
        return {'atualizado': '', 'grupos': {}}


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('registrar'); r.add_argument('--json', required=True)
    s = sp.add_parser('resumo'); s.add_argument('--dias', type=int, default=7)
    a = ap.parse_args()
    d = ler()
    if a.cmd == 'registrar':
        novo = json.load(open(a.json))
        dia = novo['data']
        datetime.date.fromisoformat(dia)
        for slug, v in novo['grupos'].items():
            g = d['grupos'].setdefault(slug, {'membros': None, 'dias': {}})
            reg = {k: int(v[k]) for k in ('entraram', 'sairam', 'membros') if v.get(k) is not None}
            g['dias'].setdefault(dia, {}).update(reg)
            if 'membros' in reg:
                g['membros'] = reg['membros']
        d['atualizado'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        os.makedirs(os.path.dirname(ARQ), exist_ok=True)
        json.dump(d, open(ARQ, 'w'), ensure_ascii=False, indent=1, sort_keys=True)
        print(f'ok: {len(novo["grupos"])} grupos em {dia}')
    else:
        ini = (datetime.date.today() - datetime.timedelta(days=a.dias - 1)).isoformat()
        tot = [0, 0, 0]
        for slug, g in sorted(d['grupos'].items()):
            e = sum(v.get('entraram', 0) for k, v in g['dias'].items() if k >= ini)
            s_ = sum(v.get('sairam', 0) for k, v in g['dias'].items() if k >= ini)
            tot[0] += e; tot[1] += s_; tot[2] += g.get('membros') or 0
            print(f'{slug}: membros {g.get("membros")}, entraram {e}, saíram {s_}, saldo {e - s_}')
        print(f'TOTAL: membros {tot[2]}, entraram {tot[0]}, saíram {tot[1]}, saldo {tot[0] - tot[1]}')


if __name__ == '__main__':
    main()
