"""Vale alimentação e refeição: saldo próprio, recarga mensal e gastos que não mexem na folga."""
import copy, json
from base import App, navegador, servidor
from exemplo import DADOS
def tem(t, *ps):
    for p in ps: assert p in t, (p, t)
def nao(t, *ps):
    for p in ps: assert p not in t, (p, t)
def com(vales, **itens):
    d = copy.deepcopy(DADOS); d['vales'] = vales; d['itens'].update(itens); return d
def G(valor, data, meio='va', **k): return {'tipo': 'gasto', 'desc': 'Feira', 'valor': valor, 'data': data, 'parte': 100, 'rep': 'unica', 'meio': meio, **k}
VA = {'nome': 'Alelo', 'tipo': 'va', 'valor': 60000, 'dia': 5, 'acumula': True, 'saldo': 30000, 'data': '2026-12-20', 'ja': []}
DEZ, JAN = '2026-12-25T15:00:00Z', '2027-01-06T15:00:00Z'
vale = lambda a: a.texto('#vlH')

with navegador() as b, servidor() as u:
    # sem vale cadastrado, nada muda na tela Hoje nem no lançamento
    a = App(b, u, DADOS, DEZ); assert not a.pg.is_visible('#vlH'); folga0, conta0 = a.texto('#big'), a.conta()
    a.formulario(); nao(a.texto('#f'), 'Alelo'); assert not a.erros, a.erros; a.fecha()

    # cadastro: nome automático, saldo e recarga
    a = App(b, u, DADOS, DEZ); a.aba('cadastro'); a.clica('[data-a=vale]'); a.salva(); tem(a.texto('#fErr'), 'recarga')
    a.poe('#vRec', '600'); a.poe('#vDia', '5'); a.salva(); tem(a.texto('#fErr'), 'saldo')
    a.poe('#vSal', '300'); a.salva()
    v = list(a.dados()['vales'].values()); assert len(v) == 1 and (v[0]['nome'], v[0]['tipo'], v[0]['valor'], v[0]['dia'], v[0]['saldo'], v[0]['data'], v[0]['acumula']) == ('Vale alimentação', 'va', 60000, 5, 30000, '2026-12-25', True), v
    tem(a.texto('#lVale'), 'Vale alimentação', 'R$ 600,00', 'dia 5')
    # 300 em 11 dias, de 25/12 a 04/01
    a.aba('hoje'); tem(vale(a), 'Vale alimentação', 'R$ 300,00', 'R$ 27 por dia até 05/01'); assert not a.erros, a.erros; a.fecha()

    # o gasto no vale sai do vale; a folga, as contas do mês e a semana ficam iguais
    a = App(b, u, com({'va': VA}), DEZ); assert a.texto('#big') == folga0
    sem0 = a.texto('#semH .num')
    a.formulario(); a.poe('#fValor', '80'); a.clica('[data-chip=fMeio][data-v=va]')
    assert not a.pg.locator('[data-chip=fRep]').first.is_visible()  # vale não parcela nem se repete
    tem(a.texto('#prev'), 'Alelo', 'não da sua folga', 'R$ 220,00'); a.salva(); tem(a.texto('#toast'), 'R$ 220,00')
    g = [i for i in a.dados()['itens'].values() if i['meio'] == 'va']; assert len(g) == 1 and (g[0]['valor'], g[0]['cat'], g[0]['desc'], g[0]['rep']) == (8000, 'mercado', 'Mercado', 'unica'), g
    assert (a.texto('#big'), a.conta(), a.texto('#semH .num')) == (folga0, conta0, sem0); tem(vale(a), 'R$ 220,00')
    # o próximo lançamento já abre no vale; desfazer devolve o saldo
    a.clica('#toast button'); tem(vale(a), 'R$ 300,00'); a.clica('#lanc'); tem(a.texto('#lQ'), 'Alelo'); a.formulario(); assert a.js("document.querySelector('[data-chip=fMeio][data-v=va]').getAttribute('aria-pressed')") == 'true'
    # passou do saldo: avisa, mas deixa salvar
    a.poe('#fValor', '350'); tem(a.texto('#prev'), 'R$ 50,00', 'a mais'); a.salva(); tem(vale(a), '− R$ 50,00', 'Confira'); assert not a.erros, a.erros; a.fecha()

    # nas outras telas o gasto aparece com o nome do vale, fora dos totais em dinheiro
    d = com({'va': VA}, f1=G(8000, '2026-12-22'), f2=G(10000, '2026-12-23', div={'modo': 'igual', 'com': ['p1'], 'eu': True}, parte=50))
    a = App(b, u, d, DEZ); r = App(b, u, DADOS, DEZ)
    a.aba('mes'); r.aba('mes'); [x.abre('[data-abre=fut]') for x in (a, r)]; assert a.texto('#resumo') == r.texto('#resumo'); tem(a.texto('#grupos'), 'Alelo', 'fora da sua folga', 'R$ 180,00'); assert a.texto('#fut') == r.texto('#fut')
    a.aba('plano'); tem(a.texto('#cats [data-cat=mercado]'), 'mais R$ 130,00 no vale'); a.clica('#cats [data-cat=mercado]'); tem(a.texto('#f'), 'Feira', 'Alelo'); a.clica('#f [data-f=x]')
    a.aba('busca'); a.poe('#busca', 'feira'); tem(a.texto('#lTudo'), 'Alelo'); nao(a.texto('#lTudo'), 'Pix'); a.poe('#busca', ''); a.clica('#filt [data-filt="c:va"]'); tem(a.texto('#bQ'), '2 lançamentos')
    # dividido: a pessoa deve a parte dela, como em qualquer pagamento seu
    a.aba('acerto'); r.aba('acerto'); a.js("document.querySelectorAll('[data-abre^=ac]').forEach(e=>e.click())"); tem(a.texto('#acerto'), 'Alelo', 'R$ 50,00')
    a.aba('mes'); a.abre('[data-abre=cal]'); a.clica('[data-dia="2026-12-22"]'); tem(a.texto('#dia'), 'Feira', 'Alelo'); a.aba('hoje')
    a.clica('#semH button'); tem(a.texto('#fsC'), 'No vale', 'R$ 130,00'); a.clica('#fsC [data-rel]'); tem(a.texto('#fsC'), 'No vale'); a.clica('[data-a=fsx]')
    a.aba('mes'); a.clica('#meia'); tem(a.texto('#fsC'), 'No vale'); a.clica('#fsC [data-rel]'); tem(a.texto('#fsC'), 'Alelo', 'R$ 180,00')
    assert not a.erros and not r.erros, (a.erros, r.erros); a.fecha(); r.fecha()

    # recarga: soma no dia certo e acumula
    gastos = dict(f1=G(8000, '2026-12-22'), f2=G(5000, '2027-01-05'), f3=G(1000, '2026-12-10'))
    a = App(b, u, com({'va': VA}, **gastos), JAN); tem(vale(a), 'R$ 770,00', '05/02'); a.fecha()  # 300 - 80 + 600 - 50; o de 10/12 é anterior ao saldo
    # sem acumular, a sobra se perde na recarga
    a = App(b, u, com({'va': {**VA, 'acumula': False}}, **gastos), DEZ); tem(vale(a), 'R$ 220,00', 'zera'); a.fecha()
    a = App(b, u, com({'va': {**VA, 'acumula': False}}, **gastos), JAN); tem(vale(a), 'R$ 550,00'); a.fecha()
    # dia 31 cai no último dia dos meses curtos
    a = App(b, u, com({'va': {**VA, 'dia': 31}}), '2027-02-28T15:00:00Z'); tem(vale(a), 'R$ 2.100,00', '31/03'); a.fecha()
    # estorno volta para o vale
    a = App(b, u, com({'va': VA}, f1=G(8000, '2026-12-22', est=[{'data': '2026-12-24', 'valor': 3000}])), DEZ); tem(vale(a), 'R$ 250,00'); assert a.texto('#big') == folga0; a.fecha()

    # conferir o saldo: vale o do cartão, sem descontar de novo o que já foi lançado
    a = App(b, u, com({'va': VA}, f1=G(8000, '2026-12-25')), DEZ); a.clica('#vlH button'); tem(a.texto('#f'), 'R$ 220,00', 'Feira 25/12'); a.clica('[data-f=vConf]'); a.poe('#uVal', '195,50'); a.salva(); tem(vale(a), 'R$ 195,50')
    a.clica('#vlH button'); a.clica('[data-f=vGasto]'); tem(a.texto('#lQ'), 'Alelo'); a.lanca('10'); a.clica('[data-l=x]'); tem(vale(a), 'R$ 185,50'); assert not a.erros, a.erros; a.fecha()
    # quem não lança cada compra confere o saldo e lança só a diferença
    a = App(b, u, com({'va': VA}), DEZ); a.clica('#vlH button'); a.clica('[data-f=vConf]'); a.poe('#uVal', '310'); assert not a.pg.is_visible('[data-f=vDif]'); a.poe('#uVal', '180'); tem(a.texto('#vcR'), 'R$ 120,00'); a.clica('[data-f=vDif]'); g = [i for i in a.dados()['itens'].values() if i['meio'] == 'va']; assert len(g) == 1 and (g[0]['valor'], g[0]['cat'], g[0]['data']) == (12000, 'mercado', '2026-12-25'), g
    tem(vale(a), 'R$ 180,00'); assert a.texto('#big') == folga0; a.clica('#toast button'); tem(vale(a), 'R$ 300,00'); assert len(a.dados()['itens']) == len(DADOS['itens']); assert not a.erros, a.erros; a.fecha()
    # recarga que caiu antes do dia não entra duas vezes
    a = App(b, u, com({'va': VA}), '2027-01-03T15:00:00Z'); a.clica('#vlH button'); a.clica('[data-f=vConf]'); tem(a.texto('#f'), 'recarga de 05/01'); a.poe('#uVal', '900'); a.clica('#vCaiu'); a.salva(); tem(vale(a), 'R$ 900,00', '05/02')
    x = a.dados(); a.fecha(); a = App(b, u, x, JAN); tem(vale(a), 'R$ 900,00', '05/02'); a.fecha()
    # e a que atrasou entra depois
    a = App(b, u, com({'va': VA}), JAN); a.clica('#vlH button'); a.clica('[data-f=vConf]'); a.poe('#uVal', '300'); a.clica('#vCaiu'); a.salva(); tem(vale(a), 'R$ 300,00', 'esperando a recarga'); x = a.dados(); a.fecha()
    a = App(b, u, x, '2027-01-07T15:00:00Z'); tem(vale(a), 'R$ 900,00', '05/02'); a.fecha()

    # mudar o valor da recarga não mexe no que já passou
    a = App(b, u, com({'va': VA}), JAN); tem(vale(a), 'R$ 900,00'); a.clica('#vlH button'); a.clica('[data-f=vEdit]'); a.poe('#vRec', '700'); a.salva(); tem(vale(a), 'R$ 900,00'); a.clica('#vlH button'); tem(a.texto('#f'), 'R$ 700,00'); x = a.dados(); a.fecha()
    a = App(b, u, x, '2027-02-06T15:00:00Z'); tem(vale(a), 'R$ 1.600,00'); a.fecha()
    # mudar o dia também não: a de janeiro já caiu no dia 5, e a próxima vem em 20/02
    a = App(b, u, com({'va': VA}), JAN); a.clica('#vlH button'); a.clica('[data-f=vEdit]'); a.poe('#vDia', '20'); a.salva(); tem(vale(a), 'R$ 900,00', '20/02'); a.fecha()
    # corrigir o dia antes da primeira recarga troca o dia de uma vez
    a = App(b, u, com({'va': {**VA, 'dia': 28}}), DEZ); tem(vale(a), '28/12'); a.clica('#vlH button'); a.clica('[data-f=vEdit]'); a.poe('#vDia', '5'); a.salva(); tem(vale(a), 'R$ 300,00', '05/01'); a.fecha()

    # com gastos, não apaga: encerra. A recarga para, os gastos continuam no vale e dá para voltar a usar
    a = App(b, u, com({'va': VA}, f1=G(8000, '2026-12-22')), DEZ); a.clica('#vlH button'); a.clica('[data-f=vEdit]'); tem(a.texto('#f'), 'Encerrar'); a.clica('[data-f=vFim]'); a.clica('[data-f=vFim]'); assert not a.pg.is_visible('#vlH'); assert a.texto('#big') == folga0
    a.clica('#lanc'); a.clica('[data-l=mud]'); nao(a.texto('#lan'), 'Alelo'); a.clica('[data-l=form]'); nao(a.texto('#f'), 'Alelo'); a.clica('#f [data-f=x]'); a.aba('busca'); a.poe('#busca', 'feira'); tem(a.texto('#lTudo'), 'Alelo')
    a.aba('cadastro'); tem(a.texto('#lVale'), 'encerrado'); a.clica('#lVale button'); a.clica('[data-f=vVolta]'); a.aba('hoje'); tem(vale(a), 'R$ 220,00'); assert not a.erros, a.erros; a.fecha()
    # sem gastos, apaga
    a = App(b, u, com({'va': VA}), DEZ); a.clica('#vlH button'); a.clica('[data-f=vEdit]'); a.clica('[data-f=del]'); a.clica('[data-f=del]'); assert not a.dados()['vales']; a.clica('#toast button'); tem(vale(a), 'R$ 300,00'); assert not a.erros, a.erros; a.fecha()

    # dois vales; refeição já sugere Restaurante; simulador parcelado não cai no vale
    a = App(b, u, com({'va': VA, 'vr': {**VA, 'nome': 'Refeição', 'tipo': 'vr', 'valor': 80000, 'dia': 1}}), DEZ, ); tem(vale(a), 'Alelo', 'Refeição')
    a.formulario(); a.poe('#fValor', '32'); a.clica('[data-chip=fMeio][data-v=vr]'); a.salva(); g = [i for i in a.dados()['itens'].values() if i['meio'] == 'vr']; assert g[0]['cat'] == 'comer', g
    a.aba('plano'); a.abre('[data-abre=sim]'); a.poe('#sV', '300'); a.poe('#sN', '3'); a.clica('#sAdd'); assert a.js("document.querySelector('#fMeio').value") == 'a' and a.js("document.querySelector('#fRep').value") == 'parcelada'; assert not a.erros, a.erros; a.fecha()

    # trocar de cartão para vale numa compra parcelada vira gasto único do vale
    a = App(b, u, com({'va': VA}), DEZ); a.aba('busca'); a.poe('#busca', 'tv'); a.clica('#lTudo [data-item=tv]'); a.clica('[data-chip=fMeio][data-v=va]'); tem(a.texto('#prev'), 'já estava no saldo'); a.salva(); g = a.dados()['itens']['tv']; assert (g['meio'], g['rep'], 'n' in g, 'fat' in g) == ('va', 'unica', False, False), g; a.fecha()

    # backup leva e traz os vales
    a = App(b, u, DADOS, DEZ); a.aba('cadastro'); p = '/tmp/t/vale.json'; json.dump({'app': 'folga', 'versao': 1, 'dados': com({'va': VA})}, open(p, 'w')); a.pg.set_input_files('#bkR', p); a.pg.wait_for_timeout(200); a.clica('#bkOk'); assert a.dados()['vales'] == {'va': VA}; a.aba('hoje'); tem(vale(a), 'R$ 300,00'); assert not a.erros, a.erros; a.fecha()
    # vale sem data ou dia, de um arquivo estragado, não derruba o app
    a = App(b, u, com({'x': {'nome': 'X'}}), DEZ); assert not a.pg.is_visible('#vlH') and a.texto('#big') == folga0; assert not a.erros, a.erros; a.fecha()
print('vale ok')
