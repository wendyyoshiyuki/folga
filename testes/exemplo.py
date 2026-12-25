"""Dados inventados que cobrem cartões, parcelas, divisões e contas mensais."""
def I(**k): return {'parte': 100, 'rep': 'unica', **k}
def d(*c, **k): return {'modo': 'igual', 'com': list(c), 'eu': True, **k}
DADOS = {
 'config': {'geral': {'eu': 'Ana', 'nome': 'Bia', 'pessoas': [{'id': 'p1', 'nome': 'Bia'}, {'id': 'p2', 'nome': 'Caio'}], 'reserva': 30000, 'limites': {'comer': 40000}}},
 'cartoes': {'a': {'nome': 'Roxo', 'fecha': 30, 'vence': 5, 'dono': 'eu'}, 'b': {'nome': 'Verde', 'fecha': 12, 'vence': 20, 'dono': 'eu'}, 'c': {'nome': 'Dela', 'fecha': 1, 'vence': 8, 'dono': 'p1'}},
 'itens': {
  'sal': I(tipo='renda', desc='Salário', valor=700000, data='2026-08-19', rep='mensal', meio='renda'),
  'alu': I(tipo='boleto', desc='Aluguel', valor=160001, data='2026-08-10', rep='mensal', meio='boleto', parte=33.33, div=d('p1', 'p2'), ajustes={'2026-11': 170000}),
  'net': I(tipo='gasto', desc='Internet', valor=9990, data='2026-09-08', rep='mensal', meio='a'),
  'aca': I(tipo='gasto', desc='Academia', valor=8000, data='2026-09-15', rep='mensal', meio='pix', fim='2027-01'),
  'tv': I(tipo='gasto', desc='TV', valor=100000, data='2026-12-05', rep='parcelada', n=3, base='total', ini=1, meio='a', parte=50),
  'gel': I(tipo='gasto', desc='Geladeira', valor=30000, data='2026-12-01', rep='parcelada', n=10, base='parcela', ini=4, meio='b', fat='2027-01', div={'modo': 'valor', 'com': ['p1'], 'eu': True, 'vals': {'p1': 12000}}, parte=60),
  'mk1': I(tipo='gasto', desc='Mercado', valor=48210, data='2026-10-11', meio='a'),
  'mk2': I(tipo='gasto', desc='Mercado', valor=51377, data='2026-11-14', meio='a'),
  'mk3': I(tipo='gasto', desc='Mercado', valor=38000, data='2026-12-19', meio='a'),
  'pad': I(tipo='gasto', desc='Padaria', valor=2500, data='2026-12-22', meio='pix'),
  'if1': I(tipo='gasto', desc='iFood', valor=6590, data='2026-12-23', meio='a', div={'modo': 'pct', 'com': ['p2'], 'eu': True, 'pcts': {'p2': 40}}, parte=60),
  'jan': I(tipo='gasto', desc='Jantar', valor=20000, data='2026-12-12', meio='c', div=d('p1'), parte=50),
  'loj': I(tipo='gasto', desc='Loja XPTO', valor=12000, data='2026-11-21', meio='b', cat='lazer'),
  'ga1': I(tipo='gasto', desc='Gasto', valor=4400, data='2026-12-24', meio='b')},
 'pagos': {'alu-2026-12': {'em': '2026-12-10'}},
 'acertos': {'x': {'mes': '2026-12', 'valor': 20000, 'data': '2026-12-15', 'pessoa': 'p1'}},
 'metas': {'m': {'nome': 'Viagem', 'alvo': 500000, 'inicial': 100000, 'prazo': '2027-07', 'conta': '', 'aportes': [{'data': '2026-12-03', 'valor': 40000}]}},
 'guardados': {'g': {'nome': 'Reserva', 'banco': 'Banco X', 'tipo': 'cdi', 'taxa': 110, 'valor': 1000000, 'data': '2026-11-03', 'aplicado': 1000000, 'mov': []}}}
