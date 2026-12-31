"""Compra no crédito feita a partir do fechamento conta no mês seguinte; a data e a fatura não mudam."""
import copy
from base import App, navegador, servidor
from exemplo import I
S = {'config': {'geral': {'eu': 'Ana', 'nome': 'Bia'}},
 'cartoes': {'a': {'nome': 'Roxo', 'fecha': 30, 'vence': 5, 'dono': 'eu'}, 'b': {'nome': 'Verde', 'fecha': 12, 'vence': 20, 'dono': 'eu'}},
 'itens': {'r': I(tipo='renda', desc='Salário', valor=700000, data='2026-10-05', rep='mensal', meio='renda')}}
Q = '2026-12-31T15:00:00Z'
def tem(t, *ps):
    for p in ps: assert p in t, (p, t)
def com(**itens): d = copy.deepcopy(S); d['itens'].update(itens); return d
def G(v, data, meio='a', **k): return I(tipo='gasto', desc=k.pop('desc', 'Tênis'), valor=v, data=data, meio=meio, **k)
def anda(a, n): a.js(f"for(let i=0;i<{abs(n)};i++)document.querySelector('section[data-v=mes] [data-a=\"m{'+' if n > 0 else '-'}\"]').click()"); a.pg.wait_for_timeout(60)
def creditos(a, ate=5):  # o total de cada cartão, de dois meses atrás até "ate" meses à frente
    a.aba('mes'); anda(a, -2); r = {}
    for k in range(-2, ate + 1):
        for g, v in a.js("[...document.querySelectorAll('#grupos [data-abre^=\"g:c\"]')].map(e=>[e.dataset.abre.slice(3),e.querySelector('.num').textContent])"): r[k, g] = v.replace('R$', '').strip()
        anda(a, 1)
    anda(a, -ate - 1); return r
def fim(a): assert not a.erros, a.erros; a.fecha()

with navegador() as b, servidor() as u:
    # o caso que apareceu no uso: hoje é 31/12, o cartão fechou dia 30
    a = App(b, u, S, Q); folga, dia = a.texto('#livH'), a.texto('#big'); a.lanca('100', 'compras', meio='a'); tem(a.texto('#lS'), 'Conta em janeiro', 'Roxo já fechou'); a.clica('[data-l=x]')
    assert (a.texto('#livH'), a.texto('#big')) == (folga, dia), 'mexeu na folga de dezembro'; tem(a.texto('#ult'), '100,00', 'conta em janeiro'); tem(a.conta(), 'Roxo e Verde já fecharam: compra neles conta em janeiro')
    assert [i['data'] for i in a.dados()['itens'].values() if i['tipo'] == 'gasto'] == ['2026-12-31']
    assert creditos(a) == {(1, 'a'): '100,00'}; anda(a, 2); a.abre('[data-abre=pagar]'); tem(a.texto('#fats'), 'vencem em fevereiro', 'vence 05/02', '100,00'); anda(a, -2)
    # o calendário e a semana seguem a data da compra
    a.abre('[data-abre=cal],[data-dob]'); a.clica('[data-dia="2026-12-31"]'); tem(a.texto('#dia'), '100,00'); a.aba('hoje'); tem(a.texto('#semH'), '100,00')
    # editar mostra o mês certo, e voltar a data para antes do fechamento traz de volta
    a.clica('#ult [data-item]'); tem(a.texto('#prev'), 'em janeiro de 2027', 'fevereiro'); a.poe('#fData', '2026-12-29'); tem(a.texto('#prev'), 'em dezembro de 2026', 'janeiro'); a.salva(); assert creditos(a) == {(0, 'a'): '100,00'}; fim(a)
    # Pix não muda, e a virada do cartão é no próprio dia do fechamento
    a = App(b, u, S, Q); a.lanca('100', meio='pix'); assert 'Conta em' not in a.texto('#lS'); fim(a)
    a = App(b, u, com(x=G(1000, '2026-12-29'), y=G(2000, '2026-12-30'), z=G(4000, '2026-12-11', 'b'), w=G(8000, '2026-12-12', 'b'), v=G(16000, '2026-11-30')), Q); assert creditos(a) == {(0, 'a'): '170,00', (1, 'a'): '20,00', (0, 'b'): '40,00', (1, 'b'): '80,00'}, creditos(a); fim(a)
    # parcelas andam juntas, com a data de cada cobrança
    a = App(b, u, com(x=G(30000, '2026-12-31', rep='parcelada', n=3, base='total', ini=1)), Q); assert creditos(a) == {(k, 'a'): '100,00' for k in (1, 2, 3)}; fim(a)
    # já na 4ª de 6, com a fatura escolhida
    a = App(b, u, com(x=G(10000, '2026-12-01', 'a', rep='parcelada', n=6, base='parcela', ini=4, fat='2027-01')), Q); assert creditos(a) == {(k, 'a'): '100,00' for k in (0, 1, 2)}; fim(a)
    # a fatura escolhida à mão manda no mês
    a = App(b, u, com(x=G(10000, '2026-12-31', fat='2027-01')), Q); assert creditos(a) == {(0, 'a'): '100,00'}; fim(a)
    # conta mensal: ajuste, reajuste e fim continuam presos ao mês da cobrança
    m = lambda **k: com(x=G(10000, '2026-10-31', rep='mensal', desc='Curso', **k))
    a = App(b, u, m(ajustes={'2026-12': 5000}, fx=[{'de': '2027-01', 'valor': 7000}], fim='2027-02'), Q); assert creditos(a) == {(-1, 'a'): '100,00', (0, 'a'): '100,00', (1, 'a'): '50,00', (2, 'a'): '70,00', (3, 'a'): '70,00'}, creditos(a)
    a.aba('mes'); a.abre('[data-abre=cal],[data-dob]'); a.clica('[data-dia="2026-12-31"]'); tem(a.texto('#dia'), 'Curso', '50,00'); fim(a)
    # conta do ano separada aos poucos soma zero e é coberta no mês em que pesa
    a = App(b, u, com(x=G(12000, '2027-03-31', rep='anual', desc='Anuidade', sep='2026-12')), Q); c = creditos(a, 5); assert c == {(4, 'a'): '120,00'}, c; tem(a.conta(), '30,00'); fim(a)
    # estorno entra no mês da fatura em que volta
    a = App(b, u, com(x=G(10000, '2026-12-10', est=[{'data': '2026-12-31', 'valor': 4000}])), Q); assert creditos(a) == {(0, 'a'): '100,00', (1, 'a'): '-40,00'}, creditos(a); fim(a)
    # relatório: o dia a dia segue a compra, e a lista do mês traz a data real
    a = App(b, u, com(x=G(10000, '2026-12-31', desc='Tênis'), y=G(3000, '2027-01-05', 'pix', desc='Feira')), '2027-01-20T15:00:00Z', {'folga-fecho': '2026-12'}); a.aba('mes'); a.clica('#resumo'); a.clica('#fsC [data-rel^="m:"]'); t = a.texto('#fsC'); tem(t, 'Tênis', '31/12, Roxo', 'Dia mais caro: 05/01'); fim(a)
    # E se eu comprar, com o cartão já fechado
    a = App(b, u, S, Q, {'folga-meio': 'a'}); a.aba('plano'); a.abre('[data-abre=sim]'); a.poe('#sV', '300'); tem(a.texto('#sOut'), 'em janeiro'); a.fecha()
    a = App(b, u, S, Q, {'folga-meio': 'pix'}); a.aba('plano'); a.abre('[data-abre=sim]'); a.poe('#sV', '300'); tem(a.texto('#sOut'), 'em dezembro'); fim(a)
print('fechamento ok')
