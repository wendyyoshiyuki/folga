"""Monta o app na raiz do repositório a partir de fonte/. Uso: python3 fonte/montar.py"""
import hashlib, json, pathlib
F = pathlib.Path(__file__).parent; O = F.parent
s = (F / 'index.html').read_text()
assert s.count('__CELULAR__') == 1
s = s.replace('__CELULAR__', (F / 'celular.js').read_text())
man = (F / 'manifest.webmanifest').read_text(); sw = (F / 'sw.js').read_text()
# O Chrome só percebe ícone novo se o nome do arquivo mudar: o nome leva um código do conteúdo.
ic = hashlib.sha256((F / 'icone-512.png').read_bytes()).hexdigest()[:8]
for t in ('192', '512'):
    s, man, sw = (x.replace(f'icone-{t}.png', f'icone-{ic}-{t}.png') for x in (s, man, sw))
v = hashlib.sha256((s + man + sw).encode()).hexdigest()[:10]
(O / 'index.html').write_text(s.replace('__VERSAO__', v))
(O / 'manifest.webmanifest').write_text(man)
(O / 'sw.js').write_text(sw.replace('__VERSAO__', v))
for x in O.glob('icone-*.png'): x.unlink()
for t in ('192', '512'): (O / f'icone-{ic}-{t}.png').write_bytes((F / f'icone-{t}.png').read_bytes())
print('versão', v)
