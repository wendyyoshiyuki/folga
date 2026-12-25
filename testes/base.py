"""Abre a Folga montada no Chrome, em tamanho de celular, com dados fictícios."""
import contextlib, functools, http.server, json, os, pathlib, threading
from playwright.sync_api import sync_playwright
RAIZ = pathlib.Path(__file__).parent.parent
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')

class Quieto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

@contextlib.contextmanager
def servidor(pasta=RAIZ):
    h = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quieto, directory=str(pasta)))
    threading.Thread(target=h.serve_forever, daemon=True).start()
    try: yield f'http://127.0.0.1:{h.server_port}/index.html'
    finally: h.shutdown()

@contextlib.contextmanager
def navegador():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        try: yield b
        finally: b.close()

class App:
    def __init__(s, b, url, dados, quando, extra=None, antes=''):
        s.erros = []
        c = s.c = b.new_context(viewport={'width': 412, 'height': 915}, has_touch=True, is_mobile=True, timezone_id='America/Sao_Paulo', locale='pt-BR', service_workers='block')
        pg = s.pg = c.new_page(); pg.set_default_timeout(6000); pg.clock.set_fixed_time(quando); pg.on('pageerror', lambda e: s.erros.append(str(e)))
        pg.route('https://**', lambda r: r.abort())
        ls = {'folga-dados': json.dumps(dados), 'folga-bv': '1', 'folga-backup-em': '99999999999999', **(extra or {})}
        pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;const o=%s;for(const k in o)localStorage.setItem(k,o[k])}%s" % (json.dumps(ls), antes))
        pg.goto(url, wait_until='domcontentloaded'); pg.wait_for_function("!document.body.classList.contains('car')"); pg.wait_for_timeout(100)
    def aba(s, t): s.pg.evaluate(f"location.hash='{t}'"); s.pg.wait_for_timeout(60)
    def js(s, x, *a): return s.pg.evaluate(x, *a)
    def texto(s, q): return s.pg.inner_text(q).replace('\n', ' ').replace('\u00a0', ' ')
    def clica(s, q): s.pg.locator(q).locator('visible=true').first.click(); s.pg.wait_for_timeout(300)
    def poe(s, q, v): s.pg.fill(q, v); s.pg.wait_for_timeout(40)
    def salva(s): s.clica('#f button[type=submit]'); s.pg.wait_for_timeout(150)
    def dados(s): return json.loads(s.js("localStorage['folga-dados']"))
    def fecha(s): s.c.close()
