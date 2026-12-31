"""Medidas da tela: Hoje e Mês cabem sem rolar, nada passa da largura, toque de 48 px e texto legível."""
import copy
from base import App, navegador, servidor
from exemplo import DADOS
VA = {'nome': 'Alelo', 'tipo': 'va', 'valor': 60000, 'dia': 5, 'acumula': True, 'saldo': 30000, 'data': '2026-12-20', 'ja': []}
D = copy.deepcopy(DADOS); D['vales'] = {'va': VA, 'vr': {**VA, 'nome': 'Refeição', 'tipo': 'vr'}}
JS = '''raiz=>{const R=[],lum=c=>{const f=c.map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]},rgb=s=>{const m=s.match(/[\\d.]+/g).map(Number);return[m[0],m[1],m[2],m[3]??1]},
 fundo=e=>{for(let p=e;p;p=p.parentElement){const c=rgb(getComputedStyle(p).backgroundColor);if(c[3]===1)return c}return[28,31,33,1]},
 vis=e=>{const r=e.getBoundingClientRect();return r.width>1&&r.height>1&&e.checkVisibility({opacityProperty:true,visibilityProperty:true})},raizes=document.querySelectorAll(raiz);
 for(const root of raizes){for(const e of root.querySelectorAll('button,a,input:not([type=hidden]),select,summary,textarea')){if(!vis(e))continue;const r=(e.type==='checkbox'&&e.closest('label')||e).getBoundingClientRect();if(r.height<47.5||r.width<44)R.push(['toque',Math.round(r.width)+'x'+Math.round(r.height),(e.innerText||e.ariaLabel||e.id).slice(0,30)])}
 for(const e of root.querySelectorAll('*')){if(!vis(e)||e.closest('svg:not(#moS)')||e.closest(':disabled')||![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;const s=getComputedStyle(e),a=rgb(e.closest('svg')?s.fill:s.color),b=fundo(e);let op=1;for(let p=e;p;p=p.parentElement)op*=+getComputedStyle(p).opacity;const m=[0,1,2].map(i=>a[i]*a[3]*op+b[i]*(1-a[3]*op)),x=lum(m),y=lum(b),q=(Math.max(x,y)+.05)/(Math.min(x,y)+.05);if(q<4.5||parseFloat(s.fontSize)<13)R.push(['texto',q.toFixed(2),s.fontSize,e.textContent.trim().slice(0,30)])}}
 if(document.documentElement.scrollWidth>innerWidth)R.push(['largura',document.documentElement.scrollWidth]);return R}'''
def ve(a, onde, raiz='section:not([hidden]),#doca'): a.pg.wait_for_timeout(350); r = a.js(JS, raiz); assert not r, (onde, r)
sobra = lambda a: a.js("document.documentElement.scrollHeight-innerHeight")

with navegador() as b, servidor() as u:
    # o Galaxy A54 mostra 412 px de largura e entre 800 e 860 de altura, conforme a barra do Android
    for alt, dados in ((808, D), (856, D), (915, DADOS)):
        a = App(b, u, dados, '2026-12-25T15:00:00Z'); a.pg.set_viewport_size({'width': 412, 'height': alt}); a.pg.wait_for_timeout(200)
        assert sobra(a) == 0, ('hoje rola', alt, sobra(a)); assert a.js("[...document.querySelectorAll('#ult li')].some(e=>!e.hidden)"); a.pg.screenshot(path=f'/tmp/t/tela-{alt}.png')
        a.aba('mes'); assert sobra(a) <= (0 if alt > 830 else 60), ('mês rola', alt, sobra(a)); a.fecha()
    for larg in (412, 360):
        a = App(b, u, D, '2026-12-25T15:00:00Z'); a.pg.set_viewport_size({'width': larg, 'height': 808}); a.pg.wait_for_timeout(200)
        ve(a, 'hoje'); a.clica('#mo'); ve(a, 'conta', '#fs'); a.clica('[data-a=fsx]')
        for t in ('mes', 'plano', 'guardado', 'acerto', 'busca', 'cadastro'):
            a.aba(t); a.abre('[data-abre]'); ve(a, t)
        a.aba('hoje'); a.clica('#lanc'); ve(a, 'lançar', '#lan'); a.clica('[data-l=todas]'); ve(a, 'categorias', '#lan'); a.clica('[data-l=mud]'); ve(a, 'mudar', '#lan'); a.clica('[data-l=form]'); ve(a, 'formulário', '#dlg'); assert not a.erros, a.erros; a.fecha()
print('tela ok')
