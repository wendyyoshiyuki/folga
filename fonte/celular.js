/* Versão instalada: os dados ficam só neste aparelho (localStorage), com a mesma interface do banco usado no Claude. */
(() => {
  const K = 'folga-dados', ouv = new Set(), md = { fromCache: false, hasPendingWrites: false };
  const le = () => { try { return JSON.parse(localStorage.getItem(K)) || {}; } catch { return {}; } };
  let S = le();
  const avisa = () => ouv.forEach(f => setTimeout(f));
  const grava = novo => { try { localStorage.setItem(K, JSON.stringify(novo)); } catch { throw { code: 'quota_exceeded' }; } S = novo; avisa(); };
  addEventListener('storage', e => { if (e.key === K) { S = le(); avisa(); } });
  const id = () => [...crypto.getRandomValues(new Uint8Array(12))].map(b => b.toString(36).padStart(2, '0')).join('').slice(0, 20);
  const assina = f => { ouv.add(f); setTimeout(f); return () => ouv.delete(f); };
  const doc = p => { const [c, i] = p.split('/'); return {
    id: i,
    set: async d => { const n = le(); (n[c] ||= {})[i] = JSON.parse(JSON.stringify(d)); grava(n); },
    delete: async () => { const n = le(); if (n[c]) delete n[c][i]; grava(n); },
    onSnapshot: f => assina(() => f({ id: i, exists: !!S[c]?.[i], data: () => S[c]?.[i], metadata: md })) }; };
  const collection = c => ({ doc: i => doc(c + '/' + (i || id())),
    onSnapshot: f => assina(() => f({ docs: Object.entries(S[c] || {}).map(([i, d]) => ({ id: i, exists: true, data: () => d, metadata: md })), metadata: md })) });
  window.claude = { use: async n => n === 'db' ? { doc, collection } : null };
  /* CDI anualizado publicado pelo Banco Central (série 4389). Nenhum dado seu é enviado. */
  window.folgaCDI = async () => { try { const x = await fetch('https://api.bcb.gov.br/dados/serie/bcdata.sgs.4389/dados/ultimos/1?formato=json', { signal: AbortSignal.timeout(8000), credentials: 'omit', referrerPolicy: 'no-referrer' }), v = Number((await x.json())[0].valor); return v > 0 && v < 50 ? v : null; } catch { return null; } };
  navigator.storage?.persist?.().catch(() => {});

  const COL = ['itens', 'cartoes', 'pagos', 'acertos', 'metas', 'guardados', 'avisos', 'config'], $ = i => document.getElementById(i);
  let mostraBk = () => {};
  async function salva() { const h = new Date(), p = n => String(n).padStart(2, '0'), nome = `folga-backup-${h.getFullYear()}-${p(h.getMonth() + 1)}-${p(h.getDate())}.json`, t = JSON.stringify({ app: 'folga', versao: 1, dados: le() });
    const feito = m => { poe('folga-backup', p(h.getDate()) + '/' + p(h.getMonth() + 1) + '/' + h.getFullYear()); poe('folga-backup-em', Date.now()); mostraBk(); $('bkM').textContent = m; return true; };
    if (window.FolgaAndroid) return window.FolgaAndroid.salva(nome, t) ? feito('Backup salvo em Downloads. Guarde uma cópia fora do celular, como no Drive.') : ($('bkM').textContent = 'Não consegui salvar o backup.', false);
    const l = document.createElement('a'); l.href = URL.createObjectURL(new File([t], nome, { type: 'application/json' })); l.download = nome; l.click(); setTimeout(() => URL.revokeObjectURL(l.href), 9000);
    return feito('Backup salvo nos downloads. Guarde uma cópia fora do celular, como no Drive.'); }
  const VERSAO = '__VERSAO__', dia = 864e5, txt = k => { try { return localStorage.getItem(k) || ''; } catch { return ''; } }, poe = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
  const cartao = (t, p, b1, f1, b2, f2) => { const d = document.createElement('div'); d.className = 'card stackv'; d.style.gap = '12px';
    const x = document.createElement('div'), h = document.createElement('h3'), q = document.createElement('p'), l = document.createElement('div'); h.textContent = t; q.className = 'soft'; q.textContent = p; x.append(h, q); l.className = 'row';
    [[b1, f1, 'p'], [b2, f2, '']].forEach(([n, f, k]) => { if (!n) return; const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.className = k; b.onclick = () => f(d); l.append(b); }); d.append(x, l); return d; };
  /* versão nova: avisa, nunca recarrega sozinho no meio de um lançamento */
  let achou = false;
  const temNova = () => { if (achou) return; achou = true; $('extra').prepend(cartao('Versão nova pronta', 'Seus lançamentos continuam aqui.', 'Atualizar agora', () => location.reload())); };
  const procura = async () => { const r = await fetch('./?v=' + Date.now(), { cache: 'no-store' }); if (!r.ok) throw 0; const v = ((await r.text()).match(/VERSAO = '([0-9a-f]{10})'/) || [])[1]; navigator.serviceWorker?.getRegistration().then(g => g?.update()).catch(() => {}); return v && v !== VERSAO; };
  let ult = Date.now();
  document.addEventListener('visibilitychange', () => { if (document.hidden || Date.now() - ult < 6e5) return; ult = Date.now(); procura().then(n => n && temNova()).catch(() => {}); });
  addEventListener('DOMContentLoaded', () => {
    $('vN').textContent = 'Versão ' + VERSAO;
    $('vB').onclick = async () => { const b = $('vB'); b.disabled = true; $('vN').textContent = 'Procurando…'; try { if (await procura()) { $('vN').textContent = 'Abrindo a versão nova…'; setTimeout(() => location.reload(), 600); return; } $('vN').textContent = 'Você já tem a versão mais nova.'; } catch { $('vN').textContent = 'Sem internet agora. O app continua funcionando.'; } b.disabled = false; };
    /* lembrete de backup: a partir de 5 lançamentos, a cada 14 dias */
    const n = Object.keys(S.itens || {}).length, b = +txt('folga-backup-em') || 0, z = +txt('folga-backup-depois') || 0;
    if (n >= 5 && Date.now() - b > 14 * dia && Date.now() > z) $('extra').append(cartao(b ? 'Hora de um backup novo' : 'Proteja seus lançamentos', 'Eles ficam só neste celular. Guarde uma cópia no Drive ou mande para você.', 'Fazer backup', async d => { if (await salva()) d.remove(); }, 'Depois', d => { poe('folga-backup-depois', Date.now() + 5 * dia); d.remove(); }));
    const mostra = () => { let u = ''; try { u = localStorage.getItem('folga-backup') || ''; } catch {} $('bkQ').textContent = u ? 'Último backup em ' + u + '.' : 'Nenhum backup feito ainda.'; };
    mostra();
    $('bkS').onclick = salva; mostraBk = mostra;
    let novo = null;
    $('bkR').onchange = async e => { const f = e.target.files[0]; novo = null; $('bkOk').hidden = true; if (!f) return;
      try { const j = JSON.parse(await f.text()), ob = x => x && typeof x === 'object' && !Array.isArray(x);
        if (j.app !== 'folga' || !ob(j.dados)) throw 0;
        novo = {}; for (const c of COL) { novo[c] = {}; if (ob(j.dados[c])) for (const [i, d] of Object.entries(j.dados[c])) if (/^[\w\-.~:@+]+$/.test(i) && ob(d)) novo[c][i] = d; }
        const n = Object.keys(novo.itens).length, t = Object.keys(S.itens || {}).length;
        $('bkM').textContent = `O arquivo tem ${n} lançamentos.` + (t ? ` Eles vão substituir os ${t} que estão neste celular.` : ''); $('bkOk').hidden = false;
      } catch { novo = null; $('bkM').textContent = 'Este arquivo não é um backup da Folga.'; } };
    $('bkOk').onclick = () => { if (!novo) return; try { grava(novo); $('bkM').textContent = 'Pronto, seus dados foram restaurados.'; } catch { $('bkM').textContent = 'Não coube neste aparelho.'; } novo = null; $('bkOk').hidden = true; $('bkR').value = ''; };
  });
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).catch(() => {});
})();
