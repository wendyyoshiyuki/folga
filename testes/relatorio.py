"""Relatório completo do mês e da semana: os números batem com as outras telas e o PDF sai só com ele."""
import json, os
from base import App, navegador, servidor
from exemplo import DADOS
def tem(t, *ps):
    for p in ps: assert p in t, (p, t)
c = lambda s: int(s.replace('−', '-').replace('+', '').replace('R$', '').replace(' ', '').replace('\u00a0', '').replace('.', '').replace(',', ''))
SEC = "t=>[...document.querySelectorAll('#fsC section')].find(s=>s.querySelector('h3').innerText===t)"
def linhas(a, t): return a.js(f"t=>[...({SEC})(t).querySelectorAll('tbody tr')].map(r=>[...r.children].map(c=>c.innerText.replace(/\\u00a0/g,' ')))", t)
dados = json.load(open(os.environ['BACKUP']))['dados'] if 'BACKUP' in os.environ else DADOS
real = 'BACKUP' in os.environ
with navegador() as b, servidor() as u:
    a = App(b, u, dados, '2027-01-02T15:00:00Z', {'folga-fecho': '2026-12'}); a.aba('mes'); a.clica('section[data-v=mes] [data-a="m-"]')
    comp = a.js("[...document.querySelectorAll('#grupos [data-abre]:not(:has(.oco)) .num')].map(e=>e.innerText)")
    a.clica('#meia'); a.clica('#fsC [data-rel]')
    R = linhas(a, 'Resumo'); assert sum(c(l[1]) for l in R[:-1]) == c(R[-1][1]) and (len(R[0]) < 3 or sum(c(l[2]) for l in R[:-1]) == c(R[-1][2])), R
    cat = linhas(a, 'Por categoria'); gasto = -sum(c(l[1]) for l in R if l[0] in ('Crédito', 'Boletos', 'Pix e débito')); assert sum(c(l[1]) for l in cat) == gasto, (gasto, cat)
    assert sum(map(c, comp)) == gasto, (comp, gasto)
    assert not a.js("(()=>{const f=document.querySelector('#fs');return f.scrollWidth>f.clientWidth})()")
    if not real:
        tem(a.texto('#fsC'), 'Dezembro', 'Maiores gastos', 'Bia', 'Viagem', 'Reserva', 'Dia mais caro')
        a.js("document.querySelector('.br').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,clientX:document.querySelector('.br').getBoundingClientRect().left+3}))")
    # PDF: só o relatório, e depois tudo volta
    a.js("window.print=()=>{}"); a.clica('[data-pdf]'); tit = a.pg.title(); assert tit == 'Folga dezembro 2026', tit; a.pg.emulate_media(media='print'); vis = a.js("[...document.body.children].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.id)"); assert vis == ['papel'], vis
    a.pg.pdf(path='/tmp/t/rel.pdf', format='A4'); a.pg.screenshot(path='/tmp/t/papel.png'); a.pg.emulate_media(media='screen'); a.js("dispatchEvent(new Event('afterprint'))"); assert a.pg.title() != tit
    assert not a.erros, a.erros; a.fecha()
    # semana encerrada e semana em andamento
    a = App(b, u, dados, '2026-12-20T15:00:00Z' if real else '2026-12-25T15:00:00Z'); a.clica('#semH button'); a.clica('#fsC [data-rel]'); t = a.texto('#fsC'); tem(t, 'Esta semana', 'Por categoria'); total = c(a.js("document.querySelector('#fsC .v').innerText")); est = 'estornos' in t
    assert est or sum(c(l[1]) for l in linhas(a, 'Por categoria')) == total, t
    a.clica('#fsC [data-rel]'); tem(a.texto('#fsC'), 'Sua semana'); assert not a.erros, a.erros; a.fecha()
print('relatório ok')
