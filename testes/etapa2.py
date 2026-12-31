"""Dinheiro na conta até o salário, contas do ano e simulador com o gasto do dia a dia."""
from base import App, navegador, servidor
from exemplo import I, d
S = {'config': {'geral': {'eu': 'Ana', 'nome': 'Bia'}}, 'cartoes': {'a': {'nome': 'Roxo', 'fecha': 25, 'vence': 5, 'dono': 'eu'}}, 'itens': {
 'r': I(tipo='renda', desc='Salário', valor=700000, data='2026-08-19', rep='mensal', meio='renda'),
 'al': I(tipo='boleto', desc='Aluguel', valor=160000, data='2026-08-10', rep='mensal', meio='boleto'),
 'mk': I(tipo='gasto', desc='Mercado', valor=90000, data='2026-12-05', meio='a')}}
def tem(t, *ps):
    for p in ps: assert p in t, (p, t)
def mes(a, n, v='mes'): a.js(f"for(let i=0;i<{abs(n)};i++)document.querySelector('section[data-v={v}] [data-a=\"m{'+' if n>0 else '-'}\"]').click()")
def sobra(a, n):  # em Mês, tocar no arco de um mês que ainda vem abre a conta dele
    if not n: t = a.conta(); a.aba('mes'); return t
    mes(a, n); a.clica('#meia'); t = a.texto('#fsC'); a.clica('[data-a=fsx]'); mes(a, -n); return t
def copia(**itens): return {**S, 'itens': {**S['itens'], **itens}}

with navegador() as b, servidor() as u:
    # ---- dinheiro na conta
    a = App(b, u, S, '2026-12-25T15:00:00Z'); a.aba('mes'); a.abre('[data-abre=pagar]'); tem(a.texto('#avisos'), 'Vai dar até o próximo salário?')
    a.clica('[data-a=conta]'); a.salva(); tem(a.texto('#fErr'), 'Digite o saldo'); a.poe('#uVal', '3.000,00'); a.salva()
    tem(a.texto('#avisos'), 'Faltam R$ 1.100,00 na conta em 10/01', 'Contando Aluguel, que já venceu')
    a.clica('#avisos [data-pago], #avisos input'); tem(a.texto('#avisos'), 'O dinheiro da conta dá até 19/01 e sobram R$ 500,00'); a.pg.screenshot(path='/tmp/t/conta1.png')   # 3000 - 900 (fatura 5/1) - 1600 (aluguel 10/1)
    a.clica('[data-a=conta]'); tem(a.texto('#f'), 'Fatura Roxo', '− R$ 900,00', 'Aluguel', '− R$ 1.600,00', 'Sobra', 'R$ 500,00'); a.pg.screenshot(path='/tmp/t/conta2.png')
    a.poe('#uVal', '2000'); a.salva(); tem(a.texto('#avisos'), 'Faltam R$ 500,00 na conta em 10/01')
    a.clica('#toast button'); tem(a.texto('#avisos'), 'sobram R$ 500,00')
    dd = a.dados(); assert not a.erros, a.erros; a.fecha()
    # dias depois: fatura paga sai do saldo, Pix novo também, e o salário entra
    dd['pagos'] |= {'fata-2027-01': {'em': '2027-01-05'}}; dd['itens']['px'] = I(tipo='gasto', desc='Feira', valor=5000, data='2027-01-06', meio='pix')
    a = App(b, u, dd, '2027-01-08T15:00:00Z', {'folga-fecho': '2026-12'}); a.aba('mes'); a.abre('[data-abre=pagar]'); a.clica('[data-a=conta]'); t = a.texto('#f'); tem(t, 'Estimado hoje', 'Sobra', 'R$ 450,00'); assert 'atualizar' in a.texto('#avisos'); a.fecha()
    a = App(b, u, dd, '2027-01-20T15:00:00Z', {'folga-fecho': '2026-12'}); a.aba('mes'); a.abre('[data-abre=pagar]'); a.clica('[data-a=conta]'); t = a.texto('#f'); tem(t, 'R$ 9.050,00', 'Aluguel'); a.fecha()
    # ---- contas do ano
    a = App(b, u, S, '2026-12-25T15:00:00Z'); a.aba('plano'); a.pg.locator('#anuais').scroll_into_view_if_needed(); a.clica('[data-a=anual]')
    a.poe('#fDesc', 'IPVA'); a.poe('#fValor', '1200'); a.poe('#fData', '2027-04-10'); tem(a.texto('#bAno'), 'R$ 300,00 por mês', 'março'); tem(a.texto('#prev'), 'todo ano')
    antes = a.dados(); a.clica('#fSep'); a.pg.screenshot(path='/tmp/t/ano1.png'); a.salva(); a.aba('mes')
    for k, e in ((0, 300), (3, 300)): tem(sobra(a, k), f'Separar para contas do ano − R$ {e},00', 'Sobra R$ 4.200,00' if not k else 'Sobra R$ 5.100,00')
    t = sobra(a, 4); tem(t, 'Já separado para contas do ano R$ 1.200,00', 'Boletos − R$ 2.800,00', 'Sobra R$ 5.400,00'); t = sobra(a, 5); tem(t, 'Separar para contas do ano − R$ 109,09'); tem(a.conta(), 'Separar para contas do ano − R$ 300,00')
    a.aba('plano'); a.pg.locator('#anuais').scroll_into_view_if_needed(); a.pg.screenshot(path='/tmp/t/ano2.png'); tem(a.texto('#anuais'), 'R$ 1.200,00 por ano', 'R$ 100,00 por mês', 'separando R$ 300,00')
    dd = a.dados(); assert not a.erros, a.erros; a.fecha()
    # soma do que foi separado = valor da conta, também com divisão que não dá conta exata
    for v, div, parte in ((100001, None, 100), (100001, d('p1', 'p2'), 33.33)):
        x = copia(iv=I(tipo='boleto', desc='IPTU', valor=v, data='2027-03-10', rep='anual', meio='boleto', sep='2026-12', parte=parte, **({'div': div} if div else {})))
        c = lambda s: int(s.replace('.', '').replace(',', '')); m = v if parte == 100 else v - 2 * (v // 3)
        a = App(b, u, x, '2026-12-25T15:00:00Z'); a.aba('mes'); g = [c(sobra(a, k).split('Separar para contas do ano − R$ ')[1].split()[0]) for k in range(3)]; dev = c(sobra(a, 3).split('Já separado para contas do ano R$ ')[1].split()[0])
        assert sum(g) == dev and dev == m, (g, dev, m); assert not a.erros, a.erros; a.fecha()
    # editar o valor da anual em diante, e só aparece no mês certo
    a = App(b, u, dd, '2026-12-25T15:00:00Z'); a.aba('mes'); assert 'IPVA' not in a.texto('section[data-v=mes]'); mes(a, 4); a.abre(); tem(a.texto('section[data-v=mes]'), 'IPVA'); mes(a, 12); a.abre(); tem(a.texto('section[data-v=mes]'), 'IPVA')
    a.clica('[data-item]:has-text("IPVA")'); a.poe('#fValor', '1500'); tem(a.texto('#bEsc'), 'Em todos os anos'); a.pg.screenshot(path='/tmp/t/ano3.png'); a.salva(); mes(a, -12); t = a.texto('#grupos'); tem(t, 'R$ 2.800,00'); mes(a, 12); t = a.texto('#grupos'); tem(t, 'R$ 3.100,00'); assert not a.erros, a.erros; a.fecha()
    # ---- simulador
    H = copia(**{f'g{m}{k}': I(tipo='gasto', desc='Mercado', valor=60000, data=f'2026-{m:02}-{3 + 4 * k:02}', meio='pix') for m in (9, 10, 11) for k in range(5)})
    for dados, v, ps in ((S, '1000', ('Cabe.', 'só o que já foi lançado')), (H, '1000', ('Cabe.', 'Já contando os R$ 3.000,00 por mês')), (H, '4200', ('Aperta.', 'no vermelho')), (H, '9000', ('ficaria',))):
        a = App(b, u, dados, '2026-12-25T15:00:00Z', {'folga-fecho': '2026-11'}); a.aba('plano'); a.abre('[data-abre=sim]'); a.poe('#sV', v); t = a.texto('#sOut'); print(t); tem(t, *ps); a.pg.locator('#sim').scroll_into_view_if_needed(); a.pg.screenshot(path=f'/tmp/t/sim{v}.png')
        a.aba('mes'); a.abre('[data-abre=fut]'); t = a.texto('#fut'); assert ('R$ 2.400' in t) == (dados is H), t
        if dados is H: a.pg.locator('#fut').scroll_into_view_if_needed(); a.pg.screenshot(path='/tmp/t/fut.png')
        assert not a.erros, a.erros; a.fecha()
print('etapa 2 ok')
