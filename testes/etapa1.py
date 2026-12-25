"""Virada do mês, reajuste, estorno, acerto parcial e backup."""
import copy, json
from base import App, navegador, servidor
from exemplo import DADOS, I
S = {'config': {'geral': {'eu': 'Ana', 'nome': 'Bia'}}, 'cartoes': {'a': {'nome': 'Roxo', 'fecha': 30, 'vence': 5, 'dono': 'eu'}}, 'itens': {
 'r': I(tipo='renda', desc='Salário', valor=700000, data='2026-10-19', rep='mensal', meio='renda'),
 'al': I(tipo='boleto', desc='Aluguel', valor=160000, data='2026-10-10', rep='mensal', meio='boleto'),
 'mk': I(tipo='gasto', desc='Mercado', valor=650000, data='2026-12-05', meio='a'),
 'jt': I(tipo='gasto', desc='Jantar', valor=20000, data='2026-12-02', meio='pix', parte=50),
 'tv': I(tipo='gasto', desc='TV', valor=60000, data='2026-12-20', meio='a', rep='parcelada', n=6, base='total', ini=1)}}
def tem(t, *ps):
    for p in ps: assert p in t, (p, t)
def mes(a, n): a.js(f"for(let i=0;i<{abs(n)};i++)document.querySelector('section[data-v=mes] [data-a=\"m{'+' if n>0 else '-'}\"]').click()")
def boleto(a, n): mes(a, n); t = a.texto('#resumo'); mes(a, -n); return t.split('Boletos')[1].split('Pix')[0].strip()

with navegador() as b, servidor() as u:
    # virada
    a = App(b, u, S, '2027-01-02T15:00:00Z'); tem(a.texto('#fechoC'), 'Faltaram R$ 1.300,00. Levar para janeiro?'); tem(a.texto('#conta'), 'Sobra R$ 5.300,00')
    a.clica('#fechoC button'); a.pg.screenshot(path='/tmp/t/vira.png'); a.clica('[data-vira="1"]'); tem(a.texto('#conta'), 'Faltou no mês anterior − R$ 1.300,00', 'Sobra R$ 4.000,00'); assert a.dados()['config']['geral']['vira'] == {'2027-01': True}
    assert 'Levar' not in a.texto('#fechoC'); a.clica('#toast button'); tem(a.texto('#conta'), 'Sobra R$ 5.300,00'); a.clica('#fechoC button'); a.clica('[data-vira="0"]'); tem(a.texto('#conta'), 'Sobra R$ 5.300,00'); assert not a.js("!document.querySelector('#fechoC').hidden && document.querySelector('#fechoC').innerText.includes('Levar')"); assert not a.erros, a.erros; a.fecha()
    # reajuste, com cada alcance
    for como, esperado in (('dia', '1.600 2.000 2.000'), ('so', '1.600 2.000 1.600'), ('td', '2.000 2.000 2.000')):
        a = App(b, u, S, '2026-12-25T15:00:00Z'); a.aba('mes'); a.clica('[data-item=al]'); assert a.js("document.querySelector('#bEsc').hidden"); a.poe('#fValor', '2000'); assert not a.js("document.querySelector('#bEsc').hidden")
        a.clica(f'[data-chip=fEsc][data-v={como}]'); 
        if como == 'dia': tem(a.texto('#prev'), 'a partir de dezembro'); a.pg.screenshot(path='/tmp/t/reaj.png')
        a.salva(); got = ' '.join(boleto(a, k).replace('R$ ', '').replace(',00', '') for k in (-1, 0, 1)); assert got == esperado, (como, got)
        if como == 'dia':  # segundo reajuste, valor só num mês, e desfazer
            mes(a, 2); a.clica('[data-item=al]'); assert a.js("document.querySelector('#fValor').value") == '2.000,00'; a.poe('#fValor', '2100'); a.clica('[data-chip=fEsc][data-v=so]'); a.salva(); mes(a, -2)
            got = [boleto(a, k) for k in (1, 2, 3)]; assert got == ['R$ 2.000,00', 'R$ 2.100,00', 'R$ 2.000,00'], got
            a.clica('#toast button'); assert boleto(a, 2) == 'R$ 2.000,00'
            a.clica('[data-item=al]'); a.poe('#fDesc', 'Aluguel novo'); assert a.js("document.querySelector('#bEsc').hidden"); a.salva(); assert boleto(a, -1) == 'R$ 1.600,00' and boleto(a, 0) == 'R$ 2.000,00'
            a.clica('[data-item=al]'); a.clica('[data-f=fim]'); tem(a.texto('#toast'), 'termina em dezembro'); assert boleto(a, 1) == 'R$ 0,00'; a.clica('#toast button'); assert boleto(a, 1) == 'R$ 2.000,00'
        assert not a.erros, a.erros; a.fecha()
    # ajuste antigo continua valendo e a divisão nova não muda o passado
    a = App(b, u, DADOS, '2026-12-25T15:00:00Z'); a.aba('mes'); ant = boleto(a, -1); a.clica('[data-item=alu]'); a.clica('[data-com=p2]'); a.salva(); assert boleto(a, -1) == ant; assert boleto(a, 0) == 'R$ 800,01', boleto(a, 0); assert not a.erros, a.erros; a.fecha()
    # estorno parcial de compra dividida, no mês da devolução
    a = App(b, u, S, '2027-01-12T15:00:00Z', {'folga-fecho': '2026-12'}); a.aba('mes'); mes(a, -1); a.clica('[data-item=jt]'); a.clica('[data-f=est]'); a.pg.screenshot(path='/tmp/t/est.png'); a.poe('#uVal', '500'); a.salva(); tem(a.texto('#fErr'), 'máximo é R$ 200,00'); a.poe('#uVal', '100'); a.salva()
    mes(a, 1); tem(a.texto('section[data-v=mes]'), 'Estorno: Jantar', '-R$ 50,00'); a.aba('hoje'); tem(a.texto('#conta'), 'Pix e débito', 'R$ 50,00', 'Sobra R$ 5.350,00')
    a.aba('acerto'); tem(a.texto('#acerto'), 'Você deve a Bia', 'R$ 50,00'); a.aba('busca'); tem(a.texto('#lTudo'), 'estornado R$ 100,00')
    # parcelas canceladas
    a.aba('mes'); a.clica('[data-item=tv]'); a.clica('[data-f=est]'); a.pg.select_option('#eComo', 'c'); a.pg.screenshot(path='/tmp/t/can.png'); assert a.js("document.querySelector('#eMes').value") == '2027-02'; a.salva(); tem(a.texto('section[data-v=mes]'), 'TV 2/6'); mes(a, 1); assert 'TV' not in a.texto('section[data-v=mes]')
    a.clica('#toast button'); tem(a.texto('section[data-v=mes]'), 'TV 3/6'); assert not a.erros, a.erros; a.fecha()
    # estorno na fatura e no gasto do dia
    a = App(b, u, S, '2026-12-25T15:00:00Z'); a.aba('mes'); a.clica('[data-item=mk]'); a.clica('[data-f=est]'); a.salva(); tem(a.texto('#conta') if a.aba('hoje') else a.js("document.querySelector('#conta').innerText").replace('\u00a0', ' '), '100,00'); a.aba('mes'); mes(a, 1); tem(a.texto('#fats'), 'R$ 100,00'); assert not a.erros, a.erros; a.fecha()
    # acerto parcial
    a = App(b, u, S, '2026-12-25T15:00:00Z'); a.aba('acerto'); a.clica('[data-a=acertar]'); a.pg.screenshot(path='/tmp/t/ac.png'); a.poe('#uVal', '30'); a.salva(); tem(a.texto('#toast'), 'Falta receber R$ 70,00'); tem(a.texto('#acerto'), 'R$ 70,00', 'passou R$ 30,00')
    a.clica('[data-a=acertar]'); a.salva(); tem(a.texto('#toast'), 'Tudo certo com Bia'); assert sum(x['valor'] for x in a.dados()['acertos'].values()) == 10000; assert not a.erros, a.erros; a.fecha()
    # backup automático, com um arquivo de mentira
    falso = "window.__g=[];window.__p='granted';window.showSaveFilePicker=async()=>({queryPermission:async()=>window.__p,requestPermission:async()=>window.__p='granted',createWritable:async()=>({write:async t=>window.__g.push(t),close:async()=>{}})});"
    a = App(b, u, S, '2026-12-25T15:00:00Z', antes=falso); a.aba('cadastro'); a.clica('#bkAb'); a.pg.wait_for_timeout(200); assert a.js('__g.length') == 1; tem(a.texto('#bkAt'), 'Ligado')
    a.js("location.hash='hoje'"); a.clica('#acao .g1'); a.poe('#fValor', '10'); a.salva(); a.pg.wait_for_timeout(200); a.pg.clock.run_for(2000); a.pg.wait_for_timeout(1800); assert a.js('__g.length') == 2, a.js('__g.length'); assert len(json.loads(a.js('__g[1]'))['dados']['itens']) == 6
    # restaurar guarda o que havia
    a.aba('cadastro'); a.pg.set_input_files('#bkR', files=[{'name': 'b.json', 'mimeType': 'application/json', 'buffer': json.dumps({'app': 'folga', 'dados': {'itens': {'r': S['itens']['r']}}}).encode()}]); a.pg.wait_for_timeout(150); a.clica('#bkOk'); assert len(a.dados()['itens']) == 1
    a.pg.wait_for_timeout(1800); assert a.js('__g.length') == 2, 'gravou por cima com poucos dados'; tem(a.texto('#bkAt'), 'bem menos dados'); a.pg.screenshot(path='/tmp/t/bk.png', full_page=True)
    a.clica('#bkV'); a.clica('#bkV'); assert len(a.dados()['itens']) == 6; assert not a.erros, a.erros; a.fecha()
print('etapa 1 ok')
