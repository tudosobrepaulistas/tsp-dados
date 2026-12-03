"""Aplica a revisão do Chefe de Redação e manda as matérias aprovadas para a fila da Máquina.

Uso: python3 ferramentas/aplicar_revisao.py PASTA [--teste]

A PASTA tem as matérias (01.json, 02.json...) escritas pelo redator e o revisao.json do Chefe:
  {"01.json": {"veredito": "aprovado"|"corrigir"|"barrar", "conferidos": [...], "correcoes": [...], "motivo": "...",
               "compliance": {"status": "APROVADO"|"REVISAO_HUMANA"|"BLOQUEADO", "originalidade": true, "atribuicoes": true,
                              "aspas_conferidas": true, "foto_direitos": true, "data_correta": true, "riscos": [], "motivo": ""}}}

Depois das correções, grava o selo (revisao.hash) do texto que o Chefe aprovou: se alguém mexer no texto depois,
`maquina.py adicionar` recusa (Manual de Compliance, R58). --teste só mostra a decisão de cada matéria, sem pôr na fila.
"""
import json
import pathlib
import re
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "ferramentas"))
import compliance  # noqa: E402


def troca(o, a, b):
    if isinstance(o, str):
        return o.replace(a, b)
    if isinstance(o, list):
        return [troca(x, a, b) for x in o]
    if isinstance(o, dict):
        return {k: (troca(v, a, b) if k not in ("url", "fonte") else v) for k, v in o.items()}
    return o


def tem(o, a):
    if isinstance(o, str):
        return a in o
    if isinstance(o, list):
        return any(tem(x, a) for x in o)
    if isinstance(o, dict):
        return any(tem(v, a) for v in o.values())
    return False


def main():
    pasta = pathlib.Path(sys.argv[1])
    teste = "--teste" in sys.argv
    rev = json.load(open(pasta / "revisao.json"))
    for arq, r in sorted(rev.items()):
        if r.get("veredito") == "barrar" or (r.get("compliance") or {}).get("status") == "BLOQUEADO":
            print(f"{arq}: BARRADA ({(r.get('motivo') or (r.get('compliance') or {}).get('motivo') or '')[:100]})")
            continue
        if not (pasta / arq).exists():
            print(f"{arq}: arquivo não existe (já aplicado?)")
            continue
        it = json.load(open(pasta / arq))
        nao = []
        for c in r.get("correcoes", []):
            if c["trecho"].startswith("(fontes)"):
                continue
            if tem(it, c["trecho"]):
                it = troca(it, c["trecho"], c["certo"])
            else:
                nao.append(c["trecho"][:50])
            f = c.get("fonte")
            if f and str(f).startswith("https://") and f not in [x["url"] for x in it.get("fontes", [])]:
                it.setdefault("fontes", []).append({"nome": f.split("/")[2].replace("www.", ""), "url": f})
        x = json.dumps({k: v for k, v in it.items() if k != "revisao"}, ensure_ascii=False)
        if re.search(r"\((remover|manter|trocar|acrescentar|incluir|tirar) ", x) or "[manter" in x:
            nao.append("nota do revisor colada no texto")
        if nao:
            print(f"{arq}: correção não achada {nao} → não publicada")
            continue
        it["revisao"] = {"veredito": "aprovado", "revisor": "Chefe de Redação", "conferidos": r.get("conferidos", []),
                         "correcoes": r.get("correcoes", []), "compliance": r.get("compliance"), "hash": compliance.hash_texto(it)}
        destino = pasta / ("ok-" + arq)
        json.dump(it, open(destino, "w"), ensure_ascii=False, indent=1)
        cmd = ["python3", "ferramentas/maquina.py", "adicionar", str(destino)] + (["--teste"] if teste else [])
        p = subprocess.run(cmd, cwd=str(RAIZ), capture_output=True, text=True)
        print(f"{arq}: {(p.stdout + p.stderr).strip()[-400:]}")


if __name__ == "__main__":
    main()
