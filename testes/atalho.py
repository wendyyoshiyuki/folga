"""Atalhos do ícone, com o app fechado: o lançamento abre pronto para usar."""
from base import navegador, servidor
from exemplo import DADOS
import json, sys
PASTA = sys.argv[1] if len(sys.argv) > 1 else "."
with navegador() as b, servidor(PASTA) as u:
    for h, j, q in (('lancar', '#lan', '#lan [data-lc=mercado]'), ('lancar-boleto', '#dlg', '[data-chip=fRep]')):
        c = b.new_context(viewport={'width': 412, 'height': 915}, service_workers='block'); pg = c.new_page(); pg.set_default_timeout(6000)
        pg.add_init_script("localStorage.setItem('folga-dados',%s);localStorage.setItem('folga-bv','1')" % json.dumps(json.dumps(DADOS)))
        pg.goto(u + '#' + h); pg.wait_for_selector(j + '[open]'); pg.wait_for_timeout(300); assert pg.locator(q).first.is_visible(), h; c.close()
print('atalho ok')
