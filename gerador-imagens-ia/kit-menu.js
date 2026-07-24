/* ========================================================================
   Menu rápido de ferramentas — cápsula fixa no centro-esquerda da tela,
   com os ícones de todas as ferramentas do Kit. Passar o mouse expande e
   revela os nomes; clique fora fecha (fallback pra toque, sem hover).

   Modo compacto (window.__KIT_COMPACT__=true): usado no d Rossi Studio,
   cujo próprio painel de configurações ocupa toda a lateral esquerda — em
   vez da cápsula de ícones ficar sempre visível ali (tampando os controles
   da ferramenta), fica só um quadradinho com uma seta colado na borda, e
   SÓ expande com clique (sem hover), pra não roubar espaço/atenção do
   painel enquanto o usuário está mexendo nele.

   Path resolution: a maioria das ferramentas mora na mesma árvore estática
   (GitHub Pages ou aberta local), então um link relativo resolve certo
   contanto que a página saiba sua própria profundidade (window.__KIT_DEPTH__:
   0 pra páginas na raiz, 1 pra páginas dentro de uma subpasta).

   Duas ferramentas (Gerador de Imagens IA e Compressor de Vídeos) rodam em
   servidores próprios na rede local (outra origem) — pra essas, uso a URL
   absoluta do IP da rede, igual o hub já faz.

   E pras páginas QUE VIVEM dentro do gerador-imagens-ia (outra origem,
   sem acesso aos arquivos da árvore estática): pra voltar a uma ferramenta
   estática, preciso de uma URL absoluta de volta. Resolvo isso passando
   "?kitBack=<url de origem>" quando o menu linka PARA lá — a própria página
   remota lê esse parâmetro e guarda em localStorage (mesma origem, funciona
   normalmente dali em diante). Se abriram a ferramenta remota direto (sem
   passar pelo menu), cai no fallback do GitHub Pages.

   Tema: segue o data-theme já aplicado em <html> pelo theme.js compartilhado
   (dark/light), e reage a trocas de tema em tempo real.
   ======================================================================== */
(function () {
  const GH_PAGES_FALLBACK = 'https://mktdrossi-jhonatas.github.io/Kit-Ferramenta-Marketing-Drossi/';
  const LS_BACK = 'kit_back_base';

  const TOOLS = [
    { id: 'hub', icon: '🏠', name: 'Hub', path: 'index.html' },
    { id: 'catalogo-prompts', icon: '✨', name: 'Catálogo de Prompts', path: 'catalogo-prompts/index.html' },
    { id: 'imgcrop', icon: '✂️', name: 'Recorte e Ajuste de Imagens', path: 'imgcrop/index.html' },
    { id: 'drossi-studio', icon: '🖼️', name: 'd Rossi Studio', path: 'drossi-studio/index.html' },
    { id: 'gerador-imagens-ia', icon: '✨', name: 'Gerador de Imagens IA', absolute: 'http://192.168.2.115:3500/catalogo.html', remote: true },
    { id: 'gerador-kit', icon: '🪑', name: 'Gerador de Kit', path: 'gerador-kit/index.html' },
    { id: 'compressor-imagens', icon: '🗜️', name: 'Compressor de Imagens', path: 'compressor-imagens/index.html' },
    { id: 'photo-scanner', icon: '📷', name: 'Contador de Imagens', path: 'photo-scanner/index.html' },
    { id: 'compressor-videos', icon: '🎬', name: 'Compressor de Vídeos', absolute: 'http://192.168.2.115:3100/compress.html', remote: true },
  ];

  const isRemotePage = !!window.__KIT_REMOTE__;
  const depth = window.__KIT_DEPTH__ || 0;
  const current = window.__KIT_CURRENT__ || '';
  const compact = !!window.__KIT_COMPACT__;

  /* ---------- resolve "voltar pra base estática" quando estamos numa origem remota ---------- */
  let staticBase = null;
  if (isRemotePage) {
    const params = new URLSearchParams(location.search);
    const fromParam = params.get('kitBack');
    if (fromParam) { staticBase = fromParam; try { localStorage.setItem(LS_BACK, fromParam); } catch (_) {} }
    else { try { staticBase = localStorage.getItem(LS_BACK); } catch (_) {} }
    if (!staticBase) staticBase = GH_PAGES_FALLBACK;
    if (!staticBase.endsWith('/')) staticBase += '/';
  }

  function hrefFor(tool) {
    if (tool.absolute) {
      if (isRemotePage) return tool.absolute;
      const back = new URL('../'.repeat(depth) || './', location.href).href;
      const sep = tool.absolute.includes('?') ? '&' : '?';
      return tool.absolute + sep + 'kitBack=' + encodeURIComponent(back);
    }
    if (isRemotePage) return staticBase + tool.path;
    return '../'.repeat(depth) + tool.path;
  }

  /* ---------- estilo (segue o data-theme do theme.js) ---------- */
  function injectStyle() {
    const css = `
    #km-root{position:fixed;left:16px;top:50%;transform:translateY(-50%);z-index:99998;
      font-family:-apple-system,'Instrument Sans',Inter,sans-serif;}
    #km-cap{display:flex;flex-direction:column;align-items:stretch;width:60px;padding:10px 0;
      border-radius:30px;overflow:hidden;background:#17130e;box-shadow:0 16px 46px rgba(0,0,0,.4),0 0 0 1px rgba(255,255,255,.06);
      opacity:.5;transform:scale(.86);transform-origin:center left;
      transition:width .38s cubic-bezier(.22,.9,.2,1),max-height .38s cubic-bezier(.22,.9,.2,1),
        border-radius .38s cubic-bezier(.22,.9,.2,1),background .2s ease,
        opacity .3s ease,transform .3s cubic-bezier(.22,.9,.2,1);}
    #km-cap:hover,#km-cap.km-open{opacity:1;transform:scale(1);}
    #km-cap:not(.km-compact):hover,#km-cap.km-open{width:252px;}
    :root[data-theme="light"] #km-cap{background:#fbf9f5;box-shadow:0 16px 46px rgba(60,40,20,.16),0 0 0 1px rgba(0,0,0,.06);}

    /* modo compacto (d Rossi Studio): começa como quadradinho com seta, só clique expande */
    #km-cap.km-compact{width:44px;max-height:44px;padding:0;border-radius:13px;}
    #km-cap.km-compact.km-open{width:252px;max-height:640px;padding:10px 0;border-radius:30px;}
    .km-arrow{display:none;align-items:center;justify-content:center;width:44px;height:44px;
      font-size:19px;color:#d8b877;flex:none;transition:transform .3s ease;}
    :root[data-theme="light"] .km-arrow{color:#a07d3f;}
    #km-cap.km-compact .km-arrow{display:flex;}
    #km-cap.km-compact.km-open .km-arrow{display:none;}

    .km-item{display:flex;align-items:center;height:52px;text-decoration:none;color:#efe6d8;position:relative;flex:none}
    :root[data-theme="light"] .km-item{color:#3a2c1c;}
    #km-cap.km-compact:not(.km-open) .km-item{display:none;}
    .km-item:hover{background:rgba(216,184,119,.14)}
    :root[data-theme="light"] .km-item:hover{background:rgba(160,125,63,.1)}
    .km-item.active{background:rgba(216,184,119,.2)}
    :root[data-theme="light"] .km-item.active{background:rgba(160,125,63,.16)}
    .km-item.active .km-icon{color:#d8b877}
    :root[data-theme="light"] .km-item.active .km-icon{color:#a07d3f}
    .km-icon{width:60px;flex:none;display:flex;align-items:center;justify-content:center;font-size:23px;line-height:1}
    .km-label{white-space:nowrap;font-size:13.5px;font-weight:700;letter-spacing:.01em;opacity:0;transform:translateX(-6px);
      transition:opacity .22s ease,transform .22s ease;overflow:hidden}
    #km-cap:not(.km-compact):hover .km-label,#km-cap.km-open .km-label{opacity:1;transform:translateX(0);transition-delay:.08s}
    .km-remote-tag{margin-left:auto;margin-right:14px;font-size:9.5px;opacity:.42;flex:none;white-space:nowrap}
    `;
    const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
  }

  function el(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }

  function build() {
    injectStyle();
    const root = el('div'); root.id = 'km-root';
    const cap = el('div'); cap.id = 'km-cap'; if (compact) cap.classList.add('km-compact');

    if (compact) cap.appendChild(el('span', 'km-arrow', '›'));

    TOOLS.forEach(tool => {
      const a = el('a', 'km-item' + (tool.id === current ? ' active' : ''));
      a.href = hrefFor(tool);
      a.innerHTML = `<span class="km-icon">${tool.icon}</span><span class="km-label">${tool.name}</span>` +
        (tool.remote ? '<span class="km-remote-tag">rede</span>' : '');
      cap.appendChild(a);
    });

    if (compact) {
      // modo compacto: só clique (nunca hover) abre/fecha
      cap.addEventListener('click', (e) => {
        if (!cap.classList.contains('km-open')) {
          e.preventDefault();
          cap.classList.add('km-open');
        }
      });
      document.addEventListener('click', (e) => {
        if (cap.classList.contains('km-open') && !cap.contains(e.target)) cap.classList.remove('km-open');
      });
    } else {
      // toque/teclado como fallback pra hover (dispositivos sem hover)
      let openByClick = false;
      cap.addEventListener('click', (e) => {
        if (!openByClick && !e.target.closest('a')?.getAttribute('href')) return;
        if (!cap.classList.contains('km-open') && !matchMedia('(hover:hover)').matches) {
          e.preventDefault();
          openByClick = true;
          cap.classList.add('km-open');
        }
      });
      document.addEventListener('click', (e) => {
        if (openByClick && !cap.contains(e.target)) { cap.classList.remove('km-open'); openByClick = false; }
      });
    }

    root.appendChild(cap);
    document.body.appendChild(root);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
})();
