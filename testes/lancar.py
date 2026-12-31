"""Lançar em sequência: digita o valor, toca na categoria e já está salvo, com a tela aberta para o próximo."""
import copy
from base import App, navegador, servidor
from exemplo import DADOS
def tem(t, *ps):
    for p in ps: assert p in t, (p, t)
Q = '2026-12-25T15:00:00Z'
VR = {'nome': 'Refeição', 'tipo': 'vr', 'valor': 80000, 'dia': 1, 'acumula': True, 'saldo': 30000, 'data': '2026-12-20', 'ja': []}
def novos(a): return [v for k, v in a.dados()['itens'].items() if k not in DADOS['itens']]
def fim(a): assert not a.erros, a.erros; a.fecha()
aberta = lambda a: a.js("document.querySelector('#lan').open")

with navegador() as b, servidor() as u:
    # dois toques por gasto, um atrás do outro
    a = App(b, u, DADOS, Q); folga = a.texto('#livH'); a.clica('#lanc'); assert aberta(a); tem(a.texto('#lS'), 'Já fica salvo')
    a.clica('[data-l=mud]'); a.clica('[data-lp=pix]'); a.clica('[data-l=ok]')
    a.clica('[data-lc=mercado]'); tem(a.texto('#lE'), 'Digite o valor'); assert not novos(a)
    for k in ('3', '2', '00'): a.pg.tap(f'#lK [data-k="{k}"]')
    assert a.texto('#lN') == '32,00'; a.pg.tap('[data-lc=mercado]'); a.pg.wait_for_timeout(300)
    g = novos(a); assert len(g) == 1 and (g[0]['valor'], g[0]['cat'], g[0]['desc'], g[0]['meio'], g[0]['data'], g[0]['parte'], g[0]['rep']) == (3200, 'mercado', 'Mercado', 'pix', '2026-12-25', 100, 'unica'), g
    assert aberta(a) and a.texto('#lN') == '0,00'; tem(a.texto('#lS'), 'Mercado, R$ 32,00', 'Desfazer')
    a.lanca('18,70', 'transporte'); assert [x['valor'] for x in novos(a)] == [3200, 1870]; a.pg.screenshot(path='/tmp/t/lan.png')
    a.clica('[data-l=x]'); assert not aberta(a); tem(a.texto('#toast'), '2 gastos', 'R$ 50,70'); assert a.texto('#livH') != folga; tem(a.texto('#ult'), '18,70', '32,00'); fim(a)

    # desfazer devolve o valor, para tocar na categoria certa
    a = App(b, u, DADOS, Q); a.lanca('45,90', 'casa'); a.clica('#lS [data-l=desf]'); assert not novos(a) and a.texto('#lN') == '45,90'; tem(a.texto('#lS'), 'Desfeito'); a.clica('[data-lc=comer]'); g = novos(a); assert len(g) == 1 and (g[0]['valor'], g[0]['cat']) == (4590, 'comer'), g
    # e o aviso de quando a tela fecha também desfaz
    a.clica('[data-l=x]'); a.clica('#toast button'); assert not novos(a); fim(a)

    # igual no mesmo dia: salva e avisa. Apagar número e teclado de verdade
    a = App(b, u, DADOS, Q); a.lanca('7'); a.lanca('7'); assert len(novos(a)) == 2; tem(a.texto('#lS'), 'Já havia um igual'); a.tecla('123'); a.clica('#lK [data-k=x]'); assert a.texto('#lN') == '0,12'
    a.pg.keyboard.press('5'); assert a.texto('#lN') == '1,25'; a.pg.keyboard.press('Backspace'); assert a.texto('#lN') == '0,12'
    # valor digitado não se perde sem querer
    a.clica('[data-l=x]'); assert aberta(a); tem(a.texto('#lE'), 'R$ 0,12 ainda não foi salvo'); a.clica('[data-l=x]'); assert not aberta(a) and len(novos(a)) == 2; fim(a)

    # cartão fica para a próxima vez; pessoa e data, só enquanto a tela está aberta; nome e parcelas, só para um gasto
    a = App(b, u, DADOS, Q); a.clica('#lanc'); a.clica('[data-l=mud]'); a.clica('[data-lp=b]'); a.clica('[data-lw=p1]'); a.clica('[data-ld="2026-12-24"]'); a.clica('[data-ln="3"]'); a.poe('#lO', 'Fone'); a.pg.screenshot(path='/tmp/t/lanm.png'); a.clica('[data-l=ok]')
    tem(a.texto('#lQ'), 'Verde', 'com Bia', 'ontem', '3x', 'Fone'); a.lanca('300', 'compras'); a.lanca('20', 'lazer'); g = novos(a)
    assert (g[0]['desc'], g[0]['rep'], g[0]['n'], g[0]['base'], g[0]['ini'], g[0]['valor'], g[0]['div'], g[0]['parte'], g[0]['meio'], g[0]['data']) == ('Fone', 'parcelada', 3, 'total', 1, 30000, {'modo': 'igual', 'com': ['p1'], 'eu': True}, 50, 'b', '2026-12-24'), g[0]
    assert (g[1]['desc'], g[1]['rep'], g[1]['parte'], g[1]['meio'], g[1]['data']) == ('Lazer', 'unica', 50, 'b', '2026-12-24'), g[1]
    a.clica('[data-l=x]'); a.clica('#lanc'); t = a.texto('#lQ'); tem(t, 'Verde', 'só eu', 'hoje'); assert 'Fone' not in t and 'Bia' not in t; fim(a)

    # nome conhecido traz a categoria; sem nome e sem categoria é "Gasto"
    a = App(b, u, DADOS, Q); a.clica('#lanc'); a.clica('[data-l=mud]'); a.poe('#lO', 'loja xpto'); a.clica('[data-l=ok]'); a.lanca('15'); a.lanca('9'); g = novos(a); assert g[0].get('cat') == 'lazer' and (g[1]['desc'], g[1].get('cat')) == ('Gasto', None), g
    # todas as categorias ficam atrás de Mais
    n = a.js("document.querySelectorAll('#lC [data-lc]').length"); a.clica('[data-l=todas]'); assert a.js("document.querySelectorAll('#lC [data-lc]').length") > n == 7
    # o valor digitado vai junto para o formulário completo e para as outras abas
    a.tecla('5000'); a.clica('[data-l=mud]'); a.clica('[data-l=form]'); assert a.js("document.querySelector('#fValor').value") == '50,00'; a.clica('#f [data-f=x]')
    a.clica('#lanc'); a.clica('[data-l=boleto]'); tem(a.texto('#f'), 'Boleto'); a.clica('[data-f=abG]'); assert aberta(a); a.clica('[data-l=importa]'); tem(a.texto('#f'), 'Fatura'); fim(a)

    # vale: não parcela, mostra quanto resta e não mexe na folga
    d = copy.deepcopy(DADOS); d['vales'] = {'vr': VR}; a = App(b, u, d, Q); folga = a.texto('#big'); a.lanca('32', 'comer', meio='vr'); tem(a.texto('#lS'), 'Restam R$ 268,00 em Refeição'); a.clica('[data-l=mud]'); assert not a.pg.locator('#lan [data-ln]').count(); a.clica('[data-l=ok]'); a.clica('[data-l=x]'); assert a.texto('#big') == folga; tem(a.texto('#vlH'), '268,00'); fim(a)

    # o voltar do celular fecha um passo por vez
    a = App(b, u, DADOS, Q); a.clica('#lanc'); a.clica('[data-l=mud]'); a.js("document.querySelector('#lan').dispatchEvent(new Event('cancel',{cancelable:true}))"); a.pg.wait_for_timeout(100); assert aberta(a) and not a.js("document.querySelector('#lan').classList.contains('muda')")
    a.pg.keyboard.press('Escape'); a.pg.wait_for_timeout(200); assert not aberta(a); fim(a)
print('lançar ok')
