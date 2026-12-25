"""Compara duas versões montadas do app: o mesmo texto em todas as telas e meses.
Uso: python3 testes/retrato.py PASTA_ANTIGA PASTA_NOVA [backup.json]"""
import difflib, json, sys
from base import App, navegador, servidor
from exemplo import DADOS

def retrato(b, url, dados, quando):
    a = App(b, url, dados, quando); o = {}
    for t in ('hoje', 'guardado', 'busca', 'cadastro'):
        a.aba(t); o[t] = a.pg.inner_text(f'section[data-v={t}]')
    for t in ('mes', 'plano', 'acerto'):
        a.aba(t)
        for _ in range(3): a.js(f"document.querySelector('section[data-v={t}] [data-a=\"m-\"]').click()")
        for k in range(-3, 13):
            a.js(f"document.querySelectorAll('section[data-v={t}] [aria-expanded=false]').forEach(e=>e.click())")
            o[f'{t}{k:+}'] = a.pg.inner_text(f'section[data-v={t}]')
            a.js(f"document.querySelector('section[data-v={t}] [data-a=\"m+\"]').click()")
        a.js(f"for(let i=0;i<13;i++)document.querySelector('section[data-v={t}] [data-a=\"m-\"]').click()")
    assert not a.erros, a.erros
    a.fecha(); return o

if __name__ == '__main__':
    dados = json.load(open(sys.argv[3]))['dados'] if len(sys.argv) > 3 else DADOS
    muda = 0
    with navegador() as b, servidor(sys.argv[1]) as u1, servidor(sys.argv[2]) as u2:
        for q in ('2026-12-25T15:00:00Z', '2027-01-02T15:00:00Z', '2027-02-10T15:00:00Z'):
            x, y = retrato(b, u1, dados, q), retrato(b, u2, dados, q)
            for k in x:
                d = [l for l in difflib.unified_diff(x[k].split('\n'), y[k].split('\n'), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---') and 'Versão' not in l]
                if d: muda += 1; print(q[:10], k, d[:14])
    print('telas com texto diferente:', muda)
