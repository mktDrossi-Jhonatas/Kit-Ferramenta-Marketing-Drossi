/* ========================================================================
   Bloco de notas rápido — widget flutuante compartilhado entre todas as
   páginas do Kit (as hospedadas no GitHub Pages e as locais).

   Sincronização: cookies e localStorage são presos à origem (domínio),
   então uma página em github.io nunca enxerga o que foi salvo em
   localhost. Por isso este widget tenta falar com o servidor local
   (gerador-imagens-ia/server.js, rotas /api/notes) sempre que ele estiver
   de pé na máquina — aí sim os dados ficam realmente compartilhados entre
   todas as páginas. Se o servidor não responder, cai para localStorage
   "modo solo" (a página funciona sozinha, sem sincronizar).
   ======================================================================== */
(function () {
  const LS_NOTES = 'drossi_notes_v1';
  const LS_PORT = 'drossi_notes_port';
  const CANDIDATE_PORTS = [3500, 3501, 3502, 3503, 3504];
  const PING_TIMEOUT = 900;

  let apiBase = null;   // ex: 'http://localhost:3500' quando conectado
  let notes = [];
  let saveTimer = null;
  let open = false;

  /* ---------- persistência ---------- */
  function loadLocal() {
    try { return JSON.parse(localStorage.getItem(LS_NOTES)) || []; } catch (_) { return []; }
  }
  function saveLocal() {
    try { localStorage.setItem(LS_NOTES, JSON.stringify(notes)); } catch (_) {}
  }
  async function tryPort(port) {
    const ctrl = new AbortController();
    const t = setTimeout(() => ctrl.abort(), PING_TIMEOUT);
    try {
      const r = await fetch(`http://localhost:${port}/api/notes`, { signal: ctrl.signal });
      clearTimeout(t);
      if (r.ok) return { port, data: await r.json() };
    } catch (_) { clearTimeout(t); }
    return null;
  }
  async function connect() {
    const cached = Number(localStorage.getItem(LS_PORT));
    const ports = cached ? [cached, ...CANDIDATE_PORTS.filter(p => p !== cached)] : CANDIDATE_PORTS;
    for (const port of ports) {
      const res = await tryPort(port);
      if (res) {
        apiBase = `http://localhost:${res.port}`;
        localStorage.setItem(LS_PORT, String(res.port));
        return Array.isArray(res.data.notes) ? res.data.notes : [];
      }
    }
    return null;
  }
  function scheduleSave() {
    saveLocal(); // sempre mantém uma cópia local, mesmo conectado
    clearTimeout(saveTimer);
    saveTimer = setTimeout(async () => {
      updateStatusDot();
      if (!apiBase) return;
      try {
        const r = await fetch(apiBase + '/api/notes', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ notes }),
        });
        if (!r.ok) throw new Error('bad status');
      } catch (_) {
        apiBase = null; // perdeu conexão — volta pro modo solo até o próximo load
        updateStatusDot();
      }
    }, 350);
  }

  /* ---------- estado ---------- */
  function addCheck() {
    notes.push({ id: uid(), type: 'check', text: '', done: false });
    render(); scheduleSave();
    focusLast();
  }
  function addList() {
    notes.push({ id: uid(), type: 'list', title: '', items: [{ id: uid(), text: '', done: false }] });
    render(); scheduleSave();
    focusLast();
  }
  function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7); }
  function removeNote(id) { notes = notes.filter(n => n.id !== id); render(); scheduleSave(); }
  function addItem(noteId) {
    const n = notes.find(x => x.id === noteId);
    if (!n) return;
    n.items.push({ id: uid(), text: '', done: false });
    render(); scheduleSave();
    focusLast();
  }
  function removeItem(noteId, itemId) {
    const n = notes.find(x => x.id === noteId);
    if (!n) return;
    n.items = n.items.filter(i => i.id !== itemId);
    render(); scheduleSave();
  }

  /* ---------- UI ---------- */
  let root, panel, btn, statusDot, listEl;

  function el(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }

  function injectStyle() {
    const css = `
    #dnw-root{position:fixed;right:18px;bottom:18px;z-index:99999;font-family:-apple-system,'Instrument Sans',Inter,sans-serif;}
    #dnw-btn{width:46px;height:46px;border-radius:50%;border:none;cursor:pointer;background:#1a1712;color:#d8b877;
      box-shadow:0 8px 24px rgba(0,0,0,.28),0 0 0 1px rgba(216,184,119,.25);font-size:20px;display:flex;align-items:center;justify-content:center;
      transition:transform .15s ease;position:relative}
    #dnw-btn:hover{transform:scale(1.06)}
    #dnw-dot{position:absolute;top:2px;right:2px;width:9px;height:9px;border-radius:50%;background:#8a8a8a;box-shadow:0 0 0 2px #1a1712}
    #dnw-dot.on{background:#5ec26a}
    #dnw-panel{position:absolute;right:0;bottom:56px;width:290px;max-height:60vh;overflow:auto;background:#fbf9f5;color:#241a12;
      border-radius:14px;box-shadow:0 20px 60px rgba(0,0,0,.35);padding:12px;display:none;border:1px solid rgba(0,0,0,.06)}
    #dnw-panel.open{display:block}
    #dnw-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;padding:0 2px}
    #dnw-head b{font-size:13px;letter-spacing:.02em}
    #dnw-status{font-size:10px;opacity:.55}
    .dnw-note{background:#fff;border:1px solid rgba(0,0,0,.07);border-radius:10px;padding:8px 9px;margin-bottom:8px}
    .dnw-row{display:flex;align-items:flex-start;gap:7px}
    .dnw-row input[type=checkbox]{margin-top:3px;accent-color:#a07d3f;width:15px;height:15px;flex:none;cursor:pointer}
    .dnw-row input[type=text]{border:none;outline:none;background:transparent;font-size:13px;flex:1;color:#241a12;font-family:inherit}
    .dnw-row input[type=text].title{font-weight:600;font-size:13.5px}
    .dnw-row.done input[type=text]{text-decoration:line-through;opacity:.5}
    .dnw-x{border:none;background:none;color:#b08;opacity:.35;cursor:pointer;font-size:13px;padding:0 2px;flex:none}
    .dnw-x:hover{opacity:.9}
    .dnw-items{margin-top:5px;padding-left:20px;border-left:2px solid rgba(160,125,63,.18)}
    .dnw-additem{font-size:11.5px;color:#a07d3f;background:none;border:none;cursor:pointer;padding:3px 0;opacity:.8}
    .dnw-additem:hover{opacity:1}
    #dnw-actions{display:flex;gap:6px;margin-top:6px}
    #dnw-actions button{flex:1;font-size:11.5px;padding:7px 4px;border-radius:8px;border:1px dashed rgba(160,125,63,.4);
      background:transparent;color:#8a6a34;cursor:pointer}
    #dnw-actions button:hover{background:rgba(160,125,63,.08)}
    #dnw-empty{font-size:12px;opacity:.5;text-align:center;padding:14px 4px}
    `;
    const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
  }

  function updateStatusDot() {
    if (!statusDot) return;
    statusDot.classList.toggle('on', !!apiBase);
    statusDot.title = apiBase ? 'Sincronizado com o servidor local' : 'Modo solo — só neste navegador';
    const st = panel.querySelector('#dnw-status');
    if (st) st.textContent = apiBase ? 'sincronizado' : 'modo solo';
  }

  function focusLast() {
    requestAnimationFrame(() => {
      const inputs = listEl.querySelectorAll('input[type=text]');
      if (inputs.length) inputs[inputs.length - 1].focus();
    });
  }

  function render() {
    listEl.innerHTML = '';
    if (notes.length === 0) { listEl.appendChild(el('div', '', '')).id = 'x'; listEl.innerHTML = '<div id="dnw-empty">Nenhuma nota ainda.</div>'; return; }
    notes.forEach(n => {
      const card = el('div', 'dnw-note');
      if (n.type === 'check') {
        const row = el('div', 'dnw-row' + (n.done ? ' done' : ''));
        const cb = el('input'); cb.type = 'checkbox'; cb.checked = n.done;
        cb.onchange = () => { n.done = cb.checked; row.classList.toggle('done', n.done); scheduleSave(); };
        const tx = el('input'); tx.type = 'text'; tx.placeholder = 'Tarefa...'; tx.value = n.text;
        tx.oninput = () => { n.text = tx.value; scheduleSave(); };
        const x = el('button', 'dnw-x', '✕'); x.onclick = () => removeNote(n.id);
        row.append(cb, tx, x); card.append(row);
      } else {
        const head = el('div', 'dnw-row');
        const tt = el('input'); tt.type = 'text'; tt.className = 'title'; tt.placeholder = 'Título da lista...'; tt.value = n.title;
        tt.oninput = () => { n.title = tt.value; scheduleSave(); };
        const x = el('button', 'dnw-x', '✕'); x.onclick = () => removeNote(n.id);
        head.append(tt, x); card.append(head);
        const items = el('div', 'dnw-items');
        n.items.forEach(it => {
          const row = el('div', 'dnw-row' + (it.done ? ' done' : ''));
          const cb = el('input'); cb.type = 'checkbox'; cb.checked = it.done;
          cb.onchange = () => { it.done = cb.checked; row.classList.toggle('done', it.done); scheduleSave(); };
          const tx = el('input'); tx.type = 'text'; tx.placeholder = 'Item...'; tx.value = it.text;
          tx.oninput = () => { it.text = tx.value; scheduleSave(); };
          const xi = el('button', 'dnw-x', '✕'); xi.onclick = () => removeItem(n.id, it.id);
          row.append(cb, tx, xi); items.append(row);
        });
        const add = el('button', 'dnw-additem', '+ item'); add.onclick = () => addItem(n.id);
        items.append(add); card.append(items);
      }
      listEl.append(card);
    });
  }

  function build() {
    injectStyle();
    root = el('div'); root.id = 'dnw-root';
    btn = el('button', '', '📝'); btn.id = 'dnw-btn';
    statusDot = el('span'); statusDot.id = 'dnw-dot';
    btn.append(statusDot);
    panel = el('div'); panel.id = 'dnw-panel';
    panel.innerHTML = `<div id="dnw-head"><b>Notas rápidas</b><span id="dnw-status">carregando…</span></div>`;
    listEl = el('div'); panel.append(listEl);
    const actions = el('div'); actions.id = 'dnw-actions';
    const b1 = el('button', '', '+ Tarefa'); b1.onclick = addCheck;
    const b2 = el('button', '', '+ Lista'); b2.onclick = addList;
    actions.append(b1, b2); panel.append(actions);
    btn.onclick = () => { open = !open; panel.classList.toggle('open', open); };
    root.append(panel, btn);
    document.body.appendChild(root);
  }

  async function init() {
    build();
    render();
    const remote = await connect();
    if (remote) { notes = remote; }
    else { notes = loadLocal(); }
    render();
    updateStatusDot();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
