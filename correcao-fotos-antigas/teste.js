// Laboratório de teste: roda qualquer flow da Magnific com imagens avulsas (fora dos produtos).
// Não toca em estado.json nem na produção final: tudo fica em data/teste.json e data/teste/.
// Nada é apagado; cada resultado entra com nome novo.
import fs from 'fs';
import path from 'path';
import os from 'os';

export function criarTeste(c) {
  const DIR = path.join(c.DATA, 'teste');
  const ARQ = path.join(c.DATA, 'teste.json');
  fs.mkdirSync(DIR, { recursive: true });
  const ler = () => { try { const d = JSON.parse(fs.readFileSync(ARQ, 'utf8')); d.itens ||= []; d.gasto ||= { execucoes: 0, creditos: 0 }; return d; } catch { return { itens: [], gasto: { execucoes: 0, creditos: 0 } }; } };
  const mex = (fn) => { const d = ler(); fn(d); fs.writeFileSync(ARQ, JSON.stringify(d)); return d; };

  const E = c.ENV;
  const I = (n, rot, extra = {}) => ({ n, t: 'imgs', rot, max: 4, ...extra });     // lista de imagens (1 a max)
  const U = (n, rot, extra = {}) => ({ n, t: 'img', rot, ...extra });                // uma imagem só (string)
  const T = (n, rot, extra = {}) => ({ n, t: 'texto', rot, ...extra });              // texto
  const G = 'Fotos do produto', C = 'Cores e máscara', O = 'Outros';
  const FLUXOS = [
    { k: 'frente45', grupo: G, nome: 'Frente 45° (fundo infinito)', flow: c.FLOW_MELHORIA, custo: c.custo('frente45'), ajuda: 'Melhoria da foto da frente: fundo infinito, luz de estúdio.', entradas: [I(c.FLOW_ENTRADA, 'Foto de entrada')] },
    { k: 'costas45', grupo: G, nome: 'Costas 45° (fundo infinito)', flow: c.FLOW_COSTAS, custo: c.custo('costas45'), ajuda: 'Costas do produto. Pode enviar mais de uma imagem na lista (ex.: foto real + 3D), se o flow espera isso.', entradas: [I(c.FLOW_ENTRADA_COSTAS, 'Foto das costas')] },
    { k: 'frente45_tecido', grupo: G, nome: 'Frente 45° com troca de tecido', flow: c.FLOW_FRENTE_TECIDO, custo: c.custo('frente45', true), ajuda: 'Como a frente, mas o flow troca o tecido pelo que o texto descrever.', entradas: [I(c.FLOW_ENTRADA_FRENTE_TECIDO, 'Foto de entrada'), T(c.FLOW_TEXTO_FRENTE_TECIDO, 'Texto do tecido', { ph: 'Descreva o tecido e a cor (como o prompt de tecido do site)' })] },
    { k: 'costas45_tecido', grupo: G, nome: 'Costas 45° com troca de tecido', flow: c.FLOW_COSTAS_TECIDO, custo: c.custo('costas45', true), ajuda: 'Costas com troca de tecido pelo texto.', entradas: [I(c.FLOW_ENTRADA_COSTAS_TECIDO, 'Foto das costas'), T(c.FLOW_TEXTO_COSTAS_TECIDO, 'Texto do tecido', { ph: 'Descreva o tecido e a cor' })] },
    { k: 'ambiente', grupo: G, nome: 'Ambientada', flow: c.FLOW_AMBIENTE, custo: c.custo('ambiente'), ajuda: 'Coloca o produto num ambiente decorado.', entradas: [U(c.FLOW_ENTRADA_AMBIENTE, 'Foto do produto')] },
    { k: 'troca_base', grupo: G, nome: 'Troca de base', flow: c.FLOW_TROCA_BASE, custo: c.custo('troca_base'), ajuda: 'Troca a base (pés) da foto real por outra. As duas entradas seguem a ligação atual do flow (inversão do .env incluída).', entradas: [I(c.ENTRADA_TB_MESTRE, 'Foto real (mestra)', { max: 1 }), I(c.ENTRADA_TB_REF, 'Base desejada', { max: 1 })] },
    { k: 'mascara', grupo: C, nome: 'Máscara do estofado', flow: c.FLOW_MASCARA, custo: c.custo('mascara'), ajuda: 'Gera a máscara (preto e branco) da parte estofada.', entradas: [I(c.FLOW_ENTRADA_MASCARA, 'Foto do produto', { max: 1 })] },
    { k: 'cor_textura', grupo: C, nome: 'Cor / textura', flow: E.MAGNIFIC_FLOW_ID_COR_TEXTURA || '', custo: 87, estimado: true, ajuda: 'Flow do Gerador: aplica a cor ou textura de uma imagem ao produto.', entradas: [I('cor_2', 'Cor / textura', { max: 1 }), I('produto_referencia_2', 'Produto de referência', { max: 1 })] },
    { k: 'substituir_produto', grupo: C, nome: 'Substituir produto / cor', flow: E.MAGNIFIC_FLOW_ID_SUBSTITUIR_PRODUTO || '', custo: 87, estimado: true, ajuda: 'Flow do Gerador: troca o produto da referência pelo novo.', entradas: [I('produto_referencia_2', 'Produto de referência', { max: 1 }), I('cor_2', 'Novo produto / cor', { max: 1 })] },
    { k: 'tc_ambiente', grupo: C, nome: 'Ambiente para troca de cor', flow: E.MAGNIFIC_FLOW_ID_TC_AMBIENTE || 'ksLh16BU1G', custo: 87, estimado: true, ajuda: 'Flow do módulo "Ambiente + Cores" do Gerador.', entradas: [I('list_9', 'Foto do produto', { max: 1 })] },
    { k: 'modelo', grupo: O, nome: 'Com modelo', flow: E.MAGNIFIC_FLOW_ID_MODELO || '', custo: 87, estimado: true, ajuda: 'Flow do Gerador: foto com modelo humana.', entradas: [I('foto_inicial', 'Foto inicial', { max: 1 })] },
    { k: 'detalhe', grupo: O, nome: 'Detalhes / closes', flow: E.MAGNIFIC_FLOW_ID_DETALHE || '', custo: 87, estimado: true, ajuda: 'Flow do Gerador: recebe a ambientada e devolve vários closes, conforme o texto.', entradas: [I('fotos_com_ambiente_2', 'Foto ambientada', { max: 1 }), T('detalhes_2', 'Pedidos de close', { ph: 'Ex.: 3 detalhes: costura do braço, pé, textura do tecido' })] },
  ];
  const porK = (k) => FLUXOS.find((f) => f.k === k);
  const ID_OK = /^[A-Za-z0-9_-]{4,60}$/, NOME_OK = /^[A-Za-z0-9_.-]{1,60}$/;

  // ── rede: de onde vem o pedido ──
  let _ips = null, _ipsEm = 0;   // lista dos IPs deste computador (guardada por 10 s: é consultada a cada pedido)
  const ipsLocais = () => { if (_ips && Date.now() - _ipsEm < 10000) return _ips; const s = new Set(['127.0.0.1', '::1']); for (const l of Object.values(os.networkInterfaces())) for (const i of l || []) s.add(i.address); _ips = s; _ipsEm = Date.now(); return s; };
  const ipDe = (req) => String(req.socket.remoteAddress || '').replace(/^::ffff:/, '');
  const ehLocal = (req) => ipsLocais().has(ipDe(req));
  const enderecosRede = () => { const o = []; for (const l of Object.values(os.networkInterfaces())) for (const i of l || []) if (i.family === 'IPv4' && !i.internal) o.push(i.address); return o; };
  // Rede local: por padrão o app inteiro fica aberto para os aparelhos da mesma rede. Para voltar a liberar só a aba de teste,
  // ponha CORRECAO_REDE=teste no .env do site. Ações que abrem janelas no PC (Explorer) nunca valem para quem vem da rede.
  const ABERTA = String(c.ENV.CORRECAO_REDE || 'tudo').toLowerCase() !== 'teste';
  const soNoPc = (rota) => /\/abrir$/.test(rota);
  const rotaLiberadaNaRede = (rota) => rota === '/teste' || rota === '/teste.html' || rota === '/teste-ui.js' || rota.startsWith('/api/teste/') || rota.startsWith('/teste-img/') || rota === '/favicon.svg' || rota === '/favicon.ico';

  // ── execução ──
  const EXT = { 'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp' };
  const RX_IMG = /^data:(image\/(?:png|jpeg|webp));base64,([A-Za-z0-9+/=]+)$/;
  const rodandoAgora = new Set();

  async function acompanhar(id, runId) {
    const ini = Date.now();
    try {
      for (;;) {
        await c.dormir(3000);
        const d = await c.magnificStatus(runId), st = String(d.status || '').toLowerCase(), urls = c.urlsDoResultado(d);
        if (['completed', 'succeeded', 'success', 'completed_with_errors'].includes(st) && urls.length) {
          const arqs = [];
          for (const [i, u] of urls.entries()) {
            const r = await fetch(u); const ct = (r.headers.get('content-type') || '').split(';')[0];
            const nome = `${id}_saida${i + 1}${EXT[ct] || '.png'}`;
            fs.writeFileSync(path.join(DIR, nome), Buffer.from(await r.arrayBuffer()), { flag: 'wx' }); arqs.push(nome);
          }
          mex((x) => { const it = x.itens.find((q) => q.id === id); if (!it) return; it.status = 'pronto'; it.saidas = arqs; it.fim = Date.now(); x.gasto.execucoes++; x.gasto.creditos += it.custo || 0; });
          return;
        }
        if (['failed', 'error', 'cancelled', 'canceled'].includes(st) || st.startsWith('completed')) throw new Error(d.error_message || `o flow terminou sem imagem (${st}). Erro não gasta crédito.`);
        if (Date.now() - ini > 12 * 60e3) throw new Error('tempo esgotado (12 min)');
      }
    } catch (e) {
      mex((x) => { const it = x.itens.find((q) => q.id === id); if (it) { it.status = 'erro'; it.erro = String(e.message || e).slice(0, 400); it.fim = Date.now(); } });
    } finally { rodandoAgora.delete(id); }
  }

  async function rodar(b, ip) {
    let def;
    if (b.fluxo === 'custom') {
      if (!ID_OK.test(String(b.flowId || ''))) throw Object.assign(new Error('ID do flow inválido.'), { http: 400 });
      const es = Array.isArray(b.def) ? b.def : [];
      if (!es.length || es.length > 8) throw Object.assign(new Error('Informe de 1 a 8 entradas.'), { http: 400 });
      def = { k: 'custom', nome: 'Flow personalizado', flow: b.flowId, custo: 0, entradas: es.map((e) => { if (!NOME_OK.test(String(e.n || '')) || !['imgs', 'img', 'texto'].includes(e.t)) throw Object.assign(new Error('Entrada personalizada inválida.'), { http: 400 }); return { n: e.n, t: e.t, rot: e.n, max: 4 }; }) };
    } else def = porK(b.fluxo);
    if (!def) throw Object.assign(new Error('Flow desconhecido.'), { http: 400 });
    if (!def.flow) throw Object.assign(new Error('Este flow não tem ID configurado no .env.'), { http: 400 });
    if (rodandoAgora.size >= 4) throw Object.assign(new Error('Já há 4 testes rodando. Espere algum terminar.'), { http: 429 });

    const id = 't' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5);
    const inputs = {}, guardadas = [];
    for (const [ie, e] of def.entradas.entries()) {
      const v = b.entradas?.[e.n];
      if (e.t === 'texto') {
        const t = String(v ?? '').trim().slice(0, 8000);
        if (!t) throw Object.assign(new Error(`Preencha o texto "${e.rot}".`), { http: 400 });
        inputs[e.n] = t; guardadas.push({ n: e.n, rot: e.rot, t: 'texto', texto: t });
      } else {
        const lista = (Array.isArray(v) ? v : [v]).filter(Boolean);
        if (!lista.length) throw Object.assign(new Error(`Falta a imagem "${e.rot}".`), { http: 400 });
        if (lista.length > (e.max || 4)) throw Object.assign(new Error(`"${e.rot}" aceita até ${e.max || 4} imagem(ns).`), { http: 400 });
        const arqs = [];
        for (const [j, du] of lista.entries()) {
          const m = RX_IMG.exec(String(du)); if (!m) throw Object.assign(new Error(`"${e.rot}": imagem inválida (use PNG, JPG ou WebP).`), { http: 400 });
          const nome = `${id}_entrada${ie + 1}_${j + 1}${EXT[m[1]]}`;
          fs.writeFileSync(path.join(DIR, nome), Buffer.from(m[2], 'base64'), { flag: 'wx' }); arqs.push(nome);
        }
        inputs[e.n] = e.t === 'img' ? lista[0] : lista; guardadas.push({ n: e.n, rot: e.rot, t: e.t, arquivos: arqs });
      }
    }
    const runId = await c.magnificRodar(inputs, def.flow);   // se a Magnific recusar, lança o motivo e nada é gravado
    const item = { id, runId, fluxo: def.k, nome: def.nome, flowId: def.flow, status: 'rodando', em: Date.now(), custo: def.custo || 0, entradas: guardadas, saidas: [], quem: ip, nota: String(b.nota || '').slice(0, 200) };
    mex((x) => { x.itens.push(item); });
    rodandoAgora.add(id); acompanhar(id, runId);
    return item;
  }

  // gerações que ficaram "rodando" quando o servidor reiniciou: retoma o acompanhamento (elas seguem na Magnific)
  function retomar() {
    for (const it of ler().itens) if (it.status === 'rodando' && it.runId && !rodandoAgora.has(it.id)) { rodandoAgora.add(it.id); acompanhar(it.id, it.runId); console.log('[teste retomado]', it.runId); }
  }

  const visto = new Set();
  async function tratar(req, res, rota, u) {
    const rede = !ehLocal(req), ip = ipDe(req);
    if (rede && !ABERTA && rota === '/') { res.writeHead(302, { Location: '/teste' }); res.end(); return true; }   // modo "só teste": endereço do PC vai direto à aba de teste
    if (rede && !ABERTA && !rotaLiberadaNaRede(rota)) { c.json(res, 403, { erro: 'Pela rede só a aba de teste está liberada (/teste). O resto do site fica só neste computador.' }); return true; }
    if (rede && soNoPc(rota)) { c.json(res, 403, { erro: 'Abrir pasta no Explorer só funciona no computador onde o servidor roda.' }); return true; }
    if (rede && !visto.has(ip)) { visto.add(ip); console.log(`[rede] ${ip} entrou no app`); }
    if (req.method === 'GET' && rota === '/api/teste/fluxos') {
      c.json(res, 200, { fluxos: FLUXOS.map((f) => ({ k: f.k, grupo: f.grupo, nome: f.nome, ajuda: f.ajuda, custo: f.custo, estimado: !!f.estimado, ok: !!f.flow, flow: f.flow, entradas: f.entradas })), rede: { enderecos: enderecosRede(), porta: c.PORTA, remoto: rede, ip, aberta: ABERTA } });
      return true;
    }
    if (req.method === 'GET' && rota === '/api/teste/historico') {
      const d = ler(); c.json(res, 200, { itens: d.itens.slice(-40).reverse(), gasto: d.gasto }); return true;
    }
    if (req.method === 'POST' && rota === '/api/teste/rodar') {
      try { c.json(res, 200, { ok: true, item: await rodar(await c.corpo(req), ip) }); }
      catch (e) { c.json(res, e.http || 502, { erro: String(e.message || e) }); }
      return true;
    }
    let m;
    if (req.method === 'GET' && (m = rota.match(/^\/teste-img\/([\w.-]+)$/))) {
      const f = path.join(DIR, m[1]);
      if (!fs.existsSync(f)) { res.writeHead(404); res.end(); return true; }
      const h = { 'Content-Type': c.MIME[path.extname(f).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'max-age=3600' };
      if (u.searchParams.get('baixar')) h['Content-Disposition'] = `attachment; filename="${m[1]}"`;
      res.writeHead(200, h); fs.createReadStream(f).pipe(res); return true;
    }
    return false;
  }
  return { tratar, retomar, ehLocal, rotaLiberadaNaRede, enderecosRede, aberta: ABERTA };
}
