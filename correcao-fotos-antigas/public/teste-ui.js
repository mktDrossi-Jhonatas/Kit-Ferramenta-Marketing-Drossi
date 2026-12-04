/* Aba "Apenas para teste": roda qualquer flow da Magnific com imagens avulsas.
   Usada de duas formas: dentro do app (aba "Teste", com o seletor de imagens dos produtos) e na página /teste (acesso pela rede).
   Só usa as variáveis de cor do app (--sf, --bd, --tx, --mu, --ac...), então herda o tema. Nada aqui entra nos produtos. */
(function () {
  const CSS = `
.tl{max-width:1280px;margin:0 auto;padding:4px 2px 40px;font-size:14px}
.tl *{box-sizing:border-box}
.tl-top{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;margin-bottom:14px}
.tl-top h2{margin:0;font:600 24px/1.1 var(--f-disp,Georgia,serif);letter-spacing:-.01em}
.tl-sp{flex:1}
.tl-tag{font-size:11.5px;font-weight:600;border-radius:999px;padding:3px 11px;border:1px solid var(--bd2);background:var(--sf2);color:var(--mu);display:inline-flex;gap:6px;align-items:center}
.tl-tag.av{color:var(--wa);border-color:color-mix(in srgb,var(--wa) 50%,var(--bd));background:color-mix(in srgb,var(--wa) 10%,transparent)}
.tl-tag.ok{color:var(--ok);border-color:color-mix(in srgb,var(--ok) 45%,var(--bd));background:color-mix(in srgb,var(--ok) 10%,transparent)}
.tl-tag.er{color:var(--er);border-color:color-mix(in srgb,var(--er) 45%,var(--bd));background:color-mix(in srgb,var(--er) 10%,transparent)}
.tl-tag.ul{color:var(--ul);border-color:color-mix(in srgb,var(--ul) 45%,var(--bd));background:color-mix(in srgb,var(--ul) 10%,transparent)}
.tl-b{border:1px solid var(--bd2);background:var(--sf);border-radius:10px;padding:7px 13px;cursor:pointer;transition:.15s;display:inline-flex;gap:6px;align-items:center;text-decoration:none;color:var(--tx);white-space:nowrap;font:inherit}
.tl-b:hover:not(:disabled){border-color:var(--tx)}.tl-b:disabled{opacity:.45;cursor:not-allowed}
.tl-b.pri{background:var(--ac);border-color:var(--ac);color:#fff;font-weight:560}.tl-b.pri:hover:not(:disabled){background:var(--ac2);border-color:var(--ac2)}
.tl-b.sm{padding:4px 9px;font-size:12.5px;border-radius:8px}
.tl svg.i{width:16px;height:16px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;vertical-align:-3px;flex:none}
.tl-cols{display:grid;grid-template-columns:270px minmax(0,1fr);gap:18px;align-items:start}
@media(max-width:900px){.tl-cols{grid-template-columns:1fr}}
.tl-card{background:var(--sf);border:1px solid var(--bd);border-radius:14px;padding:16px;box-shadow:var(--sh)}
.tl-card h3{margin:0 0 4px;font:600 18px/1.2 var(--f-disp,Georgia,serif)}
.tl-mu{color:var(--mu)}.tl-mono{font-family:var(--f-mono,ui-monospace,Consolas,monospace);font-size:12px}
.tl-fl{position:sticky;top:0;max-height:calc(100vh - 40px);overflow:auto}
@media(max-width:900px){.tl-fl{position:static;max-height:none}}
.tl-gr{margin:14px 0 6px;font:600 11px/1 var(--f-ui,sans-serif);letter-spacing:.07em;text-transform:uppercase;color:var(--mu)}.tl-gr:first-child{margin-top:0}
.tl-it{display:flex;align-items:center;gap:8px;width:100%;text-align:left;border:1px solid transparent;background:none;border-radius:9px;padding:8px 10px;cursor:pointer;font:inherit;color:inherit}
.tl-it:hover{background:var(--sf2)}.tl-it.on{background:var(--sf2);border-color:var(--bd2);box-shadow:inset 3px 0 0 var(--ac)}.tl-it.sem{opacity:.55}
.tl-it .n{flex:1;min-width:0}.tl-it .c{font-size:11.5px;color:var(--mu);font-family:var(--f-mono,monospace)}
.tl-head{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:baseline;margin-bottom:4px}
.tl-ent{margin-top:16px}
.tl-ent>label{display:flex;gap:8px;align-items:baseline;margin-bottom:6px;font-weight:560}
.tl-ent>label span{font-weight:400;color:var(--mu);font-size:12px;font-family:var(--f-mono,monospace)}
.tl-slot{display:flex;flex-wrap:wrap;gap:10px;border:1.5px dashed var(--bd2);border-radius:12px;padding:10px;background:var(--sf2);min-height:112px;align-items:flex-start;transition:.15s}
.tl-slot.drag{border-color:var(--ac);background:color-mix(in srgb,var(--ac) 7%,var(--sf2))}.tl-slot.foco{border-color:var(--ul)}
.tl-th{position:relative;width:130px;height:130px;border-radius:9px;overflow:hidden;border:1px solid var(--bd);background:var(--sf)}
.tl-th img{width:100%;height:100%;object-fit:contain;display:block;cursor:zoom-in}
.tl-th button{position:absolute;top:4px;right:4px;width:22px;height:22px;border-radius:50%;border:0;background:rgba(0,0,0,.62);color:#fff;cursor:pointer;display:grid;place-items:center;padding:0}
.tl-add{width:150px;min-height:130px;border-radius:9px;border:1px solid var(--bd);background:var(--sf);display:flex;flex-direction:column;gap:6px;align-items:center;justify-content:center;text-align:center;color:var(--mu);font-size:12.5px;padding:8px}
.tl-add label{cursor:pointer;display:flex;flex-direction:column;gap:4px;align-items:center}.tl-add label:hover{color:var(--tx)}
.tl-add input{display:none}
.tl-add .lk{font-size:12px;color:var(--ul);text-decoration:underline;background:none;border:0;cursor:pointer;padding:0;font:inherit;font-size:12px}
.tl textarea,.tl input[type=text],.tl select{width:100%;border:1px solid var(--bd2);border-radius:10px;background:var(--sf);padding:9px 11px;font:inherit;color:var(--tx)}
.tl textarea{min-height:96px;resize:vertical}
.tl textarea:focus,.tl input:focus,.tl select:focus{outline:2px solid color-mix(in srgb,var(--ul) 55%,transparent);outline-offset:1px}
.tl-crow{display:grid;grid-template-columns:1fr 160px auto;gap:8px;margin-bottom:8px}
.tl-go{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:18px;padding-top:14px;border-top:1px solid var(--bd)}
.tl-av{margin-top:10px;border:1px solid var(--bd2);border-left:3px solid var(--wa);border-radius:9px;padding:8px 12px;font-size:13px;background:color-mix(in srgb,var(--wa) 8%,transparent)}
.tl-av.er{border-left-color:var(--er);background:color-mix(in srgb,var(--er) 8%,transparent)}
.tl-hist h4{margin:20px 0 4px;font:600 12px var(--f-ui,sans-serif);letter-spacing:.06em;text-transform:uppercase;color:var(--mu)}
.tl-run{border:1px solid var(--bd);border-radius:12px;background:var(--sf);padding:12px;margin-top:10px}
.tl-rh{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin-bottom:10px}
.tl-rs{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-start}
.tl-gp{display:flex;flex-wrap:wrap;gap:8px}
.tl-gp figure{margin:0;width:150px}.tl-gp figure.g{width:240px}
.tl-gp img{width:100%;aspect-ratio:1;object-fit:contain;background:var(--sf2);border:1px solid var(--bd);border-radius:9px;cursor:zoom-in;display:block}
.tl-gp figcaption{font-size:11.5px;color:var(--mu);margin-top:3px;display:flex;flex-wrap:wrap;gap:4px 6px;align-items:center}
.tl-seta{align-self:center;color:var(--mu)}
.tl-txt{font-size:12px;background:var(--sf2);border:1px solid var(--bd);border-radius:8px;padding:6px 8px;max-width:260px;max-height:90px;overflow:auto;white-space:pre-wrap}
.tl-spin{width:14px;height:14px;border:2px solid var(--bd2);border-top-color:var(--ac);border-radius:50%;animation:tlgira .9s linear infinite;display:inline-block}
@keyframes tlgira{to{transform:rotate(360deg)}}
.tl-ov{position:fixed;inset:0;background:rgba(10,9,8,.88);display:flex;z-index:200;align-items:center;justify-content:center;padding:20px}
.tl-ov img.big{max-width:100%;max-height:calc(100vh - 90px);object-fit:contain;border-radius:6px}
.tl-bar{position:fixed;left:0;right:0;bottom:14px;display:flex;gap:8px;justify-content:center;align-items:center;color:#ddd;flex-wrap:wrap}
.tl-bar .tl-b{background:#222;border-color:#555;color:#fff}
.tl-pk{background:var(--sf);border:1px solid var(--bd2);border-radius:14px;width:min(920px,100%);max-height:calc(100vh - 40px);display:flex;flex-direction:column;box-shadow:0 30px 80px -20px rgba(0,0,0,.6)}
.tl-pk header{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:12px 14px;border-bottom:1px solid var(--bd)}
.tl-pk header select{flex:1;min-width:220px;width:auto}
.tl-pk .gd{padding:12px 14px;overflow:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:8px}
.tl-pk .gd button{border:1px solid var(--bd);border-radius:9px;background:var(--sf2);padding:0;cursor:pointer;overflow:hidden;text-align:left;font:inherit;color:inherit}
.tl-pk .gd button:hover{border-color:var(--ac)}
.tl-pk .gd img{width:100%;aspect-ratio:1;object-fit:cover;display:block}
.tl-pk .gd small{display:block;padding:3px 6px;font-size:10.5px;color:var(--mu);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tl-pk .gd .sep{grid-column:1/-1;font:600 11px var(--f-ui,sans-serif);letter-spacing:.06em;text-transform:uppercase;color:var(--mu);margin-top:6px}
`;
  const ic = (n) => `<svg class="i"><use href="#tl-${n}"/></svg>`;
  const SPRITE = `<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="tl-x" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></symbol><symbol id="tl-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
<symbol id="tl-bolt" viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></symbol><symbol id="tl-dl" viewBox="0 0 24 24"><path d="M12 3v12m0 0 4-4m-4 4-4-4M5 21h14"/></symbol>
<symbol id="tl-re" viewBox="0 0 24 24"><path d="M3 12a9 9 0 0 1 15-6.7L21 8M21 3v5h-5M21 12a9 9 0 0 1-15 6.7L3 16M3 21v-5h5"/></symbol>
<symbol id="tl-left" viewBox="0 0 24 24"><path d="m15 18-6-6 6-6"/></symbol><symbol id="tl-right" viewBox="0 0 24 24"><path d="m9 18 6-6-6-6"/></symbol>
<symbol id="tl-up" viewBox="0 0 24 24"><path d="M12 16V4m0 0-4 4m4-4 4 4M5 20h14"/></symbol><symbol id="tl-copy" viewBox="0 0 24 24"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/></symbol>
<symbol id="tl-folder" viewBox="0 0 24 24"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></symbol>
</defs></svg>`;
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  async function api(u, o) { const r = await fetch(u, o); let j = {}; try { j = await r.json(); } catch {} if (!r.ok) throw new Error(j.erro || ('erro ' + r.status)); return j; }
  const lerArquivo = (f) => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = () => no(new Error('não consegui ler o arquivo')); r.readAsDataURL(f); });
  async function prepara(f) {   // reduz só o que é muito grande, para o envio não estourar
    if (!/^image\/(png|jpe?g|webp)$/.test(f.type)) throw new Error('Use PNG, JPG ou WebP.');
    if (f.size <= 3.5e6) return lerArquivo(f);
    const bm = await createImageBitmap(f), k = Math.min(1, 2600 / Math.max(bm.width, bm.height)), cv = document.createElement('canvas');
    cv.width = Math.round(bm.width * k); cv.height = Math.round(bm.height * k); cv.getContext('2d').drawImage(bm, 0, 0, cv.width, cv.height); return cv.toDataURL('image/jpeg', .93);
  }

  function montar(el, opt = {}) {
    if (!document.getElementById('tl-css')) { const s = document.createElement('style'); s.id = 'tl-css'; s.textContent = CSS; document.head.append(s); }
    let FL = [], REDE = {}, SEL = null, VAL = {}, CUS = { flowId: '', def: [{ n: '', t: 'imgs' }] }, CLIP = null, HIST = [], GASTO = {}, FOCO = null, ENVIANDO = false, SIG = '';
    el.innerHTML = SPRITE + `<div class="tl">
      <div class="tl-top"><h2>Apenas para teste</h2><span class="tl-tag av" title="Roda os flows com imagens avulsas. Nada aqui entra nos produtos nem na produção final.">laboratório de flows</span><span class="tl-tag" data-r="gasto" title="Contagem local das gerações concluídas nesta aba (estimativa; não consulta o saldo da Magnific)"></span><span class="tl-sp"></span><span data-r="rede"></span></div>
      <div class="tl-cols"><aside class="tl-card tl-fl" data-r="fluxos"></aside><div><section class="tl-card" data-r="form"></section><section class="tl-hist"><h4>Gerações deste teste</h4><div data-r="hist"><p class="tl-mu">Carregando…</p></div></section></div></div></div>`;
    const R = (n) => el.querySelector(`[data-r="${n}"]`);
    const aviso = (t, er) => (opt.aviso ? opt.aviso(t, er ? 'er' : 'ok') : alert(t));
    const atual = () => SEL === 'custom'
      ? { k: 'custom', nome: 'Flow personalizado', ajuda: 'Cole o ID de qualquer flow da Magnific e diga o nome de cada entrada, como aparece no curl do flow. O custo não é estimado.', custo: 0, ok: true, flow: CUS.flowId, entradas: CUS.def.filter((e) => e.n.trim()).map((e) => ({ n: e.n.trim(), t: e.t, rot: e.n.trim(), max: 4 })) }
      : FL.find((f) => f.k === SEL);
    const maxDe = (e) => (e.t === 'img' ? 1 : (e.max || 4));
    const temProdutos = () => typeof opt.produtos === 'function' && (!REDE.remoto || REDE.aberta);

    async function addImgs(nome, files, max) {
      const l = VAL[nome] || [];
      for (const f of files) { if (l.length >= max) { aviso('Esta entrada aceita até ' + max + ' imagem(ns).', 1); break; } try { l.push(await prepara(f)); } catch (e) { aviso(e.message, 1); } }
      VAL[nome] = l; desenhaForm();
    }
    const urlImg = (id, rel) => '/img/' + encodeURIComponent(id) + '/' + rel.split('/').map(encodeURIComponent).join('/');

    function desenhaFluxos() {
      const grupos = [...new Set(FL.map((f) => f.grupo))];
      R('fluxos').innerHTML = grupos.map((g) => `<div class="tl-gr">${esc(g)}</div>` + FL.filter((f) => f.grupo === g).map((f) => `<button class="tl-it ${SEL === f.k ? 'on' : ''} ${f.ok ? '' : 'sem'}" data-k="${f.k}"><span class="n">${esc(f.nome)}</span><span class="c">${f.ok ? '~' + f.custo : 'sem ID'}</span></button>`).join('')).join('')
        + `<div class="tl-gr">Avançado</div><button class="tl-it ${SEL === 'custom' ? 'on' : ''}" data-k="custom"><span class="n">Flow personalizado</span><span class="c">ID livre</span></button>`;
      R('fluxos').querySelectorAll('.tl-it').forEach((b) => b.onclick = () => { SEL = b.dataset.k; desenhaFluxos(); desenhaForm(); });
    }
    function slotHtml(e) {
      if (e.t === 'texto') return `<textarea data-tx="${esc(e.n)}" placeholder="${esc(e.ph || '')}">${esc(VAL[e.n] || '')}</textarea>`;
      const max = maxDe(e), l = VAL[e.n] || [];
      return `<div class="tl-slot" data-slot="${esc(e.n)}" data-max="${max}">${l.map((u, i) => `<div class="tl-th"><img src="${u}" data-zoom="${esc(e.n)}:${i}" alt=""><button data-rm="${esc(e.n)}:${i}" title="Tirar">${ic('x')}</button></div>`).join('')}`
        + (l.length < max ? `<div class="tl-add"><label>${ic('up')}<span>Enviar, arrastar<br>ou colar (Ctrl+V)</span><input type="file" accept="image/png,image/jpeg,image/webp" ${max > 1 ? 'multiple' : ''} data-file="${esc(e.n)}"></label>`
          + (temProdutos() ? `<button type="button" class="lk" data-prod="${esc(e.n)}">${ic('folder')} de um produto</button>` : '')
          + (CLIP ? `<button type="button" class="lk" data-clip="${esc(e.n)}">usar a imagem copiada</button>` : '') + `</div>` : '') + `</div>`;
    }
    const faltando = (f) => {
      const o = []; for (const e of f.entradas) { const v = VAL[e.n]; if (e.t === 'texto' ? !(v || '').trim() : !(v && v.length)) o.push(e.rot); }
      if (SEL === 'custom' && !/^[A-Za-z0-9_-]{4,60}$/.test(CUS.flowId.trim())) o.unshift('ID do flow'); if (SEL === 'custom' && !f.entradas.length) o.push('entradas'); return o;
    };
    function desenhaForm() {
      const f = atual(), box = R('form');
      if (!f) { box.innerHTML = '<p class="tl-mu">Escolha um flow na lista.</p>'; return; }
      const falta = faltando(f), cust = SEL === 'custom' ? '' : (f.custo ? `~${f.custo} créditos${f.estimado ? ' (estimativa)' : ''}` : '');
      box.innerHTML = `<div class="tl-head"><h3>${esc(f.nome)}</h3>${f.flow ? `<span class="tl-mono tl-mu">flow ${esc(f.flow)}</span>` : ''}</div><p class="tl-mu" style="margin:0">${esc(f.ajuda)}</p>
      ${!f.ok ? `<div class="tl-av er">Este flow não tem ID no .env, então não dá para rodar daqui.</div>` : ''}
      ${SEL === 'custom' ? `<div class="tl-ent"><label>ID do flow</label><input type="text" data-cid value="${esc(CUS.flowId)}" placeholder="ex.: JNKvOq4iH3" spellcheck="false"></div>
        <div class="tl-ent"><label>Entradas do flow <span>nome exato, como no curl</span></label>${CUS.def.map((e, i) => `<div class="tl-crow"><input type="text" data-cn="${i}" value="${esc(e.n)}" placeholder="ex.: list_42 ou mestre" spellcheck="false"><select data-ct="${i}"><option value="imgs" ${e.t === 'imgs' ? 'selected' : ''}>Lista de imagens</option><option value="img" ${e.t === 'img' ? 'selected' : ''}>Uma imagem</option><option value="texto" ${e.t === 'texto' ? 'selected' : ''}>Texto</option></select><button class="tl-b sm" data-cx="${i}" title="Tirar">${ic('x')}</button></div>`).join('')}<button class="tl-b sm" data-cadd>${ic('plus')} Entrada</button></div>` : ''}
      ${f.entradas.map((e) => `<div class="tl-ent"><label>${esc(e.rot)} <span>${esc(e.n)}${e.t === 'imgs' && maxDe(e) > 1 ? ' · até ' + maxDe(e) : ''}</span></label>${slotHtml(e)}</div>`).join('')}
      <div class="tl-go"><button class="tl-b pri" data-go ${falta.length || !f.ok || ENVIANDO ? 'disabled' : ''}>${ENVIANDO ? '<span class="tl-spin"></span> Enviando…' : ic('bolt') + ' Gerar' + (cust ? ' (' + cust + ')' : '')}</button>
        <span class="tl-mu" data-msg style="font-size:12.5px">${falta.length ? 'Falta: ' + esc(falta.join(', ')) : 'Gasta crédito da Magnific. Erro do flow não gasta.'}</span></div>`;
      liga(f, box);
    }
    function liga(f, box) {
      const Q = (s) => box.querySelectorAll(s);
      Q('[data-file]').forEach((i) => i.onchange = async () => { const e = f.entradas.find((x) => x.n === i.dataset.file); await addImgs(e.n, [...i.files], maxDe(e)); });
      Q('[data-rm]').forEach((b) => b.onclick = () => { const [n, i] = b.dataset.rm.split(/:(?=\d+$)/); VAL[n].splice(+i, 1); desenhaForm(); });
      Q('[data-zoom]').forEach((im) => im.onclick = () => { const [n, i] = im.dataset.zoom.split(/:(?=\d+$)/); abreLb((VAL[n] || []).map((u, k) => ({ u, t: 'entrada ' + (k + 1) })), +i); });
      Q('[data-clip]').forEach((b) => b.onclick = async () => { const e = f.entradas.find((x) => x.n === b.dataset.clip); try { const bl = await (await fetch(CLIP)).blob(); await addImgs(e.n, [new File([bl], 'copiada.' + (bl.type.split('/')[1] || 'png'), { type: bl.type })], maxDe(e)); } catch (x) { aviso(x.message, 1); } });
      Q('[data-prod]').forEach((b) => b.onclick = () => abrePicker(f.entradas.find((x) => x.n === b.dataset.prod)));
      Q('[data-slot]').forEach((s) => {
        s.onclick = () => { FOCO = s.dataset.slot; Q('.tl-slot').forEach((o) => o.classList.toggle('foco', o === s)); };
        s.ondragover = (ev) => { ev.preventDefault(); s.classList.add('drag'); }; s.ondragleave = () => s.classList.remove('drag');
        s.ondrop = async (ev) => { ev.preventDefault(); s.classList.remove('drag'); await addImgs(s.dataset.slot, [...ev.dataTransfer.files], +s.dataset.max); };
        if (FOCO === s.dataset.slot) s.classList.add('foco');
      });
      Q('[data-tx]').forEach((t) => t.oninput = () => { VAL[t.dataset.tx] = t.value; reavalia(f); });
      const cid = box.querySelector('[data-cid]'); if (cid) cid.oninput = (ev) => { CUS.flowId = ev.target.value; reavalia(f); };
      Q('[data-cn]').forEach((i) => i.onchange = () => { CUS.def[+i.dataset.cn].n = i.value.trim(); desenhaForm(); });
      Q('[data-ct]').forEach((i) => i.onchange = () => { CUS.def[+i.dataset.ct].t = i.value; desenhaForm(); });
      Q('[data-cx]').forEach((b) => b.onclick = () => { CUS.def.splice(+b.dataset.cx, 1); if (!CUS.def.length) CUS.def.push({ n: '', t: 'imgs' }); desenhaForm(); });
      const ca = box.querySelector('[data-cadd]'); if (ca) ca.onclick = () => { CUS.def.push({ n: '', t: 'imgs' }); desenhaForm(); };
      const go = box.querySelector('[data-go]'); if (go) go.onclick = () => rodar(f);
    }
    function reavalia(f) {   // só reavalia o botão (não perde o foco do texto)
      const falta = faltando(f), go = R('form').querySelector('[data-go]'), m = R('form').querySelector('[data-msg]');
      if (go) go.disabled = !!falta.length || !f.ok || ENVIANDO; if (m) m.textContent = falta.length ? 'Falta: ' + falta.join(', ') : 'Gasta crédito da Magnific. Erro do flow não gasta.';
    }
    async function rodar(f) {
      ENVIANDO = true; desenhaForm();
      try {
        const entradas = {}; for (const e of f.entradas) entradas[e.n] = e.t === 'texto' ? VAL[e.n] : (e.t === 'img' ? VAL[e.n][0] : VAL[e.n]);
        const corpo = SEL === 'custom' ? { fluxo: 'custom', flowId: CUS.flowId.trim(), def: f.entradas.map((e) => ({ n: e.n, t: e.t })), entradas } : { fluxo: f.k, entradas };
        await api('/api/teste/rodar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo) });
        aviso('Enviado. O resultado aparece abaixo.'); await carregaHist();
      } catch (e) { aviso(e.message, 1); }
      ENVIANDO = false; desenhaForm();
    }

    /* ── histórico ── */
    const hora = (t) => { const d = new Date(t); return d.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' }) + ' ' + d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }); };
    const img = (n) => '/teste-img/' + encodeURIComponent(n);
    function runHtml(r) {
      const rod = r.status === 'rodando', seg = Math.round(((rod ? Date.now() : r.fim || Date.now()) - r.em) / 1000);
      const st = rod ? `<span class="tl-tag ul"><span class="tl-spin"></span> gerando · ${Math.floor(seg / 60)}:${String(seg % 60).padStart(2, '0')}</span>` : r.status === 'pronto' ? `<span class="tl-tag ok">pronto · ${seg}s</span>` : `<span class="tl-tag er">erro</span>`;
      const ents = r.entradas.map((e) => e.t === 'texto' ? `<div><div class="tl-txt">${esc(e.texto)}</div><div class="tl-mu" style="font-size:11.5px;margin-top:3px">${esc(e.rot)}</div></div>` : e.arquivos.map((a, i) => `<figure><img src="${img(a)}" data-lb="${r.id}:e:${e.n}:${i}" loading="lazy" alt=""><figcaption>${esc(e.rot)}${e.arquivos.length > 1 ? ' ' + (i + 1) : ''}</figcaption></figure>`).join('')).join('');
      const sai = (r.saidas || []).map((a, i) => `<figure class="g"><img src="${img(a)}" data-lb="${r.id}:s:${i}" loading="lazy" alt=""><figcaption><b>Resultado${r.saidas.length > 1 ? ' ' + (i + 1) : ''}</b><a class="tl-b sm" href="${img(a)}?baixar=1">${ic('dl')} Baixar</a><button class="tl-b sm" data-clipset="${esc(a)}" title="Deixa esta imagem pronta para usar em qualquer entrada">${ic('copy')} Usar como entrada</button></figcaption></figure>`).join('');
      return `<div class="tl-run"><div class="tl-rh"><b>${esc(r.nome)}</b>${st}<span class="tl-mu">${hora(r.em)}</span>${r.custo ? `<span class="tl-mu tl-mono">~${r.custo} cr.</span>` : ''}${r.quem && !/^(127\.0\.0\.1|::1)$/.test(r.quem) ? `<span class="tl-tag" title="IP de quem gerou">${esc(r.quem)}</span>` : ''}<span class="tl-sp"></span><button class="tl-b sm" data-repete="${r.id}" title="Carrega este flow e estas entradas no formulário">${ic('re')} Repetir</button></div>
        ${r.status === 'erro' ? `<div class="tl-av er" style="margin:0 0 10px">${esc(r.erro || 'falhou')}</div>` : ''}
        <div class="tl-rs"><div class="tl-gp">${ents}</div>${sai ? `<span class="tl-seta">${ic('right')}</span><div class="tl-gp">${sai}</div>` : ''}</div></div>`;
    }
    function desenhaHist() {
      const h = R('hist');
      R('gasto').textContent = GASTO.execucoes ? `${GASTO.execucoes} geração(ões) · ~${GASTO.creditos} créditos` : 'nenhuma geração ainda';
      if (!HIST.length) { h.innerHTML = '<p class="tl-mu">Nada gerado ainda. Escolha um flow, envie as imagens e clique em Gerar.</p>'; SIG = ''; return; }
      const sig = JSON.stringify(HIST.map((r) => [r.id, r.status, (r.saidas || []).length, r.status === 'rodando' ? Math.floor(Date.now() / 1000) : 0]));
      if (sig === SIG) return; SIG = sig;
      h.innerHTML = HIST.map(runHtml).join('');
      h.querySelectorAll('[data-lb]').forEach((im) => im.onclick = () => {
        const [id, k, a, b] = im.dataset.lb.split(':'), r = HIST.find((x) => x.id === id), lista = []; let ini = 0;
        r.entradas.forEach((e) => { if (e.t !== 'texto') e.arquivos.forEach((f, i) => { if (k === 'e' && e.n === a && i === +b) ini = lista.length; lista.push({ u: img(f), t: e.rot + (e.arquivos.length > 1 ? ' ' + (i + 1) : '') }); }); });
        (r.saidas || []).forEach((f, i) => { if (k === 's' && i === +a) ini = lista.length; lista.push({ u: img(f), t: 'Resultado ' + (i + 1) }); }); abreLb(lista, ini);
      });
      h.querySelectorAll('[data-clipset]').forEach((b) => b.onclick = () => { CLIP = img(b.dataset.clipset); aviso('Imagem copiada: use "usar a imagem copiada" em qualquer entrada.'); desenhaForm(); });
      h.querySelectorAll('[data-repete]').forEach((b) => b.onclick = () => repete(HIST.find((x) => x.id === b.dataset.repete)));
    }
    async function repete(r) {
      if (r.fluxo === 'custom') { SEL = 'custom'; CUS = { flowId: r.flowId, def: r.entradas.map((e) => ({ n: e.n, t: e.t })) }; } else if (FL.find((x) => x.k === r.fluxo)) SEL = r.fluxo; else return;
      VAL = {};
      try { for (const e of r.entradas) { if (e.t === 'texto') VAL[e.n] = e.texto; else { VAL[e.n] = []; for (const a of e.arquivos) VAL[e.n].push(await lerArquivo(await (await fetch(img(a))).blob())); } } } catch (x) { aviso(x.message, 1); }
      desenhaFluxos(); desenhaForm(); el.scrollIntoView({ behavior: 'smooth' }); aviso('Entradas carregadas. Ajuste e clique em Gerar.');
    }
    async function carregaHist() { try { const j = await api('/api/teste/historico'); HIST = j.itens; GASTO = j.gasto; desenhaHist(); } catch {} }

    /* ── visualizador ── */
    let OV = null;
    const fechaOv = () => { if (OV) { OV.remove(); OV = null; document.removeEventListener('keydown', teclas); } };
    function teclas(ev) { if (!OV) return; if (ev.key === 'Escape') fechaOv(); else if (ev.key === 'ArrowLeft') OV.querySelector('[data-p]').click(); else if (ev.key === 'ArrowRight') OV.querySelector('[data-s]').click(); }
    function abreLb(lista, i) {
      fechaOv(); let k = i; OV = document.createElement('div'); OV.className = 'tl-ov';
      OV.innerHTML = `<img class="big" alt=""><div class="tl-bar"><button class="tl-b sm" data-p>${ic('left')}</button><span data-n></span><button class="tl-b sm" data-s>${ic('right')}</button><a class="tl-b sm" data-d download>${ic('dl')} Baixar</a><button class="tl-b sm" data-f>${ic('x')} Fechar</button></div>`;
      const pinta = () => { const x = lista[k]; OV.querySelector('img').src = x.u; OV.querySelector('[data-n]').textContent = `${x.t} · ${k + 1}/${lista.length}`; OV.querySelector('[data-d]').href = x.u.startsWith('data:') ? x.u : x.u + '?baixar=1'; OV.querySelector('[data-d]').download = 'imagem'; };
      OV.onclick = (ev) => { if (ev.target === OV || ev.target.tagName === 'IMG') fechaOv(); };
      OV.querySelector('[data-p]').onclick = (ev) => { ev.stopPropagation(); k = (k + lista.length - 1) % lista.length; pinta(); };
      OV.querySelector('[data-s]').onclick = (ev) => { ev.stopPropagation(); k = (k + 1) % lista.length; pinta(); };
      OV.querySelector('[data-f]').onclick = fechaOv; document.body.append(OV); pinta();
      document.addEventListener('keydown', teclas);
    }

    /* ── imagens dos produtos já baixados (só dentro do app, no computador) ── */
    async function abrePicker(e) {
      const prods = (opt.produtos() || []).filter((p) => p.baixado); if (!prods.length) { aviso('Nenhum produto baixado.', 1); return; }
      const ov = document.createElement('div'); ov.className = 'tl-ov'; let id = (opt.atual && opt.atual()) || prods[0].id; if (!prods.some((p) => p.id === id)) id = prods[0].id;
      ov.innerHTML = `<div class="tl-pk"><header><b>Escolher imagem de um produto</b><select data-pp>${prods.map((p) => `<option value="${esc(p.id)}" ${p.id === id ? 'selected' : ''}>#${esc(p.ref)} · ${esc((p.titulo || p.nome).slice(0, 70))}</option>`).join('')}</select><button class="tl-b sm" data-f>${ic('x')} Fechar</button></header><div class="gd" data-g><p class="tl-mu">Carregando…</p></div></div>`;
      const fecha = () => ov.remove(); ov.onclick = (ev) => { if (ev.target === ov) fecha(); }; ov.querySelector('[data-f]').onclick = fecha; document.body.append(ov);
      const carrega = async (pid) => {
        const g = ov.querySelector('[data-g]'); g.innerHTML = '<p class="tl-mu">Carregando…</p>';
        try {
          const j = await api('/api/produto-imagens/' + encodeURIComponent(pid)); if (!j.itens.length) { g.innerHTML = '<p class="tl-mu">Este produto não tem imagens.</p>'; return; }
          let ult = null; g.innerHTML = j.itens.map((it) => { const pasta = it.rel.includes('/') ? it.rel.split('/')[0] : 'Pasta do produto'; const sep = pasta !== ult ? `<div class="sep">${esc(pasta)}</div>` : ''; ult = pasta;
            return sep + `<button data-rel="${esc(it.rel)}" title="${esc(it.rel)}"><img loading="lazy" src="${urlImg(pid, it.rel)}" alt=""><small>${esc(it.rel.split('/').pop())}</small></button>`; }).join('');
          g.querySelectorAll('[data-rel]').forEach((b) => b.onclick = async () => { try { const bl = await (await fetch(urlImg(pid, b.dataset.rel))).blob(); fecha(); await addImgs(e.n, [new File([bl], b.dataset.rel.split('/').pop(), { type: bl.type })], maxDe(e)); } catch (x) { aviso(x.message, 1); } });
        } catch (x) { g.innerHTML = `<div class="tl-av er">${esc(x.message)}</div>`; }
      };
      ov.querySelector('[data-pp]').onchange = (ev) => carrega(ev.target.value); carrega(id);
    }

    /* colar imagem (Ctrl+V) na entrada em foco, ou na primeira com vaga */
    const colar = async (ev) => {
      if (!el.isConnected) { document.removeEventListener('paste', colar); return; }
      const fs = [...(ev.clipboardData?.files || [])].filter((f) => f.type.startsWith('image/')); if (!fs.length) return;
      const f = atual(); if (!f) return; const ents = f.entradas.filter((e) => e.t !== 'texto'), vaga = (x) => (VAL[x.n] || []).length < maxDe(x);
      const e = ents.find((x) => x.n === FOCO && vaga(x)) || ents.find(vaga); if (!e) return; ev.preventDefault(); await addImgs(e.n, fs, maxDe(e));
    };
    document.addEventListener('paste', colar);

    (async () => {
      try {
        const j = await api('/api/teste/fluxos'); FL = j.fluxos; REDE = j.rede; SEL = (FL.find((f) => f.ok) || FL[0] || {}).k;
        if (!REDE.remoto) {
          const url = REDE.enderecos.map((a) => `http://${a}:${REDE.porta}/`);
          R('rede').innerHTML = url.length ? `<span class="tl-tag" title="${REDE.aberta ? 'O app inteiro está aberto na rede local: abra este endereço em outro aparelho da mesma rede.' : 'Pela rede só a aba de teste abre (/teste); o resto do app fica neste computador.'}">na rede: <span class="tl-mono">${esc(url.map((u) => REDE.aberta ? u : u + 'teste').join(' · '))}</span></span> <button class="tl-b sm" data-cp title="Copiar o endereço">${ic('copy')}</button>` : '';
          const cp = el.querySelector('[data-cp]'); if (cp) cp.onclick = () => navigator.clipboard.writeText(REDE.aberta ? url[0] : url[0] + 'teste').then(() => aviso('Endereço copiado.'), () => aviso('Não consegui copiar.', 1));
        } else R('rede').innerHTML = `<span class="tl-tag ul">acessando pela rede (${esc(REDE.ip)})</span>`;
        desenhaFluxos(); desenhaForm(); await carregaHist();
      } catch (e) { R('form').innerHTML = `<div class="tl-av er">${esc(e.message)}</div>`; }
      const iv = setInterval(() => { if (!el.isConnected) { clearInterval(iv); fechaOv(); return; } if (!document.hidden) carregaHist(); }, 3000);
    })();
  }
  window.TesteUI = { montar };
})();
