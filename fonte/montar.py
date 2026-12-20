"""Gera site/ (versão do celular) a partir de src/index.html, o mesmo arquivo usado no Claude."""
import hashlib,json,pathlib,re,shutil
R=pathlib.Path(__file__).parent;S=R/'src';O=R/'site';s=(S/'index.html').read_text()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
s,n=re.subn(r'<link rel="stylesheet" href="https://fonts[^>]*>\n','',s);assert n==1
r('<style>\n:root{','''<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icone-192.png"><link rel="apple-touch-icon" href="icone-192.png">
<meta name="robots" content="noindex"><meta name="theme-color" content="#3b4145">
<script>'''+(S/'celular.js').read_text()+'''</script>
<style>
@font-face{font-family:Inter;src:url(inter.woff2) format("woff2");font-weight:100 900;font-display:swap}
:root{''')
s=re.sub(r"cfg\.nome\|\|'[^']+'","cfg.nome||'Outra pessoa'",s);s=re.sub(r'(id="cNome" placeholder=)"[^"]+"',r'\1"Nome"',s)
i=s.index('<form id="cfg"');j=s.index('</form>',i)+7;s=s[:j]+''' <div class="stackv card"><h2>Backup</h2><p class="soft">Seus dados ficam só neste celular. <span id="bkQ"></span></p><button type="button" id="bkS" style="justify-self:start">Salvar backup</button><label>Restaurar de um arquivo<input type="file" id="bkR" accept=".json,application/json"></label><p id="bkM" aria-live="polite" class="soft"></p><button type="button" id="bkOk" class="p" style="justify-self:start" hidden>Restaurar estes dados</button></div>
 <div class="stackv card"><h2>App</h2><div class="row sp"><p id="vN" class="soft" aria-live="polite"></p><button type="button" id="vB">Procurar atualização</button></div></div>'''+s[j:]
O.mkdir(exist_ok=True)
man=json.dumps({"name":"Folga","short_name":"Folga","lang":"pt-BR","id":"./","start_url":"./","scope":"./","display":"standalone","background_color":"#2a2e31","theme_color":"#2a2e31","shortcuts":[{"name":n,"short_name":n,"url":u,"icons":[{"src":"icone-192.png","sizes":"192x192","type":"image/png"}]} for n,u in(("Lançar gasto","./#lancar"),("Lançar boleto","./#lancar-boleto"),("Guardado","./#guardado"))],"icons":[{"src":f"icone-{t}.png","sizes":f"{t}x{t}","type":"image/png","purpose":p} for t in(192,512) for p in("any","maskable")]},ensure_ascii=False,indent=1)
sw=(S/'sw.js').read_text();v=hashlib.sha256((s+man+sw).encode()).hexdigest()[:10]
(O/'index.html').write_text(s.replace('__VERSAO__',v));(O/'manifest.webmanifest').write_text(man);(O/'sw.js').write_text(sw.replace('__VERSAO__',v));(O/'.nojekyll').write_text('')
for f in('inter.woff2','inter-LICENSE.txt','icone-192.png','icone-512.png'):shutil.copy(S/f,O/f)
print('versão',v)
