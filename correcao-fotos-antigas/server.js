// Correção de Fotos Antigas — site de aprovação (sem dependências, só Node).
// Regras: nunca apaga nem sobrescreve arquivo; fotos originais só são lidas;
// resultados novos entram em <pasta do produto>/_novas com nome novo.
import http from 'http';
import fs from 'fs';
import path from 'path';
import os from 'os';
import { spawn } from 'child_process';
import { fileURLToPath } from 'url';
import { construirFontes, calcularReuso } from './reuso.js';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const PORTA = Number(process.env.PORT) || 3700;
const DATA = path.join(AQUI, 'data');
const PUB = path.join(AQUI, 'public');
const RAIZ_SITE = 'W:\\2026\\Correção Fotos Antigas\\_site';
for (const d of ['', 'produtos', 'historico']) fs.mkdirSync(path.join(DATA, d), { recursive: true });

// ── chave e flow (lidos do .env do gerador de imagens; nunca enviados ao navegador) ──
function lerEnv(p) {
  const o = {};
  try { for (const l of fs.readFileSync(p, 'utf8').split(/\r?\n/)) { const m = l.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/); if (m) o[m[1]] = m[2].replace(/^["']|["']$/g, ''); } } catch {}
  return o;
}
const ENV = { ...lerEnv(path.join(AQUI, '..', 'gerador-imagens-ia', '.env')), ...lerEnv(path.join(AQUI, '.env')), ...process.env };
const MAG_KEY = ENV.MAGNIFIC_API_KEY || '';
const FLOW_MELHORIA = ENV.MAGNIFIC_FLOW_ID_MELHORIA || 'xSXvjfWKMO';
const FLOW_ENTRADA = ENV.MAGNIFIC_FLOW_ENTRADA_MELHORIA || 'list_42';
// flow separado para costas (prompt próprio); sem fallback para não gerar costas com o prompt de frente
const FLOW_COSTAS = ENV.MAGNIFIC_FLOW_ID_COSTAS || 'VXwWMMUe94';
const FLOW_ENTRADA_COSTAS = ENV.MAGNIFIC_FLOW_ENTRADA_COSTAS || 'list_50';
const CUSTO = Number(ENV.CREDIT_COST_PER_RUN) || 87;
// flow que gera o AMBIENTE (cenário) a partir de uma foto; custo estimado configurável (padrão = o mesmo dos outros flows)
// nomes próprios (_CORRECAO): o .env do gerador de imagens já usa MAGNIFIC_FLOW_ID_AMBIENTE para OUTRO flow
// usa o flow de ambiente que já funciona no gerador de imagens (recebe 1 foto em image_2, como texto data:/URL, não lista). O xscojfWKMO devolveu só um cenário sem o produto.
const FLOW_AMBIENTE = ENV.CORRECAO_FLOW_ID_AMBIENTE || 'kh016BU1GT';
const FLOW_ENTRADA_AMBIENTE = ENV.CORRECAO_FLOW_ENTRADA_AMBIENTE || 'image_2';
const CUSTO_AMBIENTE = Number(ENV.CREDIT_COST_AMBIENTE) || CUSTO;
// flow da Magnific que devolve a máscara binária do tecido (o mesmo do gerador de imagens: tc_mascara, entrada list_1); custo = estimativa configurável
const FLOW_MASCARA = ENV.CORRECAO_FLOW_ID_MASCARA || ENV.MAGNIFIC_FLOW_ID_TC_MASCARA || 'LwUmswO4tg';
const FLOW_ENTRADA_MASCARA = ENV.CORRECAO_FLOW_ENTRADA_MASCARA || 'list_1';
const CUSTO_MASCARA = Number(ENV.CREDIT_COST_MASCARA) || CUSTO;
// ── controle de uso: quanto cada flow gasta (créditos aproximados, vistos no botão Generate da Magnific) e quanto o trabalho local "economiza" ──
// data/custos.json guarda os valores editáveis pela tela; o que não estiver lá usa o padrão abaixo
const NOMES_GASTO = { frente45: 'Frente 45° (fundo infinito)', costas45: 'Costas 45° (fundo infinito)', frente45_tecido: 'Frente 45° com troca de tecido', costas45_tecido: 'Costas 45° com troca de tecido', ambiente: 'Ambiente', mascara: 'Máscara (Magnific)' };
const NOMES_ECONOMIA = { detalhe: 'Detalhes (D\'Rossi Studio)', troca_frente45: 'Troca de cor · frente 45°', troca_costas45: 'Troca de cor · costas 45°', troca_ambiente: 'Troca de cor · ambiente', kit: 'Kits' };
const CUSTOS_PADRAO = {
  gasto: { frente45: 50, costas45: 50, frente45_tecido: 50, costas45_tecido: 50, ambiente: 87, mascara: 50 },
  economia: { detalhe: 50, troca_frente45: 50, troca_costas45: 50, troca_ambiente: 87, kit: 0 },
};
function custos() { const f = ler('custos.json', {}); return { gasto: { ...CUSTOS_PADRAO.gasto, ...(f.gasto || {}) }, economia: { ...CUSTOS_PADRAO.economia, ...(f.economia || {}) } }; }
const chaveGasto = (alvo, tecido) => (alvo === 'ambiente' ? 'ambiente' : alvo === 'mascara' ? 'mascara' : (alvo === 'costas45' ? 'costas45' : 'frente45') + (tecido ? '_tecido' : ''));
const custoFlow = (alvo, tecido) => custos().gasto[chaveGasto(alvo, tecido)];
// chave de um detalhe: a cor (ou, sem cor, o nome do arquivo sem o sufixo _2, _3...), para a arte refeita contar uma vez só
const kDet = (rel, cor) => String(cor || String(rel).replace(/^_final\/detalhe_/, '').replace(/(_\d+)?\.\w+$/, '')).toLowerCase().replace(/[\s_-]+/g, '_');
// histórico linha a linha (gerações na Magnific e trabalho local), do mais novo para o mais antigo
function historicoUso() {
  const C = custos(), e = estado(), gastos = [], salvos = [];
  for (const p of produtos()) {
    const s = e[p.id]; if (!s) continue;
    const base = { id: p.id, ref: p.ref, produto: tituloDe(p) };
    const jaTroca = new Set();   // a economia conta UMA vez por entrega (cor + ângulo); refazer a mesma troca não soma de novo
    for (const r of s.runs || []) {
      if (r.alvo === 'kit') { if (r.status === 'pronto') salvos.push({ ...base, em: r.em, tipo: 'kit', nome: NOMES_ECONOMIA.kit + ' ' + (r.kit || ''), cor: r.cor || '', creditos: C.economia.kit || 0 }); continue; }
      if (String(r.tecido || '').startsWith('recolor')) { const tk = (r.cor || '') + '|' + r.alvo; if (r.status === 'pronto' && !r.descartado && !jaTroca.has(tk)) { jaTroca.add(tk); const k = 'troca_' + r.alvo; salvos.push({ ...base, em: r.em, tipo: k, nome: NOMES_ECONOMIA[k] || k, cor: r.cor || '', creditos: C.economia[k] || 0 }); } continue; }
      const k = chaveGasto(r.alvo, r.tecido); gastos.push({ ...base, em: r.em, tipo: k, nome: NOMES_GASTO[k] || k, cor: r.cor || '', creditos: C.gasto[k] || 0, status: r.status });
    }
    for (const [rel, m] of Object.entries(s.mascaras || {})) {
      const n = m.geracoes || (m.origem === 'magnific' ? 1 : 0);
      if (n) gastos.push({ ...base, em: m.em, tipo: 'mascara', nome: NOMES_GASTO.mascara, cor: '', creditos: (C.gasto.mascara || 0) * n, vezes: n, status: m.status });
    }
    // detalhes: a data vem do arquivo gravado em _final (a lista não guarda a hora)
    const pasta = pastaDoProduto(p), cores = {}, rels = new Set();
    for (const i of s.final?.itens || []) if (i.tipo === 'detalhe') { rels.add(i.rel); cores[i.rel] = i.cor || ''; }
    for (const r of s.final?.removidos || []) if (String(r).startsWith('_final/detalhe')) rels.add(r);
    for (const [cor, v] of Object.entries(s.detalhes?.porCor || {})) { rels.add(v); cores[v] = cores[v] || cor; }
    const jaDet = new Set();   // detalhe: uma economia por cor, mesmo que a arte tenha sido refeita (_2, _3...)
    for (const rel of rels) {
      const dk = kDet(rel, cores[rel]); if (jaDet.has(dk)) continue; jaDet.add(dk);
      let em = ''; try { if (pasta) em = fs.statSync(path.join(pasta, rel)).mtime.toISOString(); } catch {}
      salvos.push({ ...base, em, tipo: 'detalhe', nome: NOMES_ECONOMIA.detalhe, cor: cores[rel] || '', creditos: C.economia.detalhe || 0 });
    }
  }
  const ord = (a, b) => String(b.em).localeCompare(String(a.em));
  return { gastos: gastos.sort(ord).slice(0, 1000), salvos: salvos.sort(ord).slice(0, 1000) };
}
// soma tudo o que está guardado: gerações na Magnific (gasto) e trabalho local que, sem a ferramenta, seria outra geração (economia)
// ── reaproveitamento: imagens prontas (produção final) de outros anúncios do mesmo produto; só calcula, copiar exige clique ──
const ctxReuso = () => ({ produtos: produtos(), estado: estado(), meta: (p) => ler(`produtos/${p.id}.json`, null)?.meta || {} });
const tituloDe = (p) => ler(`produtos/${p.id}.json`, null)?.meta?.titulo_site || p.nome;
// copia (só arquivos NOVOS, nunca sobrescreve) as imagens de outros anúncios para a pasta _final do produto; devolve o que entrou
function copiarReuso(p, pasta, copiar) {
  const destDir = path.join(pasta, '_final'); fs.mkdirSync(destDir, { recursive: true });
  const novos = [], mapa = {}; let puladas = 0;
  for (const it of copiar) {
    if (it.jaCopiado) { puladas++; continue; }
    const src = achar(it.srcId), pa = src && pastaDoProduto(src), arq = pa && seguro(pa, it.srcRel);
    if (!arq || !fs.existsSync(arq)) { puladas++; continue; }
    const ext = path.extname(arq).toLowerCase() || '.png', base = `reuso${it.srcRef}_${it.comp}_${it.slot}_${nomePasta(it.cor || 'sem-cor').replace(/ /g, '-')}`;
    let n = 1, nome; do { nome = `${base}_v${n++}${ext}`; } while (fs.existsSync(path.join(destDir, nome)));
    fs.copyFileSync(arq, path.join(destDir, nome), fs.constants.COPYFILE_EXCL);
    novos.push({ rel: '_final/' + nome, tipo: it.slot, cor: it.cor || '' }); mapa[`${it.srcId}|${it.srcRel}`] = '_final/' + nome;
  }
  return { novos, mapa, puladas };
}
// VÍNCULO com o anúncio de origem: um produto que já reaproveitou fotos acompanha a produção final de quem as forneceu.
// Cópia cuja origem saiu da produção final de lá → sai da lista daqui (o arquivo fica na pasta); foto nova/trocada lá → entra aqui.
async function sincronizarReuso(p) {
  const pasta = pastaDoProduto(p); if (!pasta) return null;
  const mapa0 = estado()[p.id]?.reaproveitados || {}; if (!Object.keys(mapa0).length) return null;   // só acompanha quem já reaproveitou (com o clique)
  const naFinal = (id) => new Set((estado()[id]?.final?.itens || []).map((i) => i.rel));
  const obs = {}, cache = {};
  for (const [k, copia] of Object.entries(mapa0)) { const i = k.indexOf('|'), sid = k.slice(0, i), srel = k.slice(i + 1); const set = (cache[sid] ||= naFinal(sid)); if (!set.has(srel)) obs[k] = copia; }
  const sai = new Set(Object.values(obs));
  if (sai.size) await mexerEstado((e) => { const s = e[p.id]; if (!s) return;
    s.reaproveitados = Object.fromEntries(Object.entries(s.reaproveitados || {}).filter(([k]) => !(k in obs)));
    if (s.final) s.final = { ...s.final, itens: (s.final.itens || []).filter((i) => !sai.has(i.rel)) }; });
  const c = ctxReuso(), r = calcularReuso(c, p, construirFontes(c));
  const { novos, mapa } = copiarReuso(p, pasta, r.copiar);
  if (novos.length) await mexerEstado((e) => { const s = (e[p.id] ||= {}); const itens = [...(s.final?.itens || [])]; for (const n of novos) if (!itens.some((i) => i.rel === n.rel)) itens.push(n);
    s.final = { ...(s.final || {}), removidos: s.final?.removidos || [], itens: itens.slice(0, 200) }; s.reaproveitados = { ...(s.reaproveitados || {}), ...mapa }; });
  if (sai.size || novos.length) ativ({ estado: 'aguardando', quem: 'sistema', produto: p.nome, texto: `Produção final de ${p.ref} atualizada pelo anúncio de origem: ${novos.length} nova(s), ${sai.size} que saiu/saíram.` }, `Reuso sincronizado: ${p.ref} (+${novos.length} / -${sai.size})`);
  return { removidas: sai.size, copiadas: novos.length };
}
// depois que a produção final de um anúncio muda, atualiza quem reaproveitou fotos dele
async function sincronizarDependentes(origemId) {
  for (const q of produtos()) { if (q.id === origemId) continue; const m = estado()[q.id]?.reaproveitados || {}; if (!Object.keys(m).some((k) => k.startsWith(origemId + '|'))) continue;
    try { await sincronizarReuso(q); } catch (e) { console.error('sincronizarReuso', q.id, e.message); } }
}
function calcularUso() {
  const C = custos(), e = estado(), hoje = new Date().toLocaleDateString('sv');
  const dia = (iso) => { try { return new Date(iso).toLocaleDateString('sv'); } catch { return ''; } };
  const gasto = {}, eco = {}, ultimas = [];
  const add = (o, k, cred, h) => { const x = (o[k] ||= { n: 0, creditos: 0, hoje: 0, hojeCreditos: 0 }); x.n++; x.creditos += cred; if (h) { x.hoje++; x.hojeCreditos += cred; } };
  for (const p of produtos()) {
    const s = e[p.id]; if (!s) continue;
    const detalhes = new Set(), jaTroca = new Set();   // economia: uma vez por entrega (cor + ângulo / cor), refazer não soma de novo
    for (const r of s.runs || []) {
      const h = dia(r.em) === hoje;
      if (r.alvo === 'kit') { if (r.status === 'pronto') add(eco, 'kit', C.economia.kit || 0, h); continue; }
      if (String(r.tecido || '').startsWith('recolor')) { const tk = (r.cor || '') + '|' + r.alvo; if (r.status === 'pronto' && !r.descartado && !jaTroca.has(tk)) { jaTroca.add(tk); const k = 'troca_' + r.alvo; add(eco, k, C.economia[k] || 0, h); } continue; }
      const k = chaveGasto(r.alvo, r.tecido); add(gasto, k, C.gasto[k] || 0, h);
      ultimas.push({ em: r.em, produto: tituloDe(p), ref: p.ref, tipo: k, creditos: C.gasto[k] || 0, status: r.status });
    }
    for (const m of Object.values(s.mascaras || {})) {
      const n = m.geracoes || (m.origem === 'magnific' ? 1 : 0);
      for (let i = 0; i < n; i++) add(gasto, 'mascara', C.gasto.mascara || 0, i === n - 1 && dia(m.em) === hoje);
      if (n) ultimas.push({ em: m.em, produto: tituloDe(p), ref: p.ref, tipo: 'mascara', creditos: (C.gasto.mascara || 0) * n, status: m.status, vezes: n });
    }
    for (const i of s.final?.itens || []) if (i.tipo === 'detalhe') detalhes.add(i.rel);
    for (const r of s.final?.removidos || []) if (String(r).startsWith('_final/detalhe')) detalhes.add(r);
    for (const v of Object.values(s.detalhes?.porCor || {})) detalhes.add(v);
    const corDet = {}; for (const i of s.final?.itens || []) if (i.tipo === 'detalhe') corDet[i.rel] = i.cor || ''; for (const [c, v] of Object.entries(s.detalhes?.porCor || {})) corDet[v] = corDet[v] || c;
    const chavesDet = new Set([...detalhes].map((rel) => kDet(rel, corDet[rel])));   // uma por cor, mesmo com a arte refeita (_2, _3...)
    for (let i = 0; i < chavesDet.size; i++) add(eco, 'detalhe', C.economia.detalhe || 0, false);
  }
  const linhas = (nomes, unit, o) => Object.keys(nomes).map((k) => ({ k, nome: nomes[k], unit: unit[k] || 0, n: o[k]?.n || 0, creditos: o[k]?.creditos || 0, hoje: o[k]?.hoje || 0 }));
  const soma = (o, campo) => Object.values(o).reduce((t, x) => t + x[campo], 0);
  ultimas.sort((a, b) => String(b.em).localeCompare(String(a.em)));
  return {
    gasto: linhas(NOMES_GASTO, C.gasto, gasto), economia: linhas(NOMES_ECONOMIA, C.economia, eco),
    totalGasto: soma(gasto, 'creditos'), geracoes: soma(gasto, 'n'), totalEconomia: soma(eco, 'creditos'), feitosLocal: soma(eco, 'n'),
    hoje: { geracoes: soma(gasto, 'hoje'), gasto: soma(gasto, 'hojeCreditos'), local: soma(eco, 'hoje'), economia: soma(eco, 'hojeCreditos') },
    ultimas: ultimas.slice(0, 12), custos: C,
  };
}
// flows que trocam o TECIDO e fazem o fundo infinito numa geração só (entrada de foto + entrada de texto com o prompt do tecido)
const FLOW_FRENTE_TECIDO = ENV.MAGNIFIC_FLOW_ID_FRENTE_TECIDO || 'rgoRxtcFH6';
const FLOW_ENTRADA_FRENTE_TECIDO = ENV.MAGNIFIC_FLOW_ENTRADA_FRENTE_TECIDO || 'list_52';
const FLOW_TEXTO_FRENTE_TECIDO = ENV.MAGNIFIC_FLOW_TEXTO_FRENTE_TECIDO || 'prompt_tecido';
const FLOW_COSTAS_TECIDO = ENV.MAGNIFIC_FLOW_ID_COSTAS_TECIDO || 'TdJHVNR8Ta';   
const FLOW_ENTRADA_COSTAS_TECIDO = ENV.MAGNIFIC_FLOW_ENTRADA_COSTAS_TECIDO || 'list_54';
const FLOW_TEXTO_COSTAS_TECIDO = ENV.MAGNIFIC_FLOW_TEXTO_COSTAS_TECIDO || 'prompt_tecido_2';
const ROTULO_ALVO = { frente45: 'frente 45°', costas45: 'costas 45°', ambiente: 'ambiente' };
const ETAPA_ALVO = { frente45: '3. Fundo infinito', costas45: '3. Fundo infinito', ambiente: '4. Ambiente' };

// ── arquivos JSON com escrita atômica e histórico ──
const jf = (n) => path.join(DATA, n);
function ler(n, padrao) { try { return JSON.parse(fs.readFileSync(jf(n), 'utf8')); } catch { return padrao; } }
function gravar(n, obj) {
  const dest = jf(n), tmp = dest + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(obj, null, 2));
  JSON.parse(fs.readFileSync(tmp, 'utf8'));
  if (fs.existsSync(dest)) fs.copyFileSync(dest, path.join(DATA, 'historico', Date.now() + '_' + n.replace(/[\\/]/g, '_')));
  fs.renameSync(tmp, dest);
}
const produtos = () => ler('produtos.json', []);
const estado = () => ler('estado.json', {});
const dormir = (ms) => new Promise((r) => setTimeout(r, ms));
let filaGravacao = Promise.resolve();   // serializa gravações do estado
const mexerEstado = (fn) => (filaGravacao = filaGravacao.then(() => { const e = estado(); const r = fn(e); gravar('estado.json', e); return r; }));

// ── atividade ao vivo (painel da direita): o sistema e o Claude escrevem aqui ──
const ATIV = jf('atividade.json');
function ativ(patch, log) {
  let a = ler('atividade.json', { estado: 'ocioso', quem: 'sistema', texto: 'Pronto para começar.', etapa: '', produto: '', progresso: null, passos: [] });
  Object.assign(a, patch, { em: new Date().toISOString() });
  if (log) { a.passos.push({ em: a.em, quem: a.quem, texto: log }); a.passos = a.passos.slice(-60); }
  try { fs.writeFileSync(ATIV, JSON.stringify(a, null, 1)); } catch {}
  return a;
}

// ── organização local na estrutura do FTP (Tipo/Modelo/Base/Tecido/Cor). NÃO envia nada ao FTP. ──
const RAIZ_ORG = 'W:\\2026\\Correção Fotos Antigas\\Organizado';
const semAcento = (s) => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const nomePasta = (s) => semAcento(s).replace(/[<>:"/\\|?*]/g, ' ').replace(/\s+/g, ' ').trim().replace(/[. ]+$/, '');
function planoOrganizar(p) {
  const e = estado()[p.id] || {}, id = e.ident || {}, dados = ler(`produtos/${p.id}.json`, null), origem = pastaDoProduto(p);
  if (!dados || !origem) return { erro: 'Baixe o produto antes.' };
  const vars = dados.meta.variacoes || [];
  const base = ['tipo', 'modelo', 'base', 'tecido'].map((k) => nomePasta(id[k]));
  if (base.some((x) => !x)) return { erro: 'Preencha tipo, modelo, base e tecido na etapa 2.' };
  // sem variações no anúncio: uma cor só, informada na etapa 2
  const grupos = vars.length ? vars.map((v) => ({ cor: v.cor, ref: v.ref_sku || p.ref, fotos: v.fotos }))
    : [{ cor: id.cor, ref: p.ref, fotos: dados.meta.fotos }];
  if (grupos.some((g) => !nomePasta(g.cor))) return { erro: 'Preencha a cor na etapa 2.' };
  const pastas = grupos.map((g) => {
    const partes = [...base, nomePasta(g.cor)];
    const pasta = path.join(RAIZ_ORG, ...partes);
    const cont = {}, arquivos = [];
    for (const f of g.fotos) {
      const c = (e.classes || {})[f.arquivo] || {}; const tipo = c.tipo || f.sugestao;
      if (!tipo || tipo === 'ignorar') continue;
      const k = tipo.replace('_', '-') + (tipo === 'fundo_infinito' && c.angulo ? '_' + c.angulo : '');
      cont[k] = (cont[k] || 0) + 1;
      const para = `${g.ref}_${k}_${String(cont[k]).padStart(2, '0')}${path.extname(f.arquivo).toLowerCase()}`;
      arquivos.push({ de: f.arquivo, deCaminho: path.join(origem, f.arquivo), para, existe: fs.existsSync(path.join(pasta, para)) });
    }
    let existentes = []; try { existentes = fs.readdirSync(pasta); } catch {}
    return { cor: g.cor, pasta, relativa: partes.join(' / '), existe: fs.existsSync(pasta), existentes, arquivos };
  });
  return { pastas, relativa: base.join(' / ') };
}

function achar(id) { return produtos().find((p) => p.id === id); }
function pastaDoProduto(p) {
  const base = path.join(RAIZ_SITE, p.aba);
  try { const d = fs.readdirSync(base).find((x) => x.startsWith(p.ref + ' - ')); return d ? path.join(base, d) : null; } catch { return null; }
}
function seguro(base, rel) {
  const alvo = path.resolve(base, rel);
  return alvo.toLowerCase().startsWith(path.resolve(base).toLowerCase() + path.sep) ? alvo : null;
}
const MIME = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' };
const json = (res, c, o) => { res.writeHead(c, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }); res.end(JSON.stringify(o)); };
const corpo = (req) => new Promise((ok, no) => { const b = []; let n = 0; req.on('data', (c) => { n += c.length; if (n > 30e6) { no(new Error('grande')); req.destroy(); } else b.push(c); }); req.on('end', () => { try { ok(JSON.parse(Buffer.concat(b).toString() || '{}')); } catch (e) { no(e); } }); });

// ── baixar um produto (python lê o site e grava em pasta nova) ──
function baixarProduto(p) {
  return new Promise((ok, no) => {
    const py = spawn('python', [path.join(AQUI, 'baixar_produto.py'), '--aba', p.aba, '--linha', String(p.linha), '--json'], { env: { ...process.env, PYTHONIOENCODING: 'utf-8', CORRECAO_RECOLOR_DIR: RECOLOR_DIR }, cwd: AQUI });
    let out = '', err = '';
    py.stdout.on('data', (d) => (out += d)); py.stderr.on('data', (d) => (err += d));
    py.on('close', (c) => { if (c !== 0) return no(new Error(err.slice(-400) || 'falha ao baixar')); try { ok(JSON.parse(out)); } catch { no(new Error('resposta inválida do baixador')); } });
  });
}

// ── Magnific ──
async function magnificRodar(entradas, flowId = FLOW_MELHORIA) {
  if (!MAG_KEY) throw new Error('Sem MAGNIFIC_API_KEY (.env do gerador de imagens).');
  const r = await fetch(`https://api.magnific.com/v1/ai/flows/${flowId}/run`, { method: 'POST', headers: { 'x-magnific-api-key': MAG_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ inputs: entradas }) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) {
    // mostra o motivo que a Magnific devolveu (sem a chave nem as imagens) e registra no painel
    const det = [j.message, j.error, j.detail, j.errors && JSON.stringify(j.errors), j.details && JSON.stringify(j.details)].filter(Boolean).join(' | ') || JSON.stringify(j).slice(0, 400);
    const msg = `Magnific recusou (${r.status}) no flow ${flowId} com as entradas [${Object.keys(entradas).join(', ')}]: ${String(det).slice(0, 500)}`;
    ativ({ estado: 'ocioso', texto: msg }, msg);
    throw new Error(msg);
  }
  const id = j.workflow_run_identifier || j.id || j.run_id || j.runId || j.uuid || j.data?.id || j.run?.id;
  if (!id) throw new Error('Run iniciado, mas sem id na resposta: ' + JSON.stringify(j).slice(0, 200));
  return id;
}
async function magnificStatus(id) {
  let j = {};
  for (let t = 0; t < 3; t++) {
    const r = await fetch(`https://api.magnific.com/v1/ai/flows/runs/${id}`, { headers: { 'x-magnific-api-key': MAG_KEY } });
    j = await r.json().catch(() => ({}));
    if (r.ok) return j.data || j;
    await dormir(800);
  }
  throw new Error('status indisponível');
}
function urlsDoResultado(d) {
  const out = []; const add = (u) => { const s = (u && u.url) || u; if (typeof s === 'string' && s && !out.includes(s)) out.push(s); };
  if (Array.isArray(d.result?.images)) d.result.images.forEach(add);
  if (typeof d.output === 'string') add(d.output); if (Array.isArray(d.output)) d.output.forEach(add);
  if (Array.isArray(d.outputs)) d.outputs.forEach(add); add(d.result_url); add(d.url);
  return out;
}
const rodando = new Map();   // runId -> andamento (só em memória)

async function acompanhar(prodId, runId, alvo, cor) {
  const ini = Date.now();
  try {
    for (;;) {
      await dormir(3000);
      const d = await magnificStatus(runId); const st = String(d.status || '').toLowerCase();
      if (['completed', 'succeeded', 'success'].includes(st)) {
        const urls = urlsDoResultado(d); const p = achar(prodId); const pasta = pastaDoProduto(p);
        const dir = path.join(pasta, '_novas'); fs.mkdirSync(dir, { recursive: true });
        const salvos = [];
        for (const [i, u] of urls.entries()) {
          const b = Buffer.from(await (await fetch(u)).arrayBuffer());
          let n = 1, nome; do { nome = `${cor ? nomePasta(cor).replace(/ /g, '-') + '_' : ''}${alvo}_run${runId.slice(0, 6)}_${i + 1}_v${n++}.png`; } while (fs.existsSync(path.join(dir, nome)));
          fs.writeFileSync(path.join(dir, nome), b, { flag: 'wx' }); salvos.push(nome);
        }
        await mexerEstado((e) => { const x = (e[prodId] ||= {}); x.runs = (x.runs || []).map((r) => r.runId === runId ? { ...r, status: 'pronto', arquivos: salvos } : r); });
        rodando.delete(runId);
        // com outra geração ainda em andamento (ex.: frente e costas ao mesmo tempo) o estado continua "trabalhando"
        ativ(rodando.size ? { texto: `Resultado pronto; ainda gerando ${rodando.size} imagem(ns).` } : { estado: 'aguardando', etapa: ETAPA_ALVO[alvo] || '', texto: 'Resultado pronto. Compare antes e depois e aprove.', progresso: null }, `Flow concluído: ${salvos.length} imagem(ns) salva(s) em _novas`); return;
      }
      if (['failed', 'error'].includes(st)) throw new Error(d.error_message || 'falhou no Magnific');
      rodando.set(runId, { seg: Math.round((Date.now() - ini) / 1000) }); ativ({ progresso: Math.min(95, Math.round((Date.now() - ini) / 1000 / 90 * 100)) });
      if (Date.now() - ini > 8 * 60e3) throw new Error('tempo esgotado');
    }
  } catch (e) {
    rodando.delete(runId); ativ(rodando.size ? { texto: 'Uma geração falhou: ' + String(e.message || e) } : { estado: 'ocioso', texto: 'O flow falhou: ' + String(e.message || e), progresso: null }, 'Flow com erro: ' + String(e.message || e));
    await mexerEstado((x) => { const s = (x[prodId] ||= {}); s.runs = (s.runs || []).map((r) => r.runId === runId ? { ...r, status: 'erro', erro: String(e.message || e) } : r); });
  }
}

// ── troca de cor com a ferramenta de recolor (recolor-estofado): máscara local + banco de cores; sem crédito, nada é sobrescrito ──
const RECOLOR_DIR = [ENV.CORRECAO_RECOLOR_DIR, path.join(AQUI, '..', 'recolor-estofado'), path.join(os.homedir(), 'Downloads', 'd Rossi · Studio_files', 'recolor-estofado')].filter(Boolean).find((d) => fs.existsSync(path.join(d, '.venv', 'Scripts', 'python.exe'))) || path.join(AQUI, '..', 'recolor-estofado');
const RECOLOR_PY = path.join(RECOLOR_DIR, '.venv', 'Scripts', 'python.exe');
let filaRecolor = Promise.resolve();
const chaveFoto = (rel) => String(rel).replace(/[\\/:*?"<>|]+/g, '_');
const caminhosMasc = (prodId, rel) => { const k = `${String(prodId).replace(/[^\w-]/g, '')}__${chaveFoto(rel)}`; return { masc: path.join(DATA, 'mascaras', k + '.png'), prev: path.join(DATA, 'mascaras', k + '_previa.jpg'), k }; };
// guarda a máscara antiga com outro nome antes de trocar (nada se perde)
function guardarMasc(f) { if (fs.existsSync(f)) { fs.mkdirSync(path.join(DATA, 'mascaras', 'antigas'), { recursive: true }); fs.copyFileSync(f, path.join(DATA, 'mascaras', 'antigas', path.basename(f, '.png') + '_' + Date.now() + '.png')); } }
const statusMasc = (prodId, rel, st) => mexerEstado((e) => { const s = (e[prodId] ||= {}); (s.mascaras ||= {})[rel] = { ...(s.mascaras[rel] || {}), ...st, em: new Date().toISOString() }; });
function gerarMascara(prodId, rel) {
  filaRecolor = filaRecolor.then(() => new Promise((fim) => {
    const p = achar(prodId), pasta = pastaDoProduto(p), { masc, prev } = caminhosMasc(prodId, rel);
    fs.mkdirSync(path.dirname(masc), { recursive: true });
    let erro = '', ok = false, buf = '';
    const proc = spawn(RECOLOR_PY, [path.join(AQUI, 'recolor_cores.py'), '--so-mascara', '--foto', path.join(pasta, rel), '--mascara', masc, '--previa', prev], { cwd: RECOLOR_DIR, env: { ...process.env, PYTHONIOENCODING: 'utf-8', CORRECAO_RECOLOR_DIR: RECOLOR_DIR }, windowsHide: true });
    const ler = (l) => { try { const e = JSON.parse(l); if (e.tipo === 'mascara') ok = true; if (e.tipo === 'erro') erro = e.erro; } catch {} };
    proc.stdout.on('data', (d) => { buf += d.toString('utf8'); const ls = buf.split('\n'); buf = ls.pop(); ls.forEach(ler); });
    proc.stderr.on('data', (d) => { erro = (erro + d.toString('utf8')).slice(-300); });
    proc.on('error', async (e) => { await statusMasc(prodId, rel, { status: 'erro', erro: 'não abri o Python do recolor: ' + e.message }); fim(); });
    proc.on('close', async () => { if (buf.trim()) ler(buf); await statusMasc(prodId, rel, ok && fs.existsSync(masc) ? { status: 'pronta', erro: '' } : { status: 'erro', erro: erro || 'a máscara não foi gerada' }); fim(); });
  }));
}
// máscara pela Magnific: roda o flow, baixa o resultado e grava como PNG binário em data/mascaras (a anterior, se houver, fica em mascaras/antigas)
const PY_CONVERTER_MASCARA = "import sys, json\nfrom PIL import Image, ImageOps\nm = Image.open(sys.argv[1]).convert('L')\nf = ImageOps.exif_transpose(Image.open(sys.argv[3]))\nra, rb = m.size[0] / m.size[1], f.size[0] / f.size[1]\nif abs(ra - rb) / rb > 0.02:\n    print(json.dumps({'erro': 'a máscara veio com proporção diferente da foto (%dx%d x %dx%d)' % (m.size + f.size)})); sys.exit(0)\nb = m.point(lambda v: 255 if v > 127 else 0)\nb.save(sys.argv[2])\ncob = b.histogram()[255] / (b.size[0] * b.size[1])\nprint(json.dumps({'ok': True, 'w': b.size[0], 'h': b.size[1], 'ocupa': round(cob, 3)}))";
async function mascaraMagnific(prodId, rel) {
  const p = achar(prodId), pasta = pastaDoProduto(p), { masc } = caminhosMasc(prodId, rel);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'corr_mascmag_'));
  const falha = (msg) => { ativ({ estado: 'ocioso', texto: 'Máscara da Magnific falhou: ' + msg, progresso: null }, 'Máscara (Magnific) com erro: ' + msg); return statusMasc(prodId, rel, { status: 'erro', erro: msg }); };
  try {
    const arq = path.join(pasta, rel); const buf = fs.readFileSync(arq);
    const dataUrl = `data:${MIME[path.extname(arq).toLowerCase()] || 'image/png'};base64,${buf.toString('base64')}`;
    const runId = await magnificRodar({ [FLOW_ENTRADA_MASCARA]: [dataUrl] }, FLOW_MASCARA);
    const cred = ler('creditos.json', { runs: 0, creditos: 0 }); cred.runs++; cred.creditos += custoFlow('mascara'); gravar('creditos.json', cred);
    { const ant = (estado()[prodId] || {}).mascaras?.[rel] || {}; await statusMasc(prodId, rel, { geracoes: (ant.geracoes || (ant.origem === 'magnific' ? 1 : 0)) + 1 }); }
    ativ({ estado: 'trabalhando', quem: 'sistema', etapa: '6. Cores', produto: p.nome, texto: 'Magnific gerando a máscara...', progresso: null }, `Máscara (Magnific) iniciada, run ${runId.slice(0, 8)}, ~${custoFlow('mascara')} créditos`);
    const ini = Date.now(); let url = null;
    for (;;) {
      await dormir(3000);
      const d = await magnificStatus(runId); const st = String(d.status || '').toLowerCase();
      if (['completed', 'succeeded', 'success'].includes(st)) { url = urlsDoResultado(d)[0]; break; }
      if (['failed', 'error'].includes(st)) throw new Error(d.error_message || 'o flow da máscara falhou');
      if (Date.now() - ini > 8 * 60e3) throw new Error('tempo esgotado');
    }
    if (!url) throw new Error('o flow terminou sem imagem');
    const bruto = path.join(tmp, 'bruto'), pronto = path.join(tmp, 'mascara.png');
    fs.writeFileSync(bruto, Buffer.from(await (await fetch(url)).arrayBuffer()));
    // PNG binário (tecido branco); confere se a proporção é a da foto, senão a máscara não encaixa
    const r = await new Promise((ok) => {
      const c = spawn(RECOLOR_PY, ['-c', PY_CONVERTER_MASCARA, bruto, pronto, arq], { env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, windowsHide: true });
      let o = '', e = ''; c.stdout.on('data', (d) => (o += d)); c.stderr.on('data', (d) => (e += d));
      c.on('close', () => { try { ok(JSON.parse(o.trim().split('\n').pop())); } catch { ok({ erro: e.slice(-200) || 'não consegui converter a máscara' }); } });
      c.on('error', (er) => ok({ erro: er.message }));
    });
    if (!r.ok) throw new Error(r.erro);
    if (!(r.ocupa > 0.01)) throw new Error('a máscara veio vazia');
    guardarMasc(masc); fs.mkdirSync(path.dirname(masc), { recursive: true }); fs.copyFileSync(pronto, masc);
    await statusMasc(prodId, rel, { status: 'pronta', erro: '', editada: false, origem: 'magnific', tamanho: `${r.w}x${r.h}` });
    ativ({ estado: 'aguardando', texto: 'Máscara da Magnific pronta. Confira e aprove.', progresso: null }, `Máscara (Magnific) pronta ${r.w}x${r.h}`);
  } catch (e) { await falha(String(e.message || e)); }
  finally { try { fs.rmSync(tmp, { recursive: true, force: true }); } catch {} }
}
function rodarRecolor(prodId, trabalho) {   // trabalho: {foto(rel), alvo, tecido, base, cores:[{cor, banco, runId}]}
  filaRecolor = filaRecolor.then(() => new Promise((fim) => {
    const p = achar(prodId), pasta = pastaDoProduto(p), dirN = path.join(pasta, '_novas');
    const foto = path.join(pasta, trabalho.foto), { masc, prev } = caminhosMasc(prodId, trabalho.foto);
    fs.mkdirSync(path.dirname(masc), { recursive: true });
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'corr_recolor_'));
    const falha = async (msg) => { await mexerEstado((e) => { const s = (e[prodId] ||= {}); s.runs = (s.runs || []).map((r) => trabalho.cores.some((c) => c.runId === r.runId) && r.status === 'rodando' ? { ...r, status: 'erro', erro: msg } : r); }); };
    const args = [path.join(AQUI, 'recolor_cores.py'), '--foto', foto, '--mascara', masc, '--previa', prev, '--tecido', trabalho.tecido, '--base', trabalho.base, '--cores', trabalho.cores.map((c) => c.banco).join(','), '--saida', tmp];
    const proc = spawn(RECOLOR_PY, args, { cwd: RECOLOR_DIR, env: { ...process.env, PYTHONIOENCODING: 'utf-8', CORRECAO_RECOLOR_DIR: RECOLOR_DIR }, windowsHide: true });
    let buf = '', erro = '', ok = 0;
    const tratar = async (l) => {
      let e; try { e = JSON.parse(l); } catch { return; }
      if (e.tipo === 'cor_ok') {
        const alvos = trabalho.cores.filter((c) => c.banco === e.cor && !c.feito); const c = alvos[0]; if (!c) return; c.feito = true;
        fs.mkdirSync(dirN, { recursive: true });
        let n = 1, nome; do { nome = `${nomePasta(c.cor).replace(/ /g, '-')}_${trabalho.alvo}_recolor_${c.runId.slice(0, 6)}_v${n++}.jpg`; } while (fs.existsSync(path.join(dirN, nome)));
        fs.copyFileSync(path.join(tmp, e.arquivo), path.join(dirN, nome), fs.constants.COPYFILE_EXCL); ok++;
        await mexerEstado((x) => { const s = (x[prodId] ||= {}); s.runs = (s.runs || []).map((r) => r.runId === c.runId ? { ...r, status: 'pronto', arquivos: [nome], checagens: e.checagens || [], de: e.de ?? null } : r); });
      } else if (e.tipo === 'cor_erro') {
        const c = trabalho.cores.find((x) => x.banco === e.cor && !x.feito); if (c) { c.feito = true; await mexerEstado((x) => { const s = (x[prodId] ||= {}); s.runs = (s.runs || []).map((r) => r.runId === c.runId ? { ...r, status: 'erro', erro: e.erro } : r); }); }
      } else if (e.tipo === 'erro') erro = e.erro;
    };
    let cadeia = Promise.resolve();
    proc.stdout.on('data', (d) => { buf += d.toString('utf8'); const ls = buf.split('\n'); buf = ls.pop(); for (const l of ls) cadeia = cadeia.then(() => tratar(l)); });
    proc.stderr.on('data', (d) => { erro = (erro + d.toString('utf8')).slice(-400); });
    proc.on('error', async (e) => { await falha('não consegui abrir o Python do recolor: ' + e.message); fim(); });
    proc.on('close', async () => { await cadeia; if (buf.trim()) await tratar(buf); await falha(erro ? 'recolor: ' + erro : 'a troca de cor terminou sem resultado'); try { fs.rmSync(tmp, { recursive: true, force: true }); } catch {} fim(); });
  }));
}

// ── kit (2/3/4/6/8) de uma foto de fundo infinito, com a lógica do gerador de kits; local, sem crédito, só adiciona arquivos em _novas ──
let filaKit = Promise.resolve();
function rodarKit(prodId, trabalho) {   // trabalho: {foto(rel), cor, kits:[{n, runId}]}
  filaKit = filaKit.then(() => new Promise((fim) => {
    const p = achar(prodId), pasta = pastaDoProduto(p), dirN = path.join(pasta, '_novas');
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'corr_kit_'));
    const marcar = (filtro, st) => mexerEstado((x) => { const s = (x[prodId] ||= {}); s.runs = (s.runs || []).map((r) => filtro(r) ? { ...r, ...st } : r); });
    const falha = (msg) => marcar((r) => trabalho.kits.some((k) => k.runId === r.runId) && r.status === 'rodando', { status: 'erro', erro: msg });
    const stem = trabalho.stem || path.basename(trabalho.foto, path.extname(trabalho.foto)).replace(/[^\w-]+/g, '-').slice(0, 40);
    const proc = spawn(RECOLOR_PY, [path.join(AQUI, 'kit_foto.py'), ...(trabalho.args ? [...trabalho.args, '--saida', tmp] : ['--foto', path.join(pasta, trabalho.foto), '--saida', tmp, '--kits', trabalho.kits.map((k) => k.n).join(',')])], { cwd: AQUI, env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, windowsHide: true });
    let buf = '', erro = '';
    const tratar = async (l) => {
      let e; try { e = JSON.parse(l); } catch { return; }
      const k = trabalho.kits.find((x) => x.n === e.n);
      if (e.tipo === 'kit_ok' && k) {
        fs.mkdirSync(dirN, { recursive: true });
        let v = 1, nome; do { nome = `${trabalho.cor ? nomePasta(trabalho.cor).replace(/ /g, '-') + '_' : ''}kit${k.n}_${stem}_${k.runId.slice(0, 6)}_v${v++}.jpg`; } while (fs.existsSync(path.join(dirN, nome)));
        fs.copyFileSync(path.join(tmp, e.arquivo), path.join(dirN, nome), fs.constants.COPYFILE_EXCL);
        k.feito = true; await marcar((r) => r.runId === k.runId, { status: 'pronto', arquivos: [nome] });
      } else if (e.tipo === 'kit_erro' && k) { k.feito = true; await marcar((r) => r.runId === k.runId, { status: 'erro', erro: e.erro }); }
      else if (e.tipo === 'erro') erro = e.erro;
    };
    let cadeia = Promise.resolve();
    proc.stdout.on('data', (d) => { buf += d.toString('utf8'); const ls = buf.split('\n'); buf = ls.pop(); for (const l of ls) cadeia = cadeia.then(() => tratar(l)); });
    proc.stderr.on('data', (d) => { erro = (erro + d.toString('utf8')).slice(-400); });
    proc.on('error', async (e) => { await falha('não consegui abrir o Python do gerador de kits: ' + e.message); fim(); });
    proc.on('close', async () => { await cadeia; if (buf.trim()) await tratar(buf); await falha(erro ? 'kit: ' + erro : 'o kit terminou sem resultado'); try { fs.rmSync(tmp, { recursive: true, force: true }); } catch {} fim(); });
  }));
}

// ── baixar todos os produtos em segundo plano (só adiciona pastas novas em W:\_site; nada é apagado nem sobrescrito) ──
const lote = { ativo: false, total: 0, feitos: 0, erros: [], atual: '', parar: false };
async function rodarLote(lista) {
  Object.assign(lote, { ativo: true, total: lista.length, feitos: 0, erros: [], atual: '', parar: false });
  ativ({ estado: 'trabalhando', quem: 'sistema', etapa: '1. Fotos', texto: `Baixando ${lista.length} produtos em segundo plano...`, progresso: 0 }, `Download em lote iniciado: ${lista.length} produtos`);
  let i = 0;
  const trabalhador = async () => {
    while (!lote.parar) {
      const p = lista[i++]; if (!p) return;
      lote.atual = p.nome;
      try { if (!pastaDoProduto(p)) { const r = await baixarProduto(p); gravar(`produtos/${p.id}.json`, r); } }
      catch (e) { lote.erros.push({ id: p.id, ref: p.ref, erro: String(e.message || e).slice(0, 160) }); }
      lote.feitos++;
      ativ({ progresso: Math.round(lote.feitos / lote.total * 100), produto: p.nome, texto: `Baixando produtos: ${lote.feitos} de ${lote.total}` }, lote.feitos % 10 === 0 ? `Download em lote: ${lote.feitos}/${lote.total}` : undefined);
    }
  };
  await Promise.all([trabalhador(), trabalhador()]);
  lote.ativo = false;
  ativ({ estado: 'aguardando', quem: 'sistema', texto: lote.parar ? `Download parado em ${lote.feitos} de ${lote.total}.` : `Download concluído: ${lote.feitos - lote.erros.length} baixados, ${lote.erros.length} com erro.`, progresso: null }, lote.parar ? 'Download em lote parado' : `Download em lote concluído (${lote.erros.length} erros)`);
}

// ── rotas ──
const srv = http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x'); const rota = decodeURIComponent(u.pathname);
  try {
    if (req.method === 'GET' && rota === '/api/produtos') {
      const e = estado();
      const reusos = new Map(); try { const c = ctxReuso(), f = construirFontes(c); for (const p of c.produtos) { const r = calcularReuso(c, p, f).status; if (r !== 'nenhum') reusos.set(p.id, r); } } catch {}
      return json(res, 200, produtos().map((p) => ({ ...p, baixado: !!pastaDoProduto(p), etapas: e[p.id]?.etapas || {}, marcas: e[p.id]?.marcas || [], ident: e[p.id]?.ident || null, titulo: ler(`produtos/${p.id}.json`, null)?.meta?.titulo_site || null, reuso: reusos.get(p.id) || '', cores: (ler(`produtos/${p.id}.json`, null)?.meta?.variacoes || []).map((v) => v.cor) })));
    }
    if (req.method === 'GET' && rota === '/api/versao') { let m = 0; try { m = fs.statSync(jf('estado.json')).mtimeMs; } catch {} return json(res, 200, { v: m }); }
    if (req.method === 'GET' && rota === '/api/prompts-tecido') { const o = ler('prompts_tecido.json', {}); delete o._nota; return json(res, 200, o); }
    if (req.method === 'GET' && rota === '/api/banco') {   // banco de cores da ferramenta de troca de cor (só leitura)
      const cand = [ENV.RECOLOR_DIR, 'C:\\Users\\USER\\Downloads\\d Rossi · Studio_files\\recolor-estofado'].filter(Boolean);
      const dir = cand.find((d) => fs.existsSync(path.join(d, 'banco', 'banco_cores.json'))) || cand[cand.length - 1];
      try { const b = JSON.parse(fs.readFileSync(path.join(dir, 'banco', 'banco_cores.json'), 'utf8'));
        return json(res, 200, { ok: true, tecidos: Object.fromEntries(Object.entries(b.tecidos).map(([t, v]) => [t, Object.keys(v.cores || {})])) }); }
      catch (e) { return json(res, 200, { ok: false, erro: 'Banco de cores não encontrado: ' + e.message, tecidos: {} }); }
    }
    if (req.method === 'GET' && rota === '/api/uso') return json(res, 200, calcularUso());
    if (req.method === 'GET' && rota === '/api/uso/historico') return json(res, 200, historicoUso());
    if (req.method === 'POST' && rota === '/api/custos') {   // valores usados no controle de uso (editáveis pela tela)
      const b = await corpo(req), atual = custos(), novo = { gasto: { ...atual.gasto }, economia: { ...atual.economia } };
      for (const grupo of ['gasto', 'economia']) for (const k of Object.keys(CUSTOS_PADRAO[grupo])) { const v = Number(b?.[grupo]?.[k]); if (b?.[grupo]?.[k] !== undefined && Number.isFinite(v) && v >= 0 && v <= 10000) novo[grupo][k] = Math.round(v * 100) / 100; }
      gravar('custos.json', novo); return json(res, 200, { ok: true, custos: novo });
    }
    if (req.method === 'GET' && rota === '/api/creditos') {   // painel lateral: mesma contagem do controle de uso
      const u = calcularUso();
      return json(res, 200, { custoPorExecucao: u.custos.gasto.frente45, execucoes: u.geracoes, creditos: u.totalGasto, ultimas: u.ultimas.slice(0, 8).map((r) => ({ produto: r.produto, ref: r.ref, alvo: r.tipo.replace('_tecido', ''), status: r.status, custo: r.creditos, em: r.em })) });
    }
    if (false && req.method === 'GET' && rota === '/api/creditos') {   // contagem local (estimativa): cada execução iniciada conta o custo configurado
      const e = estado(), lista = [];
      for (const p of produtos()) for (const r of (e[p.id]?.runs || [])) lista.push({ produto: p.nome, ref: p.ref, alvo: r.alvo, status: r.status, custo: r.custo ?? CUSTO, em: r.em });
      lista.sort((a, b) => String(b.em).localeCompare(String(a.em)));
      return json(res, 200, { custoPorExecucao: CUSTO, execucoes: lista.length, creditos: lista.reduce((s, r) => s + r.custo, 0), ultimas: lista.slice(0, 8) });
    }
    if (req.method === 'GET' && rota === '/api/atividade') return json(res, 200, ler('atividade.json', { estado: 'ocioso', texto: 'Pronto para começar.', passos: [] }));
    if (req.method === 'POST' && rota === '/api/atividade') {
      const b = await corpo(req); const p = {};
      for (const k of ['estado', 'quem', 'texto', 'etapa', 'produto', 'progresso']) if (b[k] !== undefined) p[k] = b[k];
      return json(res, 200, ativ(p, b.log));
    }
    if (req.method === 'GET' && rota === '/api/estrutura') {   // só leitura do disco local
      const andar = (dir, prof) => {
        let itens = []; try { itens = fs.readdirSync(dir, { withFileTypes: true }); } catch { return null; }
        return { arquivos: itens.filter((i) => i.isFile()).map((i) => i.name), filhos: prof >= 6 ? {} : Object.fromEntries(itens.filter((i) => i.isDirectory()).map((i) => [i.name, andar(path.join(dir, i.name), prof + 1)])) };
      };
      const e = estado();
      return json(res, 200, { raiz: RAIZ_ORG, disco: andar(RAIZ_ORG, 0), produtos: produtos().map((p) => ({ id: p.id, aba: p.aba, ref: p.ref, kit: p.kit, titulo: ler(`produtos/${p.id}.json`, null)?.meta?.titulo_site || p.nome, ident: e[p.id]?.ident || null, cores: (ler(`produtos/${p.id}.json`, null)?.meta?.variacoes || []).map((v) => ({ cor: v.cor, ref: v.ref_sku })), etapas: e[p.id]?.etapas || {} })) });
    }
    if (req.method === 'GET' && rota === '/api/lote') return json(res, 200, { ...lote, faltam: produtos().filter((p) => !pastaDoProduto(p)).length });
    if (req.method === 'POST' && rota === '/api/lote/baixar') {
      const b = await corpo(req); if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      if (lote.ativo) return json(res, 400, { erro: 'Já está baixando.' });
      const lista = produtos().filter((p) => !pastaDoProduto(p)); if (!lista.length) return json(res, 400, { erro: 'Todos já estão baixados.' });
      rodarLote(lista); return json(res, 200, { ok: true, total: lista.length });
    }
    if (req.method === 'POST' && rota === '/api/lote/parar') { lote.parar = true; return json(res, 200, { ok: true }); }
    let m;
    if (req.method === 'GET' && (m = rota.match(/^\/api\/produto\/([^/]+)$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      let reusoSync = null; try { reusoSync = await sincronizarReuso(p); } catch (e) { console.error('sincronizarReuso', e.message); }
      const cache = ler(`produtos/${p.id}.json`, null);
      const novas = (() => { const pa = pastaDoProduto(p); try { return pa ? fs.readdirSync(path.join(pa, '_novas')) : []; } catch { return []; } })();
      const runs = (estado()[p.id]?.runs || []).map((r) => ({ ...r, andamento: rodando.get(r.runId) || null }));
      const extras = (() => { const pa = pastaDoProduto(p); try { return pa ? fs.readdirSync(path.join(pa, '_final')) : []; } catch { return []; } })();
      return json(res, 200, { reusoSync, produto: p, baixado: !!pastaDoProduto(p), dados: cache, estado: { ...(estado()[p.id] || {}), runs }, novas, extras, mascarasArq: (() => { try { return fs.readdirSync(path.join(DATA, 'mascaras')).filter((f) => f.startsWith(p.id + '__') && f.endsWith('.png')).map((f) => f.slice(p.id.length + 2, -4)); } catch { return []; } })(), reuso: (() => { try { const c = ctxReuso(); return calcularReuso(c, p, construirFontes(c)); } catch (e) { return { status: 'nenhum', erro: String(e.message || e), copiar: [], faltam: [], fontes: [] }; } })(), custo: custoFlow('frente45', false), custoAmbiente: custoFlow('ambiente', false), custoMascara: custoFlow('mascara', false), custos: custos().gasto, flow: !!MAG_KEY });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/baixar$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      ativ({ estado: 'trabalhando', quem: 'sistema', etapa: '1. Fotos', produto: p.nome, texto: 'Lendo o anúncio e baixando as fotos...' }, `Baixando anúncio ref. ${p.ref}`);
      try { const r = await baixarProduto(p); gravar(`produtos/${p.id}.json`, r);
        ativ({ estado: 'aguardando', etapa: '1. Fotos', texto: `${r.meta.fotos.length} fotos baixadas. Confira os tipos e aprove.` }, `${r.meta.fotos.length} fotos e descrição salvas`);
        return json(res, 200, { ok: true }); }
      catch (e) { ativ({ estado: 'ocioso', texto: 'Falha ao baixar: ' + e.message }, 'Erro ao baixar: ' + e.message); throw e; }
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/estado$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req);
      await mexerEstado((e) => {
        const s = (e[p.id] ||= {});
        if (typeof b.corBase === 'string') s.corBase = b.corBase;
        // foto enviada: "tirar" só esconde da lista (o arquivo continua em _enviadas)
        if (b.enviadaOculta && typeof b.enviadaOculta.arquivo === 'string') { const x = (s.enviadas || []).find((y) => y.arquivo === b.enviadaOculta.arquivo); if (x) x.oculta = b.enviadaOculta.oculta !== false; }
        // marcas/pendências do produto (ex.: "falta foto de costas"); lista inteira substitui a anterior
        if (Array.isArray(b.marcas)) s.marcas = [...new Set(b.marcas.map((t) => String(t).trim().slice(0, 80)).filter(Boolean))].slice(0, 10);
        // descartar um resultado = só esconde da lista (os arquivos ficam em _novas); restaurar desfaz
        if (b.descartar && typeof b.descartar.runId === 'string') {
          const r = (s.runs || []).find((x) => x.runId === b.descartar.runId);
          if (r) {
            r.descartado = b.descartar.restaurar ? false : true;
            if (r.descartado) for (const k of Object.keys(s.escolhas || {})) if ((r.arquivos || []).includes(s.escolhas[k])) delete s.escolhas[k];
          }
        }
        // produção final: lista ordenada das imagens que serão usadas (só referências; nada é copiado nem apagado)
        if (b.final && Array.isArray(b.final.itens)) {
          const pasta = pastaDoProduto(p), tipos = ['frente45', 'costas45', 'kit', 'lado', 'ambiente', 'detalhe', 'croqui', 'modelo', 'outro'], vistos = new Set();
          const removidos = Array.isArray(b.final.removidos) ? [...new Set(b.final.removidos.map((x) => String(x).slice(0, 200)))].slice(-400) : (s.final?.removidos || []);
          const dispensadas = Array.isArray(b.final.dispensadas) ? [...new Set(b.final.dispensadas.map((x) => String(x).slice(0, 200)))].slice(-600) : (s.final?.dispensadas || []);   // fotos antigas do site que o usuário disse que não valem mais
          s.final = { removidos, dispensadas, itens: b.final.itens.slice(0, 200).map((i) => ({ rel: String(i.rel || ''), tipo: tipos.includes(i.tipo) ? i.tipo : 'outro', cor: String(i.cor || '').slice(0, 80) }))
            .filter((i) => { const a = pasta && seguro(pasta, i.rel); if (!a || !fs.existsSync(a) || vistos.has(i.rel)) return false; vistos.add(i.rel); return true; }) };
        }
        for (const k of ['classes', 'ident', 'etapas', 'escolhas', 'detalhes', 'croqui', 'coresOrigem']) if (b[k] !== undefined) s[k] = { ...(s[k] || {}), ...b[k] };
        if (b.recado) ativ({ estado: 'aguardando', quem: 'sistema', texto: 'Você deixou um recado. O Claude vai ler.' }, 'Recado do usuário: ' + String(b.recado).slice(0, 80));
        if (b.recado) (s.recados ||= []).push({ em: new Date().toISOString(), de: 'usuario', texto: String(b.recado).slice(0, 2000) });
        s.atualizado = new Date().toISOString();
      });
      if (b.final) sincronizarDependentes(p.id).catch(() => {});   // quem reaproveitou fotos deste anúncio acompanha a mudança
      return json(res, 200, { ok: true });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/flow$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p);
      if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      const arq = seguro(pasta, String(b.foto || '')); if (!arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto inválida' });
      const alvo = b.alvo === 'costas' ? 'costas45' : b.alvo === 'ambiente' ? 'ambiente' : 'frente45';
      const buf = fs.readFileSync(arq); const mime = MIME[path.extname(arq).toLowerCase()] || 'image/jpeg';
      if (alvo === 'costas45' && !FLOW_COSTAS) return json(res, 400, { erro: 'Flow de costas não configurado. Crie MAGNIFIC_FLOW_ID_COSTAS (e, se o nome da entrada for outro, MAGNIFIC_FLOW_ENTRADA_COSTAS) no .env do gerador de imagens.' });
      let [flowId, entrada, custo] = alvo === 'costas45' ? [FLOW_COSTAS, FLOW_ENTRADA_COSTAS, CUSTO] : alvo === 'ambiente' ? [FLOW_AMBIENTE, FLOW_ENTRADA_AMBIENTE, CUSTO_AMBIENTE] : [FLOW_MELHORIA, FLOW_ENTRADA, CUSTO];
      // troca de tecido: só frente/costas; texto vazio = flow antigo (mantém o tecido da foto)
      const tecidoTexto = alvo !== 'ambiente' && typeof b.tecido_texto === 'string' ? b.tecido_texto.trim().slice(0, 6000) : '';
      let textoEntrada = null;
      if (tecidoTexto) {
        if (alvo === 'costas45') {
          if (!FLOW_COSTAS_TECIDO) return json(res, 400, { erro: 'Ainda não há flow de costas com troca de tecido. Crie-o e informe MAGNIFIC_FLOW_ID_COSTAS_TECIDO, ou gere as costas sem trocar o tecido.' });
          [flowId, entrada, textoEntrada] = [FLOW_COSTAS_TECIDO, FLOW_ENTRADA_COSTAS_TECIDO, FLOW_TEXTO_COSTAS_TECIDO];
        } else [flowId, entrada, textoEntrada] = [FLOW_FRENTE_TECIDO, FLOW_ENTRADA_FRENTE_TECIDO, FLOW_TEXTO_FRENTE_TECIDO];
      }
      custo = custoFlow(alvo, !!tecidoTexto);
      const dir = path.dirname(String(b.foto)); const cor = typeof b.cor === 'string' ? b.cor : (dir === '.' ? '' : dir);
      const dataUrl = `data:${mime};base64,${buf.toString('base64')}`; const entradas = { [entrada]: alvo === 'ambiente' ? dataUrl : [dataUrl] }; if (textoEntrada) entradas[textoEntrada] = tecidoTexto;
      const runId = await magnificRodar(entradas, flowId);
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); (s.runs ||= []).push({ runId, foto: b.foto, cor, alvo, em: new Date().toISOString(), status: 'rodando', custo, ...(tecidoTexto ? { tecido: String(b.tecido_nome || 'tecido trocado').slice(0, 80) } : {}) }); });
      const cred = ler('creditos.json', { runs: 0, creditos: 0 }); cred.runs++; cred.creditos += custo; gravar('creditos.json', cred);
      ativ({ estado: 'trabalhando', quem: 'sistema', etapa: ETAPA_ALVO[alvo], produto: p.nome, texto: `Flow da Magnific gerando ${ROTULO_ALVO[alvo]}...`, progresso: null }, `Flow iniciado (${alvo}), run ${runId.slice(0, 8)}, ~${custo} créditos`);
      acompanhar(p.id, runId, alvo, cor);
      return json(res, 200, { ok: true, runId });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/reaproveitar$/))) {   // copia as imagens prontas de outros anúncios para a produção final deste (só adiciona arquivos novos)
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      const pasta = pastaDoProduto(p); if (!pasta) return json(res, 400, { erro: 'produto não baixado' });
      const c = ctxReuso(), r = calcularReuso(c, p, construirFontes(c));
      const { novos, mapa, puladas } = copiarReuso(p, pasta, r.copiar);
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); const itens = [...(s.final?.itens || [])]; for (const n of novos) if (!itens.some((i) => i.rel === n.rel)) itens.push(n);
        s.final = { ...(s.final || {}), removidos: s.final?.removidos || [], itens: itens.slice(0, 200) }; s.reaproveitados = { ...(s.reaproveitados || {}), ...mapa }; });
      ativ({ estado: 'aguardando', quem: 'sistema', produto: p.nome, texto: `${novos.length} imagem(ns) prontas de outros anúncios foram para a produção final.` }, `Reaproveitado: ${p.ref} (${novos.length} imagens copiadas, ${puladas} puladas)`);
      return json(res, 200, { ok: true, copiadas: novos.length, puladas, faltam: r.faltam });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/recolor$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p);
      if (!fs.existsSync(RECOLOR_PY)) return json(res, 400, { erro: 'Não achei o Python da ferramenta de recolor (recolor-estofado/.venv).' });
      const arq = seguro(pasta, String(b.foto || '')); if (!arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto inválida' });
      const alvo = ['frente45', 'costas45', 'ambiente'].includes(b.alvo) ? b.alvo : null; if (!alvo) return json(res, 400, { erro: 'alvo inválido' });
      if (((estado()[p.id] || {}).mascaras || {})[String(b.foto)]?.status !== 'aprovada') return json(res, 400, { erro: 'Aprove a máscara desta foto antes de trocar a cor.' });
      const tecido = String(b.tecido || '').slice(0, 40), base = String(b.base || 'SEM').toUpperCase();
      if (!tecido || !['CHAMPANHE', 'DOURADO', 'PRETO', 'SEM'].includes(base)) return json(res, 400, { erro: 'tecido ou base inválidos' });
      const cores = (Array.isArray(b.cores) ? b.cores : []).slice(0, 12).map((c) => ({ cor: String(c.cor || '').slice(0, 60), banco: String(c.banco || '').slice(0, 40) })).filter((c) => c.cor && c.banco);
      if (!cores.length) return json(res, 400, { erro: 'nenhuma cor' });
      const agora = new Date().toISOString();
      cores.forEach((c, i) => { c.runId = 'rc' + Date.now().toString(36) + i + Math.random().toString(36).slice(2, 5); });
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); for (const c of cores) (s.runs ||= []).push({ runId: c.runId, foto: b.foto, cor: c.cor, alvo, em: agora, status: 'rodando', custo: 0, tecido: 'recolor · ' + c.banco }); });
      rodarRecolor(p.id, { foto: String(b.foto), alvo, tecido, base, cores });
      return json(res, 200, { ok: true, runs: cores.map((c) => c.runId) });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/kit-misto$/))) {   // kit com produtos diferentes (ex.: 1 namoradeira + 2 poltronas), a partir das fotos prontas de outros anúncios
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p); if (!pasta) return json(res, 400, { erro: 'produto não baixado' });
      if (!fs.existsSync(RECOLOR_PY)) return json(res, 400, { erro: 'Não achei o Python da ferramenta de recolor (recolor-estofado/.venv).' });
      const c = ctxReuso(), r = calcularReuso(c, p, construirFontes(c));
      if (!r.alvo.misto) return json(res, 400, { erro: 'Este anúncio não é um kit de produtos diferentes.' });
      const cor = String(b.cor || ''); const total = r.alvo.comp.reduce((t, x) => t + x.qtd, 0);
      if (![2, 3, 4, 6, 8].includes(total)) return json(res, 400, { erro: `O kit tem ${total} peças e não há layout para isso (use 2, 3, 4, 6 ou 8).` });
      // uma foto de frente por componente, na cor pedida (as fotos vêm da produção final dos outros anúncios, nunca do cliente)
      const fotoDe = (tipo) => { const it = r.copiar.find((x) => x.slot === 'frente45' && x.comp === tipo && x.cor === cor); const src = it && achar(it.srcId), pa = src && pastaDoProduto(src), arq = pa && it && seguro(pa, it.srcRel); return arq && fs.existsSync(arq) ? arq : null; };
      const faltando = r.alvo.comp.filter((x) => !fotoDe(x.tipo)).map((x) => x.rotulo);
      if (faltando.length) return json(res, 400, { erro: `Falta a foto de frente 45° de ${faltando.join(' e ')} na cor ${cor || '(única)'}.` });
      // ordem das células: no layout de 3, o tipo com mais peças vai nas duas de cima e o outro na célula larga de baixo; nos demais, na ordem do título
      const ordem = [...r.alvo.comp]; if (total === 3) ordem.sort((x, y) => y.qtd - x.qtd);
      const fotos = ordem.flatMap((x) => Array.from({ length: x.qtd }, () => fotoDe(x.tipo)));
      // altura real (cm) de cada componente, lida da descrição ("Dimensões da Poltrona: ... Altura total: 82 cm"): mantém a proporção entre os produtos no kit
      const desc = String(ler(`produtos/${p.id}.json`, null)?.descricao || '').replace(/\uFFFD/g, '').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
      const medida = (tipo, campo) => { const nome = { sofa: 'namoradeira|sofa', poltrona: 'poltrona', puff: 'puff|banqueta' }[tipo]; const m = nome && desc.match(new RegExp(String.raw`Dimens\w*\s+d\w*\s+(?:sof\w*\s+)?(?:${nome})[^\n]*\n[\s\S]{0,260}?${campo} total:\s*(\d{2,3})`, 'i')); return m ? Number(m[1]) : 0; };
      const dimDe = (tipo) => [medida(tipo, 'Altura'), medida(tipo, 'Largura'), medida(tipo, 'Profundidade')];
      const dims = ordem.flatMap((x) => Array.from({ length: x.qtd }, () => dimDe(x.tipo)));
      const runId = 'kt' + Date.now().toString(36) + 'm' + Math.random().toString(36).slice(2, 5);
      const descricao = r.alvo.comp.map((x) => x.rotulo).join(' + ');
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); (s.runs ||= []).push({ runId, foto: descricao, cor, alvo: 'kit', kit: 'misto', em: new Date().toISOString(), status: 'rodando', custo: 0 }); });
      rodarKit(p.id, { stem: 'misto-' + total, foto: '', cor, kits: [{ n: 'misto', runId }], args: ['--misto', '--layout', String(total), ...fotos.flatMap((f) => ['--foto', f]), ...(dims.every((d) => d[0] > 0) ? dims.flatMap((d) => ['--dim', d.join(',')]) : [])] });
      return json(res, 200, { ok: true, runs: [runId] });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/kit$/))) {   // gera kits 2/3/4/6/8 de uma foto de fundo infinito (local, sem crédito)
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p); if (!pasta) return json(res, 400, { erro: 'produto não baixado' });
      if (!fs.existsSync(RECOLOR_PY)) return json(res, 400, { erro: 'Não achei o Python da ferramenta de recolor (recolor-estofado/.venv).' });
      if (!fs.existsSync(path.join(AQUI, '..', 'kit4-fundo-infinito', 'gerar_kits_cli.py')) && !ENV.CORRECAO_KIT4_DIR) return json(res, 400, { erro: 'Não achei o gerador de kits (kit4-fundo-infinito).' });
      const arq = seguro(pasta, String(b.foto || '')); if (!arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto inválida' });
      const kits = [...new Set((Array.isArray(b.kits) ? b.kits : []).map(Number))].filter((n) => [2, 3, 4, 6, 8].includes(n)).sort((x, y) => x - y);
      if (!kits.length) return json(res, 400, { erro: 'Escolha ao menos um tamanho de kit (2, 3, 4, 6 ou 8).' });
      const cor = typeof b.cor === 'string' ? b.cor : ''; const agora = new Date().toISOString();
      const lista = kits.map((n, i) => ({ n, runId: 'kt' + Date.now().toString(36) + i + Math.random().toString(36).slice(2, 5) }));
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); for (const k of lista) (s.runs ||= []).push({ runId: k.runId, foto: b.foto, cor, alvo: 'kit', kit: k.n, em: agora, status: 'rodando', custo: 0 }); });
      rodarKit(p.id, { foto: String(b.foto), cor, kits: lista });
      return json(res, 200, { ok: true, runs: lista.map((k) => k.runId) });
    }
    if (req.method === 'GET' && (m = rota.match(/^\/api\/produto\/([^/]+)\/mascara$/))) {
      const f = caminhosMasc(m[1], String(u.searchParams.get('foto') || '')).masc;
      if (!fs.existsSync(f)) return json(res, 404, { erro: 'sem máscara' });
      res.writeHead(200, { 'Content-Type': 'image/png', 'Cache-Control': 'no-store' }); return res.end(fs.readFileSync(f));
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/mascara\/magnific$/))) {   // máscara pela Magnific (gasta créditos; exige confirmação)
      const p = achar(m[1]); const pasta = p && pastaDoProduto(p); if (!pasta) return json(res, 404, { erro: 'produto não baixado' });
      const b = await corpo(req); if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      const arq = seguro(pasta, String(b.foto || '')); if (!arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto inválida' });
      if (!MAG_KEY) return json(res, 400, { erro: 'Sem MAGNIFIC_API_KEY (.env do gerador de imagens).' });
      if (!fs.existsSync(RECOLOR_PY)) return json(res, 400, { erro: 'Não achei o Python da ferramenta de recolor (recolor-estofado/.venv).' });
      if (((estado()[p.id] || {}).mascaras || {})[String(b.foto)]?.status === 'gerando') return json(res, 400, { erro: 'Já está gerando a máscara desta foto.' });
      const { masc } = caminhosMasc(p.id, b.foto);
      if (fs.existsSync(masc) && b.refazer !== true) return json(res, 400, { erro: 'já existe máscara; use refazer' });
      await statusMasc(p.id, String(b.foto), { status: 'gerando', erro: '' }); mascaraMagnific(p.id, String(b.foto));
      return json(res, 200, { ok: true });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/mascara\/(gerar|aprovar)$/))) {
      const p = achar(m[1]); const pasta = p && pastaDoProduto(p); if (!pasta) return json(res, 404, { erro: 'produto não baixado' });
      const b = await corpo(req); const arq = seguro(pasta, String(b.foto || '')); if (!arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto inválida' });
      if (!fs.existsSync(RECOLOR_PY)) return json(res, 400, { erro: 'Não achei o Python da ferramenta de recolor (recolor-estofado/.venv).' });
      const { masc } = caminhosMasc(p.id, b.foto);
      if (m[2] === 'gerar') {
        if (fs.existsSync(masc)) { if (b.refazer !== true) return json(res, 400, { erro: 'já existe máscara; use refazer' }); guardarMasc(masc); fs.unlinkSync(masc); }
        await statusMasc(p.id, String(b.foto), { status: 'gerando', erro: '' }); gerarMascara(p.id, String(b.foto)); return json(res, 200, { ok: true });
      }
      if (!fs.existsSync(masc)) return json(res, 400, { erro: 'não há máscara para aprovar' });
      await statusMasc(p.id, String(b.foto), { status: b.aprovar === false ? 'pronta' : 'aprovada' }); return json(res, 200, { ok: true });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/mascara\/salvar$/))) {   // máscara editada no navegador (PNG, branco = tecido)
      const p = achar(m[1]); const pasta = p && pastaDoProduto(p); if (!pasta) return json(res, 404, { erro: 'produto não baixado' });
      const rel = String(u.searchParams.get('foto') || ''); const arq = seguro(pasta, rel); if (!arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto inválida' });
      const partes = []; let n = 0; for await (const c of req) { n += c.length; if (n > 40e6) return json(res, 400, { erro: 'Arquivo maior que 40 MB.' }); partes.push(c); }
      const dados = Buffer.concat(partes); if (dados.slice(1, 4).toString() !== 'PNG') return json(res, 400, { erro: 'Envie um PNG.' });
      const { masc } = caminhosMasc(p.id, rel); fs.mkdirSync(path.dirname(masc), { recursive: true }); guardarMasc(masc); fs.writeFileSync(masc, dados);
      await statusMasc(p.id, rel, { status: 'pronta', erro: '', editada: true }); return json(res, 200, { ok: true });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/organizar$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pl = planoOrganizar(p);
      if (pl.erro) return json(res, 400, { erro: pl.erro });
      if (b.confirmo !== true) return json(res, 200, { plano: pl });   // sem confirmação só mostra o plano
      const feitos = [], pulados = [];
      for (const g of pl.pastas) {
        if (!g.arquivos.some((x) => !x.existe)) { pulados.push(...g.arquivos.map((x) => x.para)); continue; }
        fs.mkdirSync(g.pasta, { recursive: true });
        for (const x of g.arquivos) {
          if (x.existe) { pulados.push(x.para); continue; }
          fs.copyFileSync(x.deCaminho, path.join(g.pasta, x.para), fs.constants.COPYFILE_EXCL);
          feitos.push(x.para);
        }
      }
      ativ({ estado: 'aguardando', quem: 'sistema', texto: `${feitos.length} arquivo(s) copiado(s) para a pasta organizada.` }, `Organizado: ${pl.relativa} (${pl.pastas.length} cores, ${feitos.length} copiados, ${pulados.length} já existiam)`);
      return json(res, 200, { ok: true, feitos, pulados });
    }
    // abre uma pasta (ou mostra um arquivo) no Explorer do Windows. O caminho é sempre montado aqui; o cliente só escolhe "onde".
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/abrir$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p);
      let alvo = null, arquivo = false;
      if (b.onde === 'foto') { const a = pasta && seguro(pasta, String(b.foto || '')); if (a && fs.existsSync(a)) { alvo = a; arquivo = true; } }
      else if (b.onde === 'produto') alvo = pasta;
      else if (b.onde === 'novas') alvo = pasta && path.join(pasta, '_novas');
      else if (b.onde === 'organizado') {
        const id = (estado()[p.id] || {}).ident || {}; const partes = ['tipo', 'modelo', 'base', 'tecido'].map((k) => nomePasta(id[k]));
        const cand = partes.every(Boolean) ? path.join(RAIZ_ORG, ...partes) : null;
        alvo = [cand, RAIZ_ORG].find((x) => x && fs.existsSync(x)) || null;
      }
      if (!alvo || !fs.existsSync(alvo)) return json(res, 400, { erro: b.onde === 'novas' ? 'Ainda não há fotos novas (a pasta _novas só existe depois do primeiro flow).' : b.onde === 'organizado' ? 'A pasta organizada ainda não existe. Use "Organizar" na etapa 2.' : 'Pasta não encontrada.' });
      const args = arquivo ? [`/select,"${alvo}"`] : [`"${alvo}"`];
      spawn('explorer.exe', args, { detached: true, stdio: 'ignore', windowsVerbatimArguments: true }).unref();
      return json(res, 200, { ok: true });
    }
    // foto enviada do computador (ex.: foto antiga já melhorada) para <produto>\_enviadas; nome novo, nunca sobrescreve; fica registrada no estado para aparecer nas etapas
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/foto\/upload$/))) {
      const p = achar(m[1]); const pasta = p && pastaDoProduto(p); if (!pasta) return json(res, 404, { erro: 'produto não baixado' });
      const ext = path.extname(String(u.searchParams.get('nome') || '')).toLowerCase(); if (!['.jpg', '.jpeg', '.png', '.webp'].includes(ext)) return json(res, 400, { erro: 'Use JPG, PNG ou WEBP.' });
      const partes = []; let n = 0; for await (const c of req) { n += c.length; if (n > 40e6) return json(res, 400, { erro: 'Arquivo maior que 40 MB.' }); partes.push(c); }
      const dir = path.join(pasta, '_enviadas'); fs.mkdirSync(dir, { recursive: true });
      const base = nomePasta(path.basename(String(u.searchParams.get('nome')), ext)).replace(/ /g, '-').slice(0, 60) || 'foto'; let k = 1, nome;
      do { nome = `${base}${k > 1 ? '_' + k : ''}${ext}`; k++; } while (fs.existsSync(path.join(dir, nome)));
      fs.writeFileSync(path.join(dir, nome), Buffer.concat(partes), { flag: 'wx' });
      const rel = '_enviadas/' + nome, cor = String(u.searchParams.get('cor') || '').slice(0, 80);
      await mexerEstado((e) => { const st = (e[p.id] ||= {}); (st.enviadas ||= []).push({ arquivo: rel, cor, em: new Date().toISOString() }); });
      ativ({ quem: 'sistema', produto: p.nome }, `Foto enviada do computador: ${nome}`);
      return json(res, 200, { ok: true, rel });
    }
    // envio de uma imagem do computador (ex.: detalhe feito no D'Rossi Studio) para <produto>\_final; nome novo, nunca sobrescreve
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/final\/upload$/))) {
      const p = achar(m[1]); const pasta = p && pastaDoProduto(p); if (!pasta) return json(res, 404, { erro: 'produto não baixado' });
      const ext = path.extname(String(u.searchParams.get('nome') || '')).toLowerCase(); if (!['.jpg', '.jpeg', '.png', '.webp'].includes(ext)) return json(res, 400, { erro: 'Use JPG, PNG ou WEBP.' });
      const partes = []; let n = 0; for await (const c of req) { n += c.length; if (n > 40e6) return json(res, 400, { erro: 'Arquivo maior que 40 MB.' }); partes.push(c); }
      const dir = path.join(pasta, '_final'); fs.mkdirSync(dir, { recursive: true });
      const base = nomePasta(path.basename(String(u.searchParams.get('nome')), ext)).replace(/ /g, '-').slice(0, 60) || 'imagem'; let k = 1, nome;
      do { nome = `${base}${k > 1 ? '_' + k : ''}${ext}`; k++; } while (fs.existsSync(path.join(dir, nome)));
      fs.writeFileSync(path.join(dir, nome), Buffer.concat(partes), { flag: 'wx' });
      ativ({ quem: 'sistema', produto: p.nome }, `Imagem enviada para a produção final: ${nome}`);
      return json(res, 200, { ok: true, rel: '_final/' + nome });
    }
    // .zip só de leitura: monta em arquivo temporário (fora da pasta do produto), entrega e apaga o temporário
    if (req.method === 'GET' && (m = rota.match(/^\/api\/produto\/([^/]+)\/zip$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const pasta = pastaDoProduto(p); const pedido = u.searchParams.get('escopo'); const esc_ = ['novas', 'final'].includes(pedido) ? pedido : 'produto';
      const itensFinal = esc_ === 'final' ? ((estado()[p.id] || {}).final || {}).itens || [] : [];
      const origem = pasta && (esc_ === 'novas' ? path.join(pasta, '_novas') : pasta);
      if (esc_ === 'final' ? !itensFinal.length : (!origem || !fs.existsSync(origem) || !fs.readdirSync(origem).length)) return json(res, 400, { erro: esc_ === 'final' ? 'A produção final ainda está vazia.' : esc_ === 'novas' ? 'Ainda não há fotos novas.' : 'Nada para baixar.' });
      const tmp = path.join(os.tmpdir(), `drossi_${p.ref}_${esc_}_${Date.now()}.zip`);
      // o tar do Windows não abre pastas com caracteres corrompidos no nome: copio (só leitura da origem) para uma pasta temporária de nome limpo
      const stage = fs.mkdtempSync(path.join(os.tmpdir(), 'drossi_stage_'));
      const copiar = (de, para) => { fs.mkdirSync(para, { recursive: true }); for (const d of fs.readdirSync(de, { withFileTypes: true })) { const a = path.join(de, d.name), b2 = path.join(para, d.name); if (d.isDirectory()) copiar(a, b2); else if (d.isFile()) fs.copyFileSync(a, b2); } };
      if (esc_ === 'final') itensFinal.forEach((i, k) => { const a = seguro(pasta, i.rel); if (a && fs.existsSync(a)) fs.copyFileSync(a, path.join(stage, `${String(k + 1).padStart(2, '0')}_${i.tipo}${i.cor ? '_' + nomePasta(i.cor).replace(/ /g, '-') : ''}${path.extname(a).toLowerCase()}`)); });
      else copiar(origem, stage);
      const ok = await new Promise((r) => { const t = spawn(path.join(process.env.SystemRoot || 'C:/Windows', 'System32', 'tar.exe'), ['-a', '-c', '-f', tmp, '-C', stage, '.'], { stdio: 'ignore' }); t.on('error', () => r(false)); t.on('close', (c) => r(c === 0)); });
      fs.rmSync(stage, { recursive: true, force: true });
      if (!ok || !fs.existsSync(tmp)) return json(res, 500, { erro: 'Não consegui montar o .zip.' });
      const nome = `${p.ref}_${esc_ === 'novas' ? 'fotos_novas' : esc_ === 'final' ? 'producao_final' : 'pasta_completa'}.zip`;
      res.writeHead(200, { 'Content-Type': 'application/zip', 'Content-Length': fs.statSync(tmp).size, 'Content-Disposition': `attachment; filename="${nome}"`, 'Cache-Control': 'no-store' });
      const rs = fs.createReadStream(tmp); rs.pipe(res); const limpa = () => fs.unlink(tmp, () => {}); rs.on('close', limpa); res.on('close', limpa);
      return;
    }
    if (req.method === 'GET' && (m = rota.match(/^\/img\/([^/]+)\/(.+)$/))) {
      const p = achar(m[1]); const pasta = p && pastaDoProduto(p); const arq = pasta && seguro(pasta, m[2]);
      if (!arq || !fs.existsSync(arq)) { res.writeHead(404); return res.end(); }
      const h = { 'Content-Type': MIME[path.extname(arq).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'max-age=300' };
      if (u.searchParams.get('baixar')) h['Content-Disposition'] = `attachment; filename*=UTF-8''${encodeURIComponent(p.ref + '_' + m[2].replace(/[\\/]/g, '_'))}`;
      res.writeHead(200, h);
      return fs.createReadStream(arq).pipe(res);
    }
    // D'Rossi Studio embutido (mesma origem, para o postMessage funcionar) + os 3 arquivos que ele pede na pasta acima
    {
      const KIT = path.resolve(AQUI, '..'), STUDIO = path.join(KIT, 'drossi-studio');
      const raiz = { '/theme.js': 'theme.js', '/kit-menu.js': 'kit-menu.js', '/favicon.ico': 'favicon.ico' }[rota];
      const f2 = raiz ? path.join(KIT, raiz) : rota === '/studio' || rota.startsWith('/studio/') ? seguro(STUDIO, rota.slice(8) || 'index.html') : null;
      if (f2 && req.method === 'GET') {
        if (fs.existsSync(f2) && fs.statSync(f2).isFile()) { res.writeHead(200, { 'Content-Type': MIME[path.extname(f2).toLowerCase()] || (f2.endsWith('.ico') ? 'image/x-icon' : 'application/octet-stream'), 'Cache-Control': 'no-store' }); return fs.createReadStream(f2).pipe(res); }
        res.writeHead(404); return res.end('não encontrado');
      }
    }
    // estáticos
    const f = seguro(PUB, rota === '/' ? 'index.html' : rota.slice(1));
    if (f && fs.existsSync(f) && fs.statSync(f).isFile()) { res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' }); return fs.createReadStream(f).pipe(res); }
    res.writeHead(404); res.end('não encontrado');
  } catch (e) { json(res, 500, { erro: String(e.message || e) }); }
});
// trabalhos locais (troca de cor, kits e máscara) morrem junto com o servidor; sem isto ficariam "rodando" para sempre e travariam os botões
mexerEstado((e) => {
  for (const s of Object.values(e)) {
    for (const r of s.runs || []) if (r.status === 'rodando' && !(r.custo > 0) && (String(r.tecido || '').startsWith('recolor') || r.alvo === 'kit')) { r.status = 'erro'; r.erro = 'Interrompido: o servidor foi reiniciado durante a troca. Gere de novo.'; }
    for (const m of Object.values(s.mascaras || {})) if (m.status === 'gerando') { m.status = 'erro'; m.erro = 'Interrompido: o servidor foi reiniciado. Gere a máscara de novo.'; }
  }
}).catch(() => {});
srv.listen(PORTA, () => console.log(`Correção de Fotos Antigas em http://localhost:${PORTA}  (flow ${MAG_KEY ? 'configurado' : 'SEM chave'})`));
