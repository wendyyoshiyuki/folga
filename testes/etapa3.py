"""Categorias num toque, estorno na importação, conferir fatura, receber arquivo e ajustes."""
import json, tempfile, pathlib
from base import App, navegador, servidor
from exemplo import I
S = {'config': {'geral': {'eu': 'Ana', 'nome': 'Bia', 'limites': {'mercado': 60000}}}, 'cartoes': {'a': {'nome': 'Roxo', 'fecha': 25, 'vence': 5, 'dono': 'eu'}}, 'itens': {
 'r': I(tipo='renda', desc='Salário', valor=700000, data='2026-08-19', rep='mensal', meio='renda'),
 'mk': I(tipo='gasto', desc='Mercado', valor=50000, data='2026-12-05', meio='a'),
 'xp': I(tipo='gasto', desc='Açaí XPTO', valor=3000, data='2026-12-06', meio='a', cat='lazer'),
 'tn': I(tipo='gasto', desc='Tênis', valor=30000, data='2026-12-10', meio='a')}}
Q = '2026-12-20T15:00:00Z'
def tem(t, *ps):
    for p in ps: assert p in t, (p, t)
def ultimo(a, desc): return next(v for v in a.dados()['itens'].values() if v['desc'] == desc)
def fim(a): assert not a.erros, a.erros; a.fecha()
def novo(a): a.js("location.hash='lancar'"); a.pg.wait_for_timeout(200); a.formulario()
def importar(a): a.clica('#lanc'); a.clica('#lan [data-l=importa]')

with navegador() as b, servidor() as u:
    # ---- categorias
    a = App(b, u, S, Q); tem(a.conta(), 'aumenta os próximos dias'); novo(a); a.poe('#fValor', '20'); a.pg.screenshot(path='/tmp/t/cat1.png'); assert a.pg.locator('[data-chip=fRep]').first.is_visible() and a.pg.locator('[data-chip=fMeio]').first.is_visible()
    a.clica('[data-ct=comer]'); assert a.js("document.querySelector('[data-ct=comer]').getAttribute('aria-pressed')") == 'true'; a.clica('[data-ct=comer]'); assert a.js("document.querySelector('#fCat').value") == ''; a.clica('[data-ct=comer]'); a.salva()
    x = ultimo(a, 'Restaurante'); assert x['cat'] == 'comer' and x['sn'] is True and x['valor'] == 2000
    # aprende com o nome já usado, e o palpite marca o botão
    novo(a); a.poe('#fValor', '15'); a.poe('#fDesc', 'acai xpto'); assert a.js("document.querySelector('[data-ct=lazer]').getAttribute('aria-pressed')") == 'true'; a.salva(); assert ultimo(a, 'acai xpto')['cat'] == 'lazer'
    novo(a); a.poe('#fValor', '15'); a.poe('#fDesc', 'uber'); assert a.js("document.querySelector('[data-ct=transporte]').getAttribute('aria-pressed')") == 'true'; a.salva(); assert 'cat' not in ultimo(a, 'uber')
    # sem nome e sem categoria continua "Gasto"
    novo(a); a.poe('#fValor', '7'); a.salva(); assert 'sn' not in ultimo(a, 'Gasto')
    # repetido e limite
    novo(a); a.poe('#fValor', '7'); a.salva(); tem(a.texto('#toast'), 'já havia um igual', 'Desfazer'); a.clica('#toast button')
    assert sum(v['desc'] == 'Gasto' for v in a.dados()['itens'].values()) == 1
    novo(a); a.poe('#fValor', '150'); a.clica('[data-ct=mercado]'); a.salva(); tem(a.texto('#toast'), 'Mercado passou do limite em R$ 50,00'); a.pg.screenshot(path='/tmp/t/limite.png')
    # editar um sem nome: a categoria nova troca o nome; um nome digitado fica
    a.aba('busca'); a.clica('[data-item]:has-text("Restaurante")'); a.pg.select_option('#fCat', 'lazer'); a.salva(); assert ultimo(a, 'Lazer')['sn'] is True
    a.clica('[data-item]:has-text("Lazer"):has-text("20,00")'); a.poe('#fDesc', 'Boliche'); a.salva(); assert 'sn' not in ultimo(a, 'Boliche')
    # busca sem acento e com rendas
    a.poe('#busca', 'acai'); tem(a.texto('#lTudo'), 'Açaí XPTO'); a.poe('#busca', 'salario'); tem(a.texto('#lTudo'), 'Salário', 'renda, todo mês'); a.poe('#busca', ''); assert 'Salário' not in a.texto('#lTudo'); a.clica('[data-filt=renda]'); tem(a.texto('#lTudo'), 'Salário'); fim(a)
    # ---- importar com estornos
    csv = 'date,title,amount\n2026-12-05,ASSAI,500.00\n2026-12-12,Estorno de Tênis,-300.00\n2026-12-15,Pagamento recebido,-900.00\n2026-12-16,Fone,80.00\n2026-12-18,Estorno Fone,-80.00\n2026-12-18,Loja sem par,-999.00'
    D2 = json.loads(json.dumps(S)); D2['itens']['mk'].update(sn=True, cat='mercado')
    a = App(b, u, D2, Q); importar(a); a.poe('#iTxt', csv); t = a.texto('#iInfo'); tem(t, '1 compra nova', '3 estornos', '1 vai ganhar nome', '1 pagamento ignorado')
    tem(a.texto('#iLista'), 'dá nome a um “Mercado”', 'Estorno de Tênis', 'a compra não está no app'); a.js("document.querySelector('#iLista').scrollTop=9999;document.querySelector('#dlg').scrollTop=9999"); a.pg.screenshot(path='/tmp/t/imp.png'); a.salva()
    d = a.dados()['itens']; assert d['tn']['est'] == [{'data': '2026-12-12', 'valor': 30000}]; f = ultimo(a, 'Fone'); assert f['est'] == [{'data': '2026-12-18', 'valor': 8000}]; assert ultimo(a, 'ASSAI')['cat'] == 'mercado' and 'sn' not in ultimo(a, 'ASSAI'); tem(a.texto('#toast'), '2 compras importadas, 2 estornos registrados')
    # de novo: nada a fazer; e o Desfazer volta tudo
    importar(a); a.poe('#iTxt', csv); tem(a.texto('#iLista'), 'parece já registrado'); assert a.js("document.querySelectorAll('#iLista input:checked').length") == 0; a.clica('[data-f=x]') if a.pg.locator('#f [data-f=x]').count() else None; fim(a)
    a = App(b, u, D2, Q); importar(a); a.poe('#iTxt', csv); a.salva(); a.clica('#toast button'); a.pg.wait_for_timeout(200); assert a.dados()['itens'] == D2['itens']; fim(a)
    # OFX só com estorno
    a = App(b, u, S, Q); importar(a); a.poe('#iTxt', '<STMTTRN><DTPOSTED>20261212<TRNAMT>300.00<MEMO>Estorno Tenis\n</STMTTRN>'); tem(a.texto('#iInfo'), '1 estorno'); a.salva(); assert a.dados()['itens']['tn']['est'][0]['valor'] == 30000; fim(a)
    # ---- conferir fatura (janeiro: 500 + 30 + 300 = 830)
    a = App(b, u, S, '2026-12-27T15:00:00Z'); a.aba('mes'); a.clica('section[data-v=mes] [data-a="m+"]'); a.abre('[data-abre=pagar]'); tem(a.texto('#fats'), 'Toque para conferir'); a.clica('[data-fat=a]'); tem(a.texto('#f'), 'soma R$ 830,00')
    a.salva(); tem(a.texto('#fErr'), 'Digite o total'); a.poe('#uVal', '530'); tem(a.texto('#ftR'), 'R$ 300,00 a mais', 'Tênis'); a.poe('#uVal', '850,50'); tem(a.texto('#ftR'), 'Faltam R$ 20,50'); a.pg.screenshot(path='/tmp/t/fat.png')
    a.clica('[data-f=ftD]'); tem(a.texto('#fats'), 'Bate com o banco', 'R$ 850,50'); n = ultimo(a, 'Não identificado'); assert n['valor'] == 2050 and n['fat'] == '2027-01', n; a.pg.locator('#fats').scroll_into_view_if_needed(); a.pg.screenshot(path='/tmp/t/fat2.png')
    a.clica('#toast button'); a.pg.wait_for_timeout(200); tem(a.texto('#fats'), 'Toque para conferir', 'R$ 830,00'); a.clica('[data-fat=a]'); a.poe('#uVal', '830'); tem(a.texto('#ftR'), 'Bate.'); a.salva(); tem(a.texto('#fats'), 'Bate com o banco')
    a.clica('[data-fat=a]'); a.poe('#uVal', '900'); a.salva(); tem(a.texto('#fats'), 'O banco cobrou R$ 900,00'); a.clica('[data-fat=a]'); a.clica('[data-f=ftI]'); tem(a.texto('#f'), 'Importar fatura'); fim(a)
    # ---- arquivo recebido pelo Compartilhar, com o sw.js de verdade
    m = json.loads((pathlib.Path(__file__).parent.parent / 'manifest.webmanifest').read_text())['share_target']; assert m['action'] == './receber' and m['params']['files'][0]['name'] == 'arquivo'
    c = b.new_context(viewport={'width': 412, 'height': 915}, locale='pt-BR', timezone_id='America/Sao_Paulo'); pg = c.new_page(); pg.set_default_timeout(8000); pg.clock.set_fixed_time(Q); erros = []; pg.on('pageerror', lambda e: erros.append(str(e)))
    pg.goto(u); pg.evaluate("d=>{localStorage.setItem('folga-dados',d);localStorage.setItem('folga-bv','1')}", json.dumps(S)); pg.evaluate("navigator.serviceWorker.ready"); pg.reload(); pg.wait_for_function("navigator.serviceWorker.controller")
    def manda(corpo, nome):
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / nome; p.write_bytes(corpo)
            pg.evaluate("()=>{const f=document.createElement('form');f.id='envio';f.method='post';f.enctype='multipart/form-data';f.action='./receber';f.innerHTML='<input type=file name=arquivo id=arqT>';document.body.append(f)}")
            pg.set_input_files('#arqT', str(p)); 
            with pg.expect_navigation(): pg.evaluate("document.querySelector('#envio').submit()")
        pg.wait_for_selector('#iInfo'); pg.wait_for_timeout(400)
    manda('Data;Descrição;Valor\n16/12/2026;Café Açaí;25,00\n'.encode('cp1252'), 'fatura.csv'); tem(pg.inner_text('#f'), 'Café Açaí', '1 compra nova'); assert pg.evaluate("caches.open('recebido').then(c=>c.keys()).then(k=>k.length)") == 0; assert '#hoje' in pg.url, pg.url
    pg.screenshot(path='/tmp/t/receb.png'); pg.reload(); pg.wait_for_timeout(400); assert not pg.evaluate("document.querySelector('#dlg').open")
    manda(b'%PDF-1.4 nada', 'x.pdf'); tem(pg.inner_text('#iInfo'), 'CSV e OFX'); assert not erros, erros; c.close()
print('etapa 3 ok')
