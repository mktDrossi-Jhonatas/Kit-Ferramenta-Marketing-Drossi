// Correção de Fotos Antigas — site de aprovação (sem dependências, só Node).
// Regras: nunca apaga nem sobrescreve arquivo; fotos originais só são lidas;
// resultados novos entram em <pasta do produto>/_novas com nome novo.
import http from 'http';
import fs from 'fs';
import path from 'path';
import os from 'os';
import { spawn } from 'child_process';
import { fileURLToPath } from 'url';
import { construirFontes, calcularReuso, mestresParaTrocaBase, baseOutraCor, tecidoOutro, tituloUtil, identificar, mesmaBaseCod } from './reuso.js';
import { criarTeste } from './teste.js';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const PORTA = Number(process.env.PORT) || 3700;
const DATA = path.join(AQUI, 'data');
const PUB = path.join(AQUI, 'public');
const RAIZ_SITE = 'W:\\2026\\Dmov\\Correções de Fotos';
for (const d of ['', 'produtos', 'historico']) fs.mkdirSync(path.join(DATA, d), { recursive: true });

// ── chave e flow (lidos do .env do gerador de imagens; nunca enviados ao navegador) ──
function lerEnv(p) {
  const o = {};
  try { for (const l of fs.readFileSync(p, 'utf8').split(/\r?\n/)) { const m = l.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/); if (m) o[m[1]] = m[2].replace(/^["']|["']$/g, ''); } } catch {}
  return o;
}
const ENV = { ...lerEnv(path.join(AQUI, '..', 'gerador-imagens-ia', '.env')), ...lerEnv(path.join(AQUI, '.env')), ...process.env };
const MAG_KEY = ENV.MAGNIFIC_API_KEY || '';
const BRILHO_CORANO_CLARAS = Number(ENV.CORRECAO_BRILHO_CORANO_CLARAS ?? 2.5);   // ganho do reflexo do Corano nas cores claras (0 desliga)
// Gemini (plano grátis): escreve os textos da etapa Detalhes. Chave só no .env do site; nunca vai ao navegador
const GEMINI_KEY = ENV.GEMINI_API_KEY || '';
const BOOT = Date.now();   // identifica esta execução do servidor: uma geração marcada "gerando" por outra execução foi interrompida (reinício)
const GEMINI_MODEL = ENV.GEMINI_MODEL || 'gemini-flash-latest';   // alias que acompanha o flash atual (modelos numerados saem do ar para contas novas)
const GEMINI_RESERVA = (ENV.GEMINI_MODEL_RESERVA || 'gemini-3.8-flash,gemini-3.5-flash,gemini-3.1-flash-lite').split(',').map((x) => x.trim()).filter(Boolean);
const SISTEMA_DETALHES = `Você escreve os textos curtos que vão em uma foto de detalhe de um móvel (poltrona, sofá, cadeira) da loja D'Rossi, montada em um editor. Responda SEMPRE em português do Brasil, em texto simples (sem markdown, sem asteriscos, sem # e sem blocos de código), SOMENTE neste formato:\n\nDETALHES PARA A FOTO (D'Rossi Studio)\n1. Categoria: Valor | descrição curta\n2. Categoria: Valor | descrição curta\n...\n\nRegras do formato:\n- Se o usuário pediu detalhes específicos, escreva UMA linha para cada pedido, na mesma ordem, e nada além disso. Se não pediu, escreva as 4 linhas com os destaques mais fortes do produto.\n- Categoria: use estes nomes quando se aplicarem, porque o Studio posiciona o texto pelo nome: Tecido (ou Revestimento) para o tecido do encosto, Estofamento (ou Estofado) para o assento, Base para as pernas ou a base. Outros nomes possíveis: Costura, Estrutura, Braço, Encosto.\n- Valor: o dado em poucas palavras (por exemplo \"Suede\", \"Espuma D-23\", \"Pés palito\").\n- Descrição curta: no máximo 6 palavras, seca e concreta, sem adjetivos de enfeite (nada de \"aconchegante\", \"elegante\", \"impecável\"). Use algarismos e unidades quando houver dado (\"100%\", \"120 kg\", \"D-23\").\n- REGRA DA BASE: na linha da Base o Valor é só o TIPO da base (\"Pés palito\", \"Base metálica\", \"Base giratória\"), NUNCA a cor (nada de \"castanho\", \"preto\", \"cinza\").\n- Use somente o que está na descrição do anúncio e na identificação; nunca invente material, medida, espuma, peso ou garantia. Se o pedido não tiver dado na descrição, escreva uma descrição neutra que não afirme nada novo.\n- Não escreva conferência, títulos, pontos nem explicações. Só se houver um problema real que mude o texto (descrição de outro produto, informação contraditória), acrescente no fim UMA linha começando com \"OBS:\" de no máximo 20 palavras.`;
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
// flow do ambiente COM AGENTE (Haiku 4.5 escreve o prompt a partir de um meta-prompt; Nano Banana 2.1 gera em 2K): entradas `foto` (lista) e `meta_prompt` (texto).
// O meta-prompt vem do banco data/prompts_ambiente_meta.json, com {PECAS} e {TECIDO} preenchidos pelo anúncio. CORRECAO_FLOW_ID_AMBIENTE_META='' desliga e volta ao flow antigo.
const FLOW_AMBIENTE_META = ENV.CORRECAO_FLOW_ID_AMBIENTE_META !== undefined ? ENV.CORRECAO_FLOW_ID_AMBIENTE_META : 'p8MVehwnQz';
const ENTRADA_AMB_FOTO = ENV.CORRECAO_FLOW_ENTRADA_AMBIENTE_META_FOTO || 'foto', ENTRADA_AMB_META = ENV.CORRECAO_FLOW_ENTRADA_AMBIENTE_META_TEXTO || 'meta_prompt';
// flow da Magnific que devolve a máscara binária do tecido (o mesmo do gerador de imagens: tc_mascara, entrada list_1); custo = estimativa configurável
const FLOW_MASCARA = ENV.CORRECAO_FLOW_ID_MASCARA || ENV.MAGNIFIC_FLOW_ID_TC_MASCARA || 'LwUmswO4tg';
const FLOW_ENTRADA_MASCARA = ENV.CORRECAO_FLOW_ENTRADA_MASCARA || 'list_1';
const CUSTO_MASCARA = Number(ENV.CREDIT_COST_MASCARA) || CUSTO;
// "Gerador mascara 2k" (Magnific): devolve a máscara em 2K (entrada list_10); 65 créditos por execução (visto no botão Generate do flow)
const FLOW_MASCARA_2K = ENV.CORRECAO_FLOW_ID_MASCARA_2K || 'u5f4QLDr2A';
const FLOW_ENTRADA_MASCARA_2K = ENV.CORRECAO_FLOW_ENTRADA_MASCARA_2K || 'list_10';
// flow de TROCA DE BASE (assistente + gerador): recebe a foto real (mestre) e a imagem com a base desejada (ref_base), as duas como lista
const FLOW_ABERTO = ENV.CORRECAO_FLOW_ID_ABERTO || 'LwxdswO4tg';   // flow "aberto": recebe 1 imagem + 1 prompt (Nano Banana 2.1), serve de API do gerador para qualquer receita
const FLOW_ABERTO_IMG = 'imagem', FLOW_ABERTO_PROMPT = 'prompt';
const FLOW_TROCA_BASE = ENV.CORRECAO_FLOW_ID_TROCA_BASE || 'JNKvOq4iH3';
const ENTRADA_TB_MESTRE = ENV.CORRECAO_FLOW_ENTRADA_TB_MESTRE || 'mestre_2';   // só reserva: os nomes certos são lidos do próprio flow (abaixo)
const ENTRADA_TB_REF = ENV.CORRECAO_FLOW_ENTRADA_TB_REF || 'ref_base_2';
// Quando o flow é refeito na Magnific os nomes das entradas mudam (mestre -> mestre_2, ref_base -> ref_base_2...). Em vez de quebrar, o app lê os nomes atuais do flow (só leitura, sem créditos) e guarda por 2 min.
const _entradasTB = { ate: 0, v: null };
async function entradasTrocaBase() {
  if (_entradasTB.v && _entradasTB.ate > Date.now()) return _entradasTB.v;
  let v = { mestre: ENTRADA_TB_MESTRE, ref: ENTRADA_TB_REF }, ok = false;
  try {
    const r = await fetch(`https://api.magnific.com/v1/ai/flows/${FLOW_TROCA_BASE}`, { headers: { 'x-magnific-api-key': MAG_KEY } });
    const ins = ((await r.json().catch(() => ({})))?.data?.inputs) || [];
    const acha = (re) => ins.find((i) => re.test(String(i.api_key || '').toLowerCase()) || re.test(String(i.label || '').toLowerCase().replace(/\s+/g, '_')));
    const m = acha(/^mestre/), f = acha(/^ref_?base/);
    if (m && f) { v = { mestre: m.api_key, ref: f.api_key }; ok = true; }
  } catch {}
  _entradasTB.v = v; _entradasTB.ate = Date.now() + (ok ? 120000 : 15000);
  return v;
}
// ── controle de uso: quanto cada flow gasta (créditos aproximados, vistos no botão Generate da Magnific) e quanto o trabalho local "economiza" ──
// data/custos.json guarda os valores editáveis pela tela; o que não estiver lá usa o padrão abaixo
const NOMES_GASTO = { frente45: 'Frente 45° (fundo infinito)', costas45: 'Costas 45° (fundo infinito)', frente45_tecido: 'Frente 45° com troca de tecido', costas45_tecido: 'Costas 45° com troca de tecido', ambiente: 'Ambiente', mascara: 'Máscara (Magnific)', mascara_2k: 'Máscara 2K (Magnific)', troca_base: 'Troca de base (fundo infinito)', flow_aberto: 'Flow aberto (imagem + prompt)', ambiente_meta: 'Ambiente (agente + meta-prompt, 2K)' };
const NOMES_ECONOMIA = { detalhe: 'Detalhes (D\'Rossi Studio)', troca_frente45: 'Troca de cor · frente 45°', troca_costas45: 'Troca de cor · costas 45°', troca_ambiente: 'Troca de cor · ambiente', troca_cor_base: 'Troca de cor da base', kit: 'Kits', reaproveitada: 'Reaproveitadas de outro anúncio' };
const CUSTOS_PADRAO = {
  gasto: { frente45: 50, costas45: 50, frente45_tecido: 50, costas45_tecido: 50, ambiente: 103, mascara: 50, mascara_2k: 65, troca_base: 88, flow_aberto: 50, ambiente_meta: 138 },
  economia: { detalhe: 50, troca_frente45: 50, troca_costas45: 50, troca_ambiente: 87, troca_cor_base: 50, kit: 0, reaproveitada: 0 },
};
function custos() { const f = ler('custos.json', {}); return { gasto: { ...CUSTOS_PADRAO.gasto, ...(f.gasto || {}) }, economia: { ...CUSTOS_PADRAO.economia, ...(f.economia || {}) } }; }
const chaveGasto = (alvo, tecido, fluxo) => (fluxo === 'flow_aberto' ? 'flow_aberto' : fluxo === 'ambiente_meta' ? 'ambiente_meta' : fluxo === 'troca_base' || alvo === 'troca_base' ? 'troca_base' : alvo === 'ambiente' ? 'ambiente' : alvo === 'mascara' ? 'mascara' : alvo === 'mascara_2k' ? 'mascara_2k' : (alvo === 'costas45' ? 'costas45' : 'frente45') + (tecido ? '_tecido' : ''));
const custoFlow = (alvo, tecido) => custos().gasto[chaveGasto(alvo, tecido)];
// troca de base: vale o custo gravado na própria execução (o preço mudou com o tempo); mudar o valor na tela só vale dali em diante
const custoRun = (C, k, r) => ((k === 'troca_base' || k === 'ambiente' || k === 'flow_aberto' || k === 'ambiente_meta') && Number(r.custo) > 0 ? Number(r.custo) : (C.gasto[k] || 0));
// chave de um detalhe: a cor (ou, sem cor, o nome do arquivo sem o sufixo _2, _3...), para a arte refeita contar uma vez só
const normCor = (c) => String(c || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[\s_-]+/g, ' ').trim();   // "Marrom Rato" = "Marrom rato" = "marrom-rato"
const kDet = (rel, cor) => String(cor || String(rel).replace(/^_final\/detalhe_/, '').replace(/(_\d+)?\.\w+$/, '')).toLowerCase().replace(/[\s_-]+/g, '_');
// histórico linha a linha (gerações na Magnific e trabalho local), do mais novo para o mais antigo
function historicoUso() {
  const C = custos(), e = estado(), gastos = [], salvos = [];
  for (const p of produtos()) {
    const s = e[p.id]; if (!s) continue;
    const base = { id: p.id, ref: p.ref, produto: tituloDe(p) };
    const jaTroca = new Set(), jaKit = new Set();   // a economia conta UMA vez por entrega (cor + ângulo / cor + kit); refazer a mesma troca não soma de novo
    for (const r of s.runs || []) {
      if (r.alvo === 'kit') { const kk = normCor(r.cor) + '|' + (r.kit || ''); if (r.status === 'pronto' && !jaKit.has(kk)) { jaKit.add(kk); salvos.push({ ...base, em: r.em, tipo: 'kit', nome: NOMES_ECONOMIA.kit + ' ' + (r.kit || ''), cor: r.cor || '', creditos: C.economia.kit || 0 }); } continue; }
      if (String(r.tecido || '').startsWith('recolor')) { const tk = normCor(r.cor) + '|' + r.alvo; if (r.status === 'pronto' && !r.descartado && !jaTroca.has(tk)) { jaTroca.add(tk); const k = 'troca_' + r.alvo; salvos.push({ ...base, em: r.em, tipo: k, nome: NOMES_ECONOMIA[k] || k, cor: r.cor || '', creditos: C.economia[k] || 0 }); } continue; }
      if (r.status === 'erro') continue;   // erro de geração não cobra crédito
      const k = chaveGasto(r.alvo, r.tecido, r.fluxo); gastos.push({ ...base, em: r.em, tipo: k, nome: NOMES_GASTO[k] || k, cor: r.cor || '', creditos: custoRun(C, k, r), status: r.status });
    }
    for (const [rel, m] of Object.entries(s.mascaras || {})) {
      const n = m.geracoes || (m.origem === 'magnific' ? 1 : 0);
      if (n) gastos.push({ ...base, em: m.em, tipo: 'mascara', nome: NOMES_GASTO.mascara, cor: '', creditos: (C.gasto.mascara || 0) * n, vezes: n, status: m.status });
      if (m.geracoes2k) gastos.push({ ...base, em: m.em, tipo: 'mascara_2k', nome: NOMES_GASTO.mascara_2k, cor: '', creditos: (C.gasto.mascara_2k || 0) * m.geracoes2k, vezes: m.geracoes2k, status: m.status });
    }
    // troca de cor da base (fotos de outro anúncio com a base recolorida + botão "Igualar cor da base"): cada imagem criada conta como uma troca local
    for (const x of (s.baseCor || []).filter((y) => !y.substituida)) salvos.push({ ...base, em: x.em, tipo: 'troca_cor_base', nome: NOMES_ECONOMIA.troca_cor_base, cor: x.cor || '', creditos: C.economia.troca_cor_base || 0 });
    for (const r of s.runs || []) for (const ig of Object.values(r.igualadas || {})) salvos.push({ ...base, em: ig.em || r.em, tipo: 'troca_cor_base', nome: NOMES_ECONOMIA.troca_cor_base, cor: r.cor || '', creditos: C.economia.troca_cor_base || 0 });
    // detalhes: a data vem do arquivo gravado em _final (a lista não guarda a hora)
    const pasta = pastaDoProduto(p), cores = {}, rels = new Set();
    { const cp = new Set(Object.values(s.reaproveitados || {})), vistos = new Set();   // fotos copiadas de outro anúncio que estão na produção final
      for (const i of s.final?.itens || []) { if (!cp.has(i.rel) || i.tipo === 'detalhe' || vistos.has(i.rel)) continue; vistos.add(i.rel); const em = mtimeCache(p, i.rel);
        salvos.push({ ...base, em, tipo: 'reaproveitada', nome: NOMES_ECONOMIA.reaproveitada, cor: i.cor || '', creditos: C.economia.reaproveitada || 0 }); } }
    const comps = {};
    for (const i of s.final?.itens || []) if (i.tipo === 'detalhe') { rels.add(i.rel); cores[i.rel] = i.cor || ''; comps[i.rel] = i.comp || ''; }
    for (const [tp, pd] of Object.entries(s.detalhes?.pecas || {})) for (const [cor, v] of Object.entries(pd.porCor || {})) { rels.add(v); cores[v] = cores[v] || cor; comps[v] = comps[v] || tp; }
    for (const r of s.final?.removidos || []) if (String(r).startsWith('_final/detalhe')) rels.add(r);
    for (const [cor, v] of Object.entries(s.detalhes?.porCor || {})) { rels.add(v); cores[v] = cores[v] || cor; }
    const jaDet = new Set();   // detalhe: uma economia por cor, mesmo que a arte tenha sido refeita (_2, _3...)
    for (const rel of rels) {
      const dk = (comps[rel] ? comps[rel] + '|' : '') + kDet(rel, cores[rel]); if (jaDet.has(dk)) continue; jaDet.add(dk);
      let em = ''; try { if (pasta) em = fs.statSync(path.join(pasta, rel)).mtime.toISOString(); } catch {}
      salvos.push({ ...base, em, tipo: 'detalhe', nome: NOMES_ECONOMIA.detalhe, cor: cores[rel] || '', creditos: C.economia.detalhe || 0 });
    }
  }
  const ord = (a, b) => String(b.em).localeCompare(String(a.em));
  return { gastos: gastos.sort(ord).slice(0, 1000), salvos: salvos.sort(ord).slice(0, 1000) };
}
// soma tudo o que está guardado: gerações na Magnific (gasto) e trabalho local que, sem a ferramenta, seria outra geração (economia)
// ── reaproveitamento: imagens prontas (produção final) de outros anúncios do mesmo produto; só calcula, copiar exige clique ──
// meta-prompt do ambiente com os dados FIXOS do anúncio (quantas peças, de que tipo, tecido): a contagem deixa de depender de o agente contar pela imagem
// tom do tecido (claro / médio / escuro) pela claridade L medida no banco de cores do recolor (mediana das bases); sem o banco, cai no nome da cor
function tomDoTecido(tec, cor) {
  const BANCO = { boucle: 'Boucle', suede: 'Suede', sintetico: 'Corano', corino: 'Corino', linho: 'Linho', veludo: 'Napoli' };
  let L = null;
  try {
    const b = JSON.parse(fs.readFileSync(path.join(RECOLOR_DIR, 'banco', 'banco_cores.json'), 'utf8')), t = (b.tecidos || {})[BANCO[tec]];
    const k = t && Object.keys(t.cores || {}).find((x) => normCor(x) === normCor(cor));
    const ls = k ? Object.values(t.cores[k].bases || {}).map((x) => x.perfil && x.perfil.lab && x.perfil.lab[0]).filter((x) => typeof x === 'number').sort((a, c) => a - c) : [];
    if (ls.length) L = ls[Math.floor(ls.length / 2)];
  } catch {}
  if (L === null) { const n = normCor(cor); L = /bege|branco|off white|creme|rosa|rose|cinza claro/.test(n) ? 78 : /preto|grafite|marrom|azul marinho|verde|terra|whisky|cinza chumbo/.test(n) ? 28 : n ? 52 : null; }
  if (L === null) return { nivel: 'medio', txt: 'médio (não medido)', L };
  const nivel = L >= 65 ? 'claro' : L >= 40 ? 'medio' : 'escuro';
  return { nivel, L, txt: `${nivel === 'medio' ? 'médio' : nivel}${cor ? ` (${cor})` : ''}` };
}
// A contagem vale para a FOTO de origem: foto de kit (montada pelo app, nome com "kit" ou marcada como kit na produção final) = todas as peças do anúncio;
// foto de uma peça só (frente 45°, enviada avulsa) = 1 peça. A tela mostra o que foi decidido e o texto pode ser editado.
// dados do anúncio que os dois motores do ambiente usam: peças da FOTO de origem (kit = todas; avulsa = 1), tecido, base, cor-base
function dadosAmbiente(p, foto) {
  let I = null; try { I = identificar(ctxReuso(), p); } catch {}
  let comp = I && I.comp && I.comp.length ? I.comp : [{ tipo: 'poltrona', qtd: 1 }];
  const f = String(foto || ''), base = path.basename(f), s = estado()[p.id] || {};
  const ehKit = !foto || /kit/i.test(f) || (s.runs || []).some((r) => r.alvo === 'kit' && (r.arquivos || []).includes(base)) || (s.final?.itens || []).some((i) => i.rel === f && i.tipo === 'kit');
  if (!ehKit) comp = [{ tipo: comp[0].tipo, qtd: 1 }];
  return { I, comp, total: comp.reduce((t, c) => t + (Number(c.qtd) || 1), 0), cor: s.corBase || '', s };
}
// CATÁLOGO de ambientes por prompt único (flow aberto, 2K): o app monta o prompt inteiro a partir do anúncio e de uma cena do catálogo (data/prompts_ambiente.json).
// Tudo em positivo (o gerador desenha o que é citado). A categoria (sala / jantar / cozinha) vem do tipo da peça; `forca` ({tipo, qtd}) só serve para pré-visualizar outras peças.
const CATEGORIA_PECA = { poltrona: 'sala', sofa: 'sala', puff: 'sala', cadeira: 'jantar', banqueta: 'cozinha' };
function promptAmbienteUnico(p, foto, cenaNome, forca) {
  const B = ler('prompts_ambiente.json', {}); if (!B.padrao || !B.padrao.texto) return { ativo: false };
  const dd = dadosAmbiente(p, foto), I = dd.I; let comp = dd.comp;
  if (forca && CATEGORIA_PECA[forca.tipo]) comp = [{ tipo: forca.tipo, qtd: Math.max(1, Math.min(12, Number(forca.qtd) || 1)) }];
  const total = comp.reduce((t, c) => t + (Number(c.qtd) || 1), 0);
  const NUM = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'];
  const EN = { poltrona: ['armchair', 'armchairs'], sofa: ['loveseat', 'loveseats'], puff: ['pouf', 'poufs'], cadeira: ['chair', 'chairs'], banqueta: ['stool', 'stools'] };
  const nm = (c) => { const q = Number(c.qtd) || 1, n = EN[c.tipo] || [c.tipo, c.tipo + 's']; return q > 1 ? `${NUM[q] || q} ${n[1]}` : (comp.length > 1 ? n[0] : `one ${n[0]}`); };
  const lista = comp.map(nm).join(' and '), iguais = comp.length === 1 && comp[0].qtd > 1, temSofa = comp.some((c) => c.tipo === 'sofa');
  const categoria = comp.length === 1 ? (CATEGORIA_PECA[comp[0].tipo] || 'sala') : 'sala';
  const en0 = EN[comp[0].tipo] || [comp[0].tipo, comp[0].tipo + 's'];
  const arranjoK = total === 1 ? 'um' : comp.length === 1 ? 'iguais' : 'misto';
  const pecasRef = total === 1 ? `the ${en0[0]} in the reference photo` : `the ${iguais ? lista.replace(/^(\w+) /, '$1 identical ') : lista} in the reference photo`;
  const TEC = { boucle: 'bouclé fabric with its fine natural weave', suede: 'suede fabric with its soft velvety nap', sintetico: 'smooth synthetic-leather upholstery', corino: 'matte synthetic-leather upholstery with no sheen', linho: 'linen fabric with its natural woven texture', veludo: 'velvet fabric with its soft pile' };
  const tecido = TEC[I && I.tecido] || 'upholstery fabric';
  const TIPO = { giratoria: 'swivel base', palito: 'splayed wooden legs', tubular: 'tubular metal frame', industrial: 'metal base', industrial_alta: 'tall metal sled frame that rises up the sides', x: 'crossed X-shaped metal base', ferro: 'metal legs', madeira: 'wooden legs' };
  const COR = { dourado: 'gold', preto: 'black', cromado: 'chrome', champanhe: 'champagne', castanho: 'chestnut-brown', natural: 'natural' };
  const bt = I && I.baseTipo, bc = I && I.baseCor, tipoEn = TIPO[bt] || '', corEn = COR[bc] || '';
  const baseTxt = tipoEn ? `the same ${corEn ? corEn + ' ' : ''}${tipoEn} exactly as in the reference` : 'the same legs or base exactly as in the reference';
  const metal = ['ferro', 'tubular', 'industrial', 'industrial_alta', 'x'].includes(bt) && ['dourado', 'preto', 'cromado', 'champanhe'].includes(bc) ? `The only ${corEn} in the scene is on the ${tipoEn.replace(/^thin /, '')} of the pieces; no lamp, frame or other object repeats that finish. ` : '';
  // catálogo: cenas da categoria da peça; entre elas, as indicadas para o tom e o tecido (se nenhuma, todas da categoria). Uma cena escolhida na tela vale se for da categoria.
  const ENTR = Object.entries(B.cenas || {}).map(([nome, v]) => [nome, typeof v === 'string' ? { categoria: 'sala', texto: v } : (v || {})]).filter(([, v]) => v.texto);
  const daCat = ENTR.filter(([, v]) => (v.categoria || 'sala') === categoria);
  const tom = tomDoTecido(I && I.tecido, dd.cor).nivel;
  const indicadas = daCat.filter(([, v]) => (!v.tons || v.tons.includes(tom)) && (!v.tecidos || (I && v.tecidos.includes(I.tecido))));
  const pref = indicadas.filter(([, v]) => v.tecidos);   // cena feita para esse tecido tem prioridade
  const base0 = pref.length ? pref : indicadas.length ? indicadas : daCat;   // cenas de kit (kit:true: luz frontal igual p/ todas) só valem com 2+ peças e têm prioridade nelas
  const pool = total > 1 && base0.some(([, v]) => v.kit) ? base0.filter(([, v]) => v.kit) : (base0.filter(([, v]) => !v.kit).length ? base0.filter(([, v]) => !v.kit) : base0);
  const feitas = ((estado()[p.id] || {}).runs || []).filter((r) => r.alvo === 'ambiente' && r.promptModelo).length;
  const escolhida = daCat.find(([n]) => n === cenaNome);
  const [cena, sc] = escolhida || pool[feitas % (pool.length || 1)] || ['', {}];
  const todas = total === 1 ? 'the ' + en0[0] : total === 2 && iguais ? 'both ' + en0[1] : 'every piece';
  const cap = (x) => x.charAt(0).toUpperCase() + x.slice(1);
  const sujeito = total === 1 ? `${cap(todas)} is` : iguais ? (total === 2 ? `${cap(todas)} are` : `All the ${en0[1]} are`) : 'All the pieces are';
  const arr = categoria === 'sala' ? (B.arranjos || {})[arranjoK] : ((B['arranjos_' + categoria] || {})[String(total)] || (B['arranjos_' + categoria] || {}).n);
  const paredes = [].concat(sc.paredes || []), parede = paredes.length ? paredes[feitas % paredes.length] : 'soft neutral tone';
  const PT = { poltrona: ['poltrona', 'poltronas', 'f'], sofa: ['namoradeira', 'namoradeiras', 'f'], puff: ['puff', 'puffs', 'm'], cadeira: ['cadeira', 'cadeiras', 'f'], banqueta: ['banqueta', 'banquetas', 'f'] }, NUMPT = { m: ['zero', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez'], f: ['zero', 'uma', 'duas', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez'] };
  const pt0 = PT[comp[0].tipo] || [comp[0].tipo, comp[0].tipo + 's', 'm'];
  const pecasPt = comp.length === 1 ? (total === 1 ? (pt0[2] === 'f' ? 'a ' : 'o ') + pt0[0] : (pt0[2] === 'f' ? 'as ' : 'os ') + (NUMPT[pt0[2]][total] || total) + ' ' + pt0[1] + ' iguais') : 'as peças';
  const campos = {
    PECAS_REF: pecasRef, PECAS_SUJ: sujeito, TODAS: todas, PECA: en0[0], PECAS: en0[1], N: NUM[total] || String(total), TECIDO: tecido, BASE: baseTxt, METAL: metal,
    ARRANJO: sc.arranjo || arr || '', CENA: sc.texto || '', LUZ: ((B.luz || {})[sc.luz || 'padrao']) || '', PAREDE: parede, SOFA_CANTO: temSofa ? '' : (B.sofa_canto || ''),
    PECAS_PT: pecasPt, PECAS_PT_CAP: pecasPt.charAt(0).toUpperCase() + pecasPt.slice(1), MESA: sc.mesa || 'a small round side table', ADJ: sc.adj || 'warm and inviting', LADO_MESA: sc.lado_mesa || 'right'
  };
  const enche = (t) => Object.entries(campos).reduce((x, [k, v]) => x.split('{' + k + '}').join(v), t);
  const modelo = categoria === 'sala' ? B.padrao : ((B.padroes || {})[categoria] || B.padrao);
  let texto = String(sc.integral && sc.texto ? sc.texto : modelo.texto); for (let i = 0; i < 4; i++) texto = enche(texto);
  texto = texto.replace(/ {2,}/g, ' ').trim();
  // suede não tem trama: pedir "weave" fazia o gerador desenhar bouclê/linho. Marisa é lisa: nada de citar capitonê.
  if (I && I.tecido === 'suede') texto = texto
    .split('its weave crisply').join('the soft smooth nap of its suede')
    .split('the weave of the fabric crisp').join('the soft smooth nap of the suede clear')
    .split('suede fabric with its soft velvety nap').join('suede fabric with its soft velvety nap, a fine, short and flat pile with a smooth surface and soft tonal variation, matching the reference photo up close,');
  if (String(p.aba || '').toLowerCase() === 'marisa') texto = texto.split('tufting and seams').join('smooth plain upholstery panels and seams');
  texto = texto.split('short stack of books').join('short stack of books with plain unmarked covers');
  return { ativo: true, solo: total === 1, texto, versao: modelo.versao || 0, categoria, resumo: `${lista}${I && I.tecido ? ' · ' + I.tecido : ''}${bt ? ' · base ' + bt + (bc ? ' ' + bc : '') : ''}`, cena, cenas: daCat.map(([n]) => n),
    cenasInfo: daCat.map(([n, v]) => ({ nome: n, resumo: v.resumo || '' })), custo: custos().gasto.flow_aberto };
}
function metaAmbienteTexto(p, foto) {
  const B = ler('prompts_ambiente_meta.json', {}).padrao || {};
  let I = null; try { I = identificar(ctxReuso(), p); } catch {}
  const NOME = { poltrona: ['poltrona', 'poltronas'], sofa: ['sofá (namoradeira)', 'sofás (namoradeiras)'], puff: ['puff', 'puffs'] };
  const { comp, total, s } = dadosAmbiente(p, foto);
  const pecas = comp.map((c) => { const n = NOME[c.tipo] || [c.tipo, c.tipo + 's'], q = Number(c.qtd) || 1; return `${q} ${q > 1 ? n[1] + ' iguais' : n[0]}`; }).join(' + ') + (total > 1 ? ` (${total} peças no total, todas visíveis na cena)` : ' (1 peça)');
  const TEC = { boucle: 'bouclê', suede: 'suede', sintetico: 'sintético (PU)', corino: 'corino (sintético fosco)', linho: 'linho', veludo: 'veludo' };
  const cor = (estado()[p.id] || {}).corBase || '';
  const tecido = [I && TEC[I.tecido], cor && `cor ${cor}`].filter(Boolean).join(', ') || 'conforme a imagem';
  // parede = DADO FIXO escolhido pelo app (o agente ignorava a lista na v3): uma opção do tom do tecido, que muda a cada nova geração deste anúncio
  const tom = tomDoTecido(I && I.tecido, cor), opcoes = [].concat((B.paredes || {})[tom.nivel] || []);
  const feitas = (s.runs || []).filter((r) => r.fluxo === 'ambiente_meta' && !r.erro).length, parede = opcoes.length ? opcoes[feitas % opcoes.length] : 'de cor diferente do tecido';
  const lista = Array.isArray((B.paredes || {})[tom.nivel]) ? B.paredes[tom.nivel].join(' · ') : '';
  const texto = String(B.texto || '').split('{PECAS}').join(pecas).split('{TECIDO}').join(tecido).split('{TOM_TECIDO}').join(tom.txt).split('{PAREDE}').join(parede).split('{PAREDES}').join(lista);
  return { ativo: !!(FLOW_AMBIENTE_META && B.texto), texto, versao: B.versao || 0, pecas, tecido, tom: /\{TOM_TECIDO\}|\{PAREDE\}/.test(String(B.texto || '')) ? tom.txt : '', parede: /\{PAREDE\}/.test(String(B.texto || '')) ? parede : '', custo: custos().gasto.ambiente_meta };
}
// SÓ LEITURA e compartilhado: vale enquanto nada for gravado (versão das gravações + data/tamanho do estado.json) e por no máximo 5 s. Para ALTERAR o estado, sempre mexerEstado.
let _ctx = null;
function ctxReuso() {
  let k = String(_verGrav); for (const n of ['estado.json', 'produtos.json']) try { const s = fs.statSync(jf(n)); k += '|' + s.mtimeMs + '|' + s.size; } catch { k += '|-'; }
  if (_ctx && _ctx.k === k && _ctx.ate > Date.now()) return _ctx.c;
  const pj = new Map(), prod = (p) => { let v = pj.get(p.id); if (v === undefined) pj.set(p.id, v = ler(`produtos/${p.id}.json`, null)); return v; };
  const c = { produtos: produtos(), estado: estado(), meta: (p) => prod(p)?.meta || {}, desc: (p) => prod(p)?.descricao || '' };
  _ctx = { k, ate: Date.now() + 5000, c }; return c;
}
const tituloDe = (p) => { const m = ler(`produtos/${p.id}.json`, null)?.meta; return tituloUtil(m?.titulo_site) || m?.nome_planilha || p.nome; };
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
    novos.push({ rel: '_final/' + nome, tipo: it.slot, cor: it.cor || '', ...(it.comp ? { comp: it.comp } : {}) }); mapa[`${it.srcId}|${it.srcRel}`] = '_final/' + nome;
  }
  return { novos, mapa, puladas };
}
// VÍNCULO com o anúncio de origem: um produto que já reaproveitou fotos acompanha a produção final de quem as forneceu.
// Cópia cuja origem saiu da produção final de lá → sai da lista daqui (o arquivo fica na pasta); foto nova/trocada lá → entra aqui.
async function sincronizarReuso(p) {
  const pasta = pastaDoProduto(p); if (!pasta) return null;
  const mapa0 = ctxReuso().estado[p.id]?.reaproveitados || {};
  if (!Object.keys(mapa0).length) {
    // anúncio ainda virgem (produção final vazia, nada tirado de lá, nada reaproveitado antes): puxa sozinho o que já existe pronto em outros anúncios (só copia arquivos NOVOS)
    const fin0 = ctxReuso().estado[p.id]?.final || {};
    if ((fin0.itens || []).length || (fin0.removidos || []).length) return null;   // quem já mexeu na lista só acompanha depois do clique
  }
  const naFinal = (id) => new Set((ctxReuso().estado[id]?.final?.itens || []).map((i) => i.rel));
  const obs = {}, cache = {}, infos = {}, cx = ctxReuso(), minha = identificar(cx, p);
  const infoDe = (id) => { if (!(id in infos)) { const q = achar(id); infos[id] = q ? identificar(cx, q) : null; } return infos[id]; };
  for (const [k, copia] of Object.entries(mapa0)) { const i = k.indexOf('|'), sid = k.slice(0, i), srel = k.slice(i + 1); const set = (cache[sid] ||= naFinal(sid)); const o = infoDe(sid), outraBase = !mesmaBaseCod(minha, o) || (!!o && (minha.tecido === 'corino') !== (o.tecido === 'corino')); if (!set.has(srel) || outraBase) obs[k] = copia; }   // origem com OUTRO código de base (MA30 x MM30) ou Corino x outro sintético: a cópia também sai da lista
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
// FOTOS DAS PEÇAS de um kit misto (ex.: 1 namoradeira + 2 poltronas): UM lugar que responde "qual a foto de frente/costas desta peça nesta cor?",
// olhando todas as origens: fotos de outros anúncios (reaproveitamento) e as que o próprio anúncio já fez com a troca de cor da base. Raiz, Cores e Kit usam só isto.
function fotosDasPecas(p, r) {
  if (!r || !r.alvo || !r.alvo.misto) return [];
  const pasta = pastaDoProduto(p), s = estado()[p.id] || {}, out = [], visto = new Set(), copias = s.reaproveitados || {};
  const add = (o) => { const k = `${o.comp}|${o.slot}|${normCor(o.cor)}`; if (visto.has(k)) return; visto.add(k); out.push(o); };
  for (const it of r.copiar || []) {   // de outros anúncios (a imagem de origem fica no anúncio de lá; a cópia, se já foi feita, na produção final daqui)
    const src = achar(it.srcId), pa = src && pastaDoProduto(src), arq = pa && seguro(pa, it.srcRel);
    if (!arq || !fs.existsSync(arq)) continue;
    add({ comp: it.comp, slot: it.slot, cor: it.cor, origem: 'reuso', srcRef: it.srcRef, rel: copias[`${it.srcId}|${it.srcRel}`] || '', arq });
  }
  for (const b of (s.baseCor || []).filter((y) => !y.substituida && y.comp)) {   // feitas aqui com a troca de cor da base (kit com base diferente da dos anúncios avulsos)
    const arq = pasta && seguro(pasta, b.rel); if (!arq || !fs.existsSync(arq)) continue;
    add({ comp: b.comp, slot: b.tipo, cor: b.cor, origem: 'basecor', srcRef: achar(b.srcId)?.ref || '', rel: b.rel, arq });
  }
  return out;
}
const _mtimes = new Map();   // data de um arquivo pronto (não muda): evita um stat na rede a cada consulta do painel
function mtimeCache(p, rel) {
  const k = p.id + '|' + rel; let em = _mtimes.get(k);
  if (em === undefined) { em = ''; try { const pa = pastaDoProduto(p); if (pa) em = fs.statSync(path.join(pa, rel)).mtime.toISOString(); } catch {} if (em) _mtimes.set(k, em); }
  return em;
}
let _usoCache = { ate: 0, v: null };
const _mt = (n) => { try { return fs.statSync(jf(n)).mtimeMs; } catch { return 0; } };
const calcularUso = () => { const agora = Date.now(), k = _mt('estado.json') + '|' + _mt('custos.json'); if (_usoCache.v && _usoCache.ate > agora && _usoCache.k === k) return _usoCache.v; const v = calcularUsoReal(); _usoCache = { ate: agora + 5000, v, k }; return v; };
function calcularUsoReal() {
  const C = custos(), e = estado(), hoje = new Date().toLocaleDateString('sv');
  const dia = (iso) => { try { return new Date(iso).toLocaleDateString('sv'); } catch { return ''; } };
  const gasto = {}, eco = {}, ultimas = [];
  const add = (o, k, cred, h) => { const x = (o[k] ||= { n: 0, creditos: 0, hoje: 0, hojeCreditos: 0 }); x.n++; x.creditos += cred; if (h) { x.hoje++; x.hojeCreditos += cred; } };
  for (const p of produtos()) {
    const s = e[p.id]; if (!s) continue;
    const detalhes = new Set(), jaTroca = new Set(), jaKit = new Set();   // economia: uma vez por entrega (cor + ângulo / cor / cor + kit), refazer não soma de novo
    for (const r of s.runs || []) {
      const h = dia(r.em) === hoje;
      if (r.alvo === 'kit') { const kk = normCor(r.cor) + '|' + (r.kit || ''); if (r.status === 'pronto' && !jaKit.has(kk)) { jaKit.add(kk); add(eco, 'kit', C.economia.kit || 0, h); } continue; }
      if (String(r.tecido || '').startsWith('recolor')) { const tk = normCor(r.cor) + '|' + r.alvo; if (r.status === 'pronto' && !r.descartado && !jaTroca.has(tk)) { jaTroca.add(tk); const k = 'troca_' + r.alvo; add(eco, k, C.economia[k] || 0, h); } continue; }
      if (r.status === 'erro') continue;   // erro de geração não cobra crédito
      const k = chaveGasto(r.alvo, r.tecido, r.fluxo); add(gasto, k, custoRun(C, k, r), h);
      ultimas.push({ em: r.em, produto: tituloDe(p), ref: p.ref, tipo: k, creditos: custoRun(C, k, r), status: r.status });
    }
    for (const m of Object.values(s.mascaras || {})) {
      const n = m.geracoes || (m.origem === 'magnific' ? 1 : 0);
      for (let i = 0; i < n; i++) add(gasto, 'mascara', C.gasto.mascara || 0, i === n - 1 && dia(m.em) === hoje);
      if (n) ultimas.push({ em: m.em, produto: tituloDe(p), ref: p.ref, tipo: 'mascara', creditos: (C.gasto.mascara || 0) * n, status: m.status, vezes: n });
      for (let i = 0; i < (m.geracoes2k || 0); i++) add(gasto, 'mascara_2k', C.gasto.mascara_2k || 0, i === m.geracoes2k - 1 && dia(m.em) === hoje);
      if (m.geracoes2k) ultimas.push({ em: m.em, produto: tituloDe(p), ref: p.ref, tipo: 'mascara_2k', creditos: (C.gasto.mascara_2k || 0) * m.geracoes2k, status: m.status, vezes: m.geracoes2k });
    }
    for (const x of (s.baseCor || []).filter((y) => !y.substituida)) add(eco, 'troca_cor_base', C.economia.troca_cor_base || 0, dia(x.em) === hoje);
    for (const r of s.runs || []) for (const ig of Object.values(r.igualadas || {})) add(eco, 'troca_cor_base', C.economia.troca_cor_base || 0, dia(ig.em || r.em) === hoje);
    { const cp = new Set(Object.values(s.reaproveitados || {})), vistos = new Set(); for (const i of s.final?.itens || []) { if (!cp.has(i.rel) || i.tipo === 'detalhe' || vistos.has(i.rel)) continue; vistos.add(i.rel); const em = mtimeCache(p, i.rel); add(eco, 'reaproveitada', C.economia.reaproveitada || 0, dia(em) === hoje); } }
    for (const i of s.final?.itens || []) if (i.tipo === 'detalhe') detalhes.add(i.rel);
    for (const r of s.final?.removidos || []) if (String(r).startsWith('_final/detalhe')) detalhes.add(r);
    for (const v of Object.values(s.detalhes?.porCor || {})) detalhes.add(v);
    const compDet = {}; for (const i of s.final?.itens || []) if (i.tipo === 'detalhe') compDet[i.rel] = i.comp || '';
    for (const [tp, pd] of Object.entries(s.detalhes?.pecas || {})) for (const v of Object.values(pd.porCor || {})) { detalhes.add(v); compDet[v] = compDet[v] || tp; }
    const corDet = {}; for (const i of s.final?.itens || []) if (i.tipo === 'detalhe') corDet[i.rel] = i.cor || ''; for (const [c, v] of Object.entries(s.detalhes?.porCor || {})) corDet[v] = corDet[v] || c;
    const chavesDet = new Set([...detalhes].map((rel) => (compDet[rel] ? compDet[rel] + '|' : '') + kDet(rel, corDet[rel])));   // uma por cor, mesmo com a arte refeita (_2, _3...)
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
let _verGrav = 0;   // muda a cada gravação: invalida o ctxReuso
function gravar(n, obj) {
  _verGrav++;
  const dest = jf(n), tmp = dest + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(obj, null, 2));
  JSON.parse(fs.readFileSync(tmp, 'utf8'));
  if (fs.existsSync(dest)) fs.copyFileSync(dest, path.join(DATA, 'historico', Date.now() + '_' + n.replace(/[\\/]/g, '_')));
  fs.renameSync(tmp, dest); _verGrav++;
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
const RAIZ_ORG = 'W:\\2026\\Dmov\\Correções de Fotos\\Organizado';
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
const _cachePasta = new Map();   // aba|ref -> { v, ate }: a lista da pasta é lenta (rede) e o caminho quase nunca muda
// ── BANCO DE BASES (estrutura/pés): por FAMÍLIA de base (metálica compartilhada; cada estilo de madeira com as suas cores). Cada cor guarda uma FOTO real copiada
// para data/banco_bases/ + o ponto marcado na base + o hex medido; a troca de base usa essa foto como referência (a mesma --ref-base de sempre). Nada é apagado:
// substituir uma cor guarda a versão anterior em `versoes` e o arquivo antigo continua na pasta.
const BANCO_DIR = path.join(DATA, 'banco_bases');
const FAMILIAS_BASE = {
  metalica: { nome: 'Metálica', tipos: ['ferro', 'tubular', 'industrial', 'industrial_alta', 'x'], sugeridas: ['dourado', 'preto', 'champanhe'] },
  palito: { nome: 'Madeira · pé palito', tipos: ['palito'], sugeridas: ['castanho', 'natural'] },
  madeira: { nome: 'Madeira · base fixa', tipos: ['madeira'], sugeridas: [] },
  giratoria: { nome: 'Giratória', tipos: ['giratoria'], sugeridas: [] }
};
const familiaDoTipo = (tipo) => Object.entries(FAMILIAS_BASE).find(([, f]) => f.tipos.includes(tipo))?.[0] || '';
function imagemDeDataUrl(s) {   // foto enviada do computador (data URL png/jpg/webp)
  const m = String(s || '').match(/^data:image\/(png|jpeg|webp);base64,(.+)$/); if (!m) return null;
  const buf = Buffer.from(m[2], 'base64'); return buf.length < 1000 || buf.length > 20e6 ? null : { buf, ext: m[1] === 'jpeg' ? '.jpg' : '.' + m[1] };
}
function lerBanco() {
  const salvo = ler('banco_bases.json', { cores: {} }).cores || {};
  return Object.fromEntries(Object.entries(FAMILIAS_BASE).map(([id, f]) => [id, { id, ...f, cores: salvo[id] || {} }]));
}
function bancoDoProduto(c, p) {   // a cor da base DESTE anúncio (do título) na família dele: {familia, cor, tem, hex, ponto, arquivo}
  try {
    const A = identificar(c, p), fam = familiaDoTipo(A.baseTipo), cor = A.baseCor || '';
    if (!fam) return { familia: '', cor, tem: false };
    const e = lerBanco()[fam].cores[cor];
    return { familia: fam, familiaNome: FAMILIAS_BASE[fam].nome, cor, tem: !!(e && fs.existsSync(path.join(BANCO_DIR, e.arquivo))), hex: e?.hex || '', ponto: e?.ponto ?? null, arquivo: e?.arquivo || '', em: e?.em || '', origem: e?.origem || null };
  } catch { return { familia: '', cor: '', tem: false }; }
}
function pastaDoProduto(p) {
  const k = p.aba + '|' + p.ref, c = _cachePasta.get(k), agora = Date.now();
  if (c && c.ate > agora) { if (!c.v || c.ok > agora) return c.v; if (fs.existsSync(c.v)) { c.ok = agora + 15000; return c.v; } }   // confere a pasta no W: no máximo a cada 15 s
  const base = path.join(RAIZ_SITE, p.aba); let v = null;
  try { const d = fs.readdirSync(base).find((x) => x.startsWith(p.ref + ' - ')); v = d ? path.join(base, d) : null; } catch { v = null; }
  _cachePasta.set(k, { v, ok: agora + 15000, ate: agora + (v ? 120000 : 5000) });
  return v;
}
function seguro(base, rel) {
  const alvo = path.resolve(base, rel);
  return alvo.toLowerCase().startsWith(path.resolve(base).toLowerCase() + path.sep) ? alvo : null;
}
const MIME = { '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' };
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

async function acompanhar(prodId, runId, alvo, cor, sufixo = '') {
  const ini = Date.now();
  try {
    for (;;) {
      await dormir(3000);
      const d = await magnificStatus(runId); const st = String(d.status || '').toLowerCase();
      if (['completed', 'succeeded', 'success', 'completed_with_errors'].includes(st) && urlsDoResultado(d).length) {
        const urls = urlsDoResultado(d); const p = achar(prodId); const pasta = pastaDoProduto(p);
        const dir = path.join(pasta, '_novas'); fs.mkdirSync(dir, { recursive: true });
        const salvos = [];
        for (const [i, u] of urls.entries()) {
          const b = Buffer.from(await (await fetch(u)).arrayBuffer());
          let n = 1, nome; do { nome = `${cor ? nomePasta(cor).replace(/ /g, '-') + '_' : ''}${alvo}${sufixo}_run${runId.slice(0, 6)}_${i + 1}_v${n++}.png`; } while (fs.existsSync(path.join(dir, nome)));
          fs.writeFileSync(path.join(dir, nome), b, { flag: 'wx' }); salvos.push(nome);
        }
        await mexerEstado((e) => { const x = (e[prodId] ||= {}); x.runs = (x.runs || []).map((r) => r.runId === runId ? { ...r, status: 'pronto', arquivos: salvos } : r); });
        rodando.delete(runId);
        // com outra geração ainda em andamento (ex.: frente e costas ao mesmo tempo) o estado continua "trabalhando"
        ativ(rodando.size ? { texto: `Resultado pronto; ainda gerando ${rodando.size} imagem(ns).` } : { estado: 'aguardando', etapa: ETAPA_ALVO[alvo] || '', texto: 'Resultado pronto. Compare antes e depois e aprove.', progresso: null }, `Flow concluído: ${salvos.length} imagem(ns) salva(s) em _novas`); return;
      }
      if (['failed', 'error', 'cancelled', 'canceled'].includes(st) || (st.startsWith('completed') && !urlsDoResultado(d).length)) throw new Error(d.error_message || 'falhou no Magnific (' + st + ')');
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
// máscara da BASE por anúncio de origem e ângulo (troca de cor da base): uma por foto mestre, vale para todas as cores. "_auto" = gerada pelo app; sem sufixo = editada à mão
const MASC_BASE = path.join(DATA, 'mascaras_base');
const caminhoMB = (src, tipo, auto) => path.join(MASC_BASE, `${String(src).replace(/[^\w-]/g, '')}__${tipo === 'costas45' || tipo === 'ambiente' ? tipo : 'frente45'}${auto ? '_auto' : ''}.png`);
function mestreDaBase(srcIdCru, tipo) {
  const mc = String(srcIdCru).match(/^(.+?)--(.+)$/), srcId = mc ? mc[1] : srcIdCru;   // 'elisa-6--Verde': a foto-mestra própria dessa cor   // a foto da cor-base do anúncio de origem nesse ângulo (a mesma que o reuso usa como molde)
  const src = achar(srcId), pa = src && pastaDoProduto(src); if (!pa) return null;
  const s = estado()[srcId] || {}; { const mb = mc ? Object.entries(s.mestresBase?.porCor || {}).find(([c]) => c.replace(/[^A-Za-z0-9]+/g, '_').replace(/^_|_$/g, '') === mc[2])?.[1]?.[tipo]?.rel : s.mestresBase?.[tipo]?.rel, am = mb && seguro(pa, mb); if (am && fs.existsSync(am)) return am; if (mc) return null; }   // foto-mestre própria (tecido novo sobre a base de outra cor)
  const cb = normCor(s.corBase || ''), copias = new Set(Object.values(s.reaproveitados || {}));
  const dela = (s.final?.itens || []).filter((i) => i.tipo === tipo && normCor(i.cor) === cb), it = dela.find((i) => !copias.has(i.rel)) || dela[0]; const a = it && seguro(pa, it.rel);   // sem foto própria, vale a cópia aprovada (a troca de base também usa as cópias como fonte)
  return a && fs.existsSync(a) ? a : null;
}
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
async function mascaraMagnific(prodId, rel, dois_k = false) {
  const kc = dois_k ? 'mascara_2k' : 'mascara';
  const p = achar(prodId), pasta = pastaDoProduto(p), { masc } = caminhosMasc(prodId, rel);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'corr_mascmag_'));
  const falha = (msg) => { ativ({ estado: 'ocioso', texto: 'Máscara da Magnific falhou: ' + msg, progresso: null }, 'Máscara (Magnific) com erro: ' + msg); return statusMasc(prodId, rel, { status: 'erro', erro: msg }); };
  try {
    const arq = path.join(pasta, rel); const buf = fs.readFileSync(arq);
    const dataUrl = `data:${MIME[path.extname(arq).toLowerCase()] || 'image/png'};base64,${buf.toString('base64')}`;
    const runId = await (dois_k ? magnificRodar({ [FLOW_ENTRADA_MASCARA_2K]: [dataUrl] }, FLOW_MASCARA_2K) : magnificRodar({ [FLOW_ENTRADA_MASCARA]: [dataUrl] }, FLOW_MASCARA));
    const cred = ler('creditos.json', { runs: 0, creditos: 0 }); cred.runs++; cred.creditos += custoFlow(kc); gravar('creditos.json', cred);
    { const ant = (estado()[prodId] || {}).mascaras?.[rel] || {}; await statusMasc(prodId, rel, dois_k ? { geracoes2k: (ant.geracoes2k || 0) + 1 } : { geracoes: (ant.geracoes || (ant.origem === 'magnific' ? 1 : 0)) + 1 }); }
    ativ({ estado: 'trabalhando', quem: 'sistema', etapa: '6. Cores', produto: p.nome, texto: dois_k ? 'Magnific gerando a máscara 2K...' : 'Magnific gerando a máscara...', progresso: null }, `Máscara${dois_k ? ' 2K' : ''} (Magnific) iniciada, run ${runId.slice(0, 8)}, ~${custoFlow(kc)} créditos`);
    const ini = Date.now(); let url = null;
    for (;;) {
      await dormir(3000);
      const d = await magnificStatus(runId); const st = String(d.status || '').toLowerCase();
      if (['completed', 'succeeded', 'success'].includes(st)) { url = urlsDoResultado(d)[0]; break; }
      if (['failed', 'error', 'cancelled', 'canceled', 'completed_with_errors'].includes(st)) throw new Error(d.error_message || 'o flow da máscara falhou');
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
    await statusMasc(prodId, rel, { status: 'pronta', erro: '', editada: false, origem: 'magnific', dois_k: !!dois_k, tamanho: `${r.w}x${r.h}` });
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
    const args = [path.join(AQUI, 'recolor_cores.py'), '--foto', foto, '--mascara', masc, '--previa', prev, '--tecido', trabalho.tecido, '--base', trabalho.base, '--cores', trabalho.cores.map((c) => c.banco).join(','), '--saida', tmp, ...(trabalho.tomIgual ? ['--ancora', 'meio'] : []), ...(trabalho.luzReal ? ['--curva', 'doislados'] : []), ...(/^corano$/i.test(String(trabalho.tecido || '')) ? ['--brilho-claras', String(BRILHO_CORANO_CLARAS)] : [])];   // Corano: reflexo somado de volta nas cores claras (ganho 2,5 aprovado em 23/11/2026)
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
// disposição das células de cada tamanho de kit (a 1ª de cada lista é o padrão do gerador); a escolha fica por anúncio em estado.kitDisp
const KIT_DISP = { 2: ['lado', 'pilha'], 3: ['2+1', '1+2', 'linha', 'coluna'], 4: ['2x2', 'linha', 'coluna'], 6: ['3x2', '2x3'], 8: ['4x2', '2x4'] };
const dispEscolhida = (e, b) => { const o = { ...(e?.kitDisp || {}), ...(b && b.disp && typeof b.disp === 'object' ? b.disp : {}) }; const r = {}; for (const n of Object.keys(KIT_DISP)) { const d = String(o[n] || ''); r[n] = KIT_DISP[n].includes(d) ? d : KIT_DISP[n][0]; } return r; };
const dispArg = (r) => Object.entries(r).filter(([n, d]) => d !== KIT_DISP[n][0]).map(([n, d]) => `${n}=${d}`).join(',');
// plano do editor manual (miniaturas + caixas do encaixe automático): roda o kit_foto.py com --plano e devolve {pecas} ou {erro}
function rodarPyJson(args, limite = 120000) {   // roda um script python da ferramenta de recolor e devolve o JSON da última linha (de stdout ou, em erro, de stderr)
  return new Promise((ok) => {
    const py = spawn(RECOLOR_PY, args, { cwd: RECOLOR_DIR, env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, windowsHide: true }); let o = '', er = '';
    py.stdout.on('data', (d) => (o += d)); py.stderr.on('data', (d) => (er += d)); const t = setTimeout(() => py.kill(), limite);
    const ult = (x) => { try { return JSON.parse(String(x).trim().split(String.fromCharCode(10)).pop() || '{}'); } catch { return null; } };
    py.on('close', () => { clearTimeout(t); let j = ult(o); if (!j || (!j.ok && !j.erro)) j = ult(er); ok(j && (j.ok || j.erro) ? j : { erro: 'falhou: ' + String(er).slice(-200) }); });
    py.on('error', (e) => ok({ erro: String(e.message || e) }));
  });
}
function planoPy(args) {
  return new Promise((fim) => {
    const proc = spawn(RECOLOR_PY, [path.join(AQUI, 'kit_foto.py'), ...args, '--plano'], { cwd: AQUI, env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, windowsHide: true });
    let buf = '', err = '';
    const vigia = setTimeout(() => { err = 'demorou demais'; try { proc.kill(); } catch {} }, 120000);
    proc.stdout.on('data', (d) => { buf += d.toString('utf8'); });
    proc.stderr.on('data', (d) => { err = (err + d.toString('utf8')).slice(-300); });
    proc.on('error', (e) => { clearTimeout(vigia); fim({ erro: 'não consegui abrir o Python: ' + e.message }); });
    proc.on('close', () => { clearTimeout(vigia); for (const l of buf.split('\n')) { let e; try { e = JSON.parse(l); } catch { continue; } if (e.tipo === 'plano') return fim({ pecas: e.pecas }); if (e.tipo === 'erro') return fim({ erro: e.erro }); } fim({ erro: err || 'o plano não saiu' }); });
  });
}
let filaKit = Promise.resolve();
function rodarKit(prodId, trabalho) {   // trabalho: {foto(rel), cor, kits:[{n, runId}]}
  filaKit = filaKit.then(() => new Promise((fim) => {
    const p = achar(prodId), pasta = pastaDoProduto(p), dirN = path.join(pasta, '_novas');
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'corr_kit_'));
    const marcar = (filtro, st) => mexerEstado((x) => { const s = (x[prodId] ||= {}); s.runs = (s.runs || []).map((r) => filtro(r) ? { ...r, ...st } : r); });
    const falha = (msg) => marcar((r) => trabalho.kits.some((k) => k.runId === r.runId) && r.status === 'rodando', { status: 'erro', erro: msg });
    const stem = trabalho.stem || path.basename(trabalho.foto, path.extname(trabalho.foto)).replace(/[^\w-]+/g, '-').slice(0, 40);
    const proc = spawn(RECOLOR_PY, [path.join(AQUI, 'kit_foto.py'), ...(trabalho.args ? [...trabalho.args, '--saida', tmp] : ['--foto', path.join(pasta, trabalho.foto), '--saida', tmp, '--kits', trabalho.kits.map((k) => k.n).join(',')]), ...(trabalho.disp ? ['--disp', trabalho.disp] : []), ...(trabalho.manualKits && Object.keys(trabalho.manualKits).length ? ['--manual-kits', JSON.stringify(trabalho.manualKits)] : [])], { cwd: AQUI, env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, windowsHide: true });
    let buf = '', erro = '';
    const vigia = setTimeout(() => { erro = 'demorou mais de 10 minutos e foi interrompido'; console.log(`[kit] ${prodId}: passou de 10 min, interrompendo`); try { proc.kill(); } catch {} }, 600000);   // kit travado não fica "montando" para sempre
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
    proc.on('close', async () => { clearTimeout(vigia); await cadeia; if (buf.trim()) await tratar(buf); await falha(erro ? 'kit: ' + erro : 'o kit terminou sem resultado'); try { fs.rmSync(tmp, { recursive: true, force: true }); } catch {} fim(); });
  }));
}

// ── baixar todos os produtos em segundo plano (só adiciona pastas novas em W:\Dmov; nada é apagado nem sobrescrito) ──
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

// ── aba "apenas para teste": roda qualquer flow com imagens avulsas; é a única parte aberta na rede (ver teste.js) ──
const teste = criarTeste({ DATA, ENV, PORTA, MIME, json, corpo, dormir, magnificRodar, magnificStatus, urlsDoResultado, custo: custoFlow,
  FLOW_MELHORIA, FLOW_ENTRADA, FLOW_COSTAS, FLOW_ENTRADA_COSTAS, FLOW_FRENTE_TECIDO, FLOW_ENTRADA_FRENTE_TECIDO, FLOW_TEXTO_FRENTE_TECIDO,
  FLOW_COSTAS_TECIDO, FLOW_ENTRADA_COSTAS_TECIDO, FLOW_TEXTO_COSTAS_TECIDO, FLOW_AMBIENTE, FLOW_ENTRADA_AMBIENTE, FLOW_TROCA_BASE, ENTRADA_TB_MESTRE, ENTRADA_TB_REF,
  FLOW_MASCARA, FLOW_ENTRADA_MASCARA });

// ── rotas ──
const srv = http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x'); const rota = decodeURIComponent(u.pathname);
  try { if (await teste.tratar(req, res, rota, u)) return; } catch (e) { return json(res, 500, { erro: String(e.message || e) }); }   // pela rede (fora deste PC) só passa a aba de teste
  const t0 = Date.now(); res.on('finish', () => { const ms = Date.now() - t0; if (ms > 700 && !/detalhes-gemini|\/flow$/.test(rota)) console.log(`[lento] ${req.method} ${rota} ${ms} ms`); });   // pedidos lentos aparecem no log
  try {
    if (req.method === 'GET' && rota === '/api/produtos') {
      const e = estado();
      const reusos = new Map(), tecOutro = new Map(), baseOut = new Map(), recTec = new Set(Object.keys(ler('prompts_flow_aberto.json', {})).filter((k) => k[0] !== '_').map(normCor)); try {   // só marca o card quando já existe receita do tecido de destino
 const c = ctxReuso(), f = construirFontes(c); for (const p of c.produtos) { const r = calcularReuso(c, p, f).status; if (r !== 'nenhum') reusos.set(p.id, r); try { const bo = baseOutraCor(c, p, f)[0]; if (bo) baseOut.set(p.id, { de: bo.de, para: bo.para, ref: bo.srcRef, kit: !!bo.partes, novas: bo.novas, falta: (bo.faltaMestre || []).length + (bo.partes || []).reduce((n, x) => n + (x.faltaMestre || []).length, 0), banco: bancoDoProduto(c, p).tem }); } catch {} try { const t = tecidoOutro(c, p, f).find((x) => recTec.has(normCor(x.para))); if (t && (t.novas > 0 || t.itens.some((i) => i.run && !i.naFinal))) tecOutro.set(p.id, { de: t.de, para: t.para, ref: t.srcRef, faltam: t.novas, feitas: t.itens.filter((i) => i.run && i.run.status === 'pronto' && !i.naFinal).length, rodando: t.itens.filter((i) => i.run && i.run.status === 'rodando').length, aprovado: !!(t.config && t.config.aprovado) }); } catch {} } } catch {}
      return json(res, 200, produtos().map((p) => ({ ...p, baixado: !!pastaDoProduto(p), etapas: e[p.id]?.etapas || {}, marcas: e[p.id]?.marcas || [], ident: e[p.id]?.ident || null, titulo: ler(`produtos/${p.id}.json`, null)?.meta?.titulo_site || null, reuso: reusos.get(p.id) || '', tecidoOutro: tecOutro.get(p.id) || null, baseOutra: baseOut.get(p.id) || null, cores: (ler(`produtos/${p.id}.json`, null)?.meta?.variacoes || []).map((v) => v.cor) })));
    }
    {   // imagens de um produto baixado (para escolher como entrada na aba de teste). Só local: não está na lista liberada da rede
      const mi = req.method === 'GET' && rota.match(/^\/api\/produto-imagens\/([^/]+)$/);
      if (mi) {
        const p = achar(mi[1]), pasta = p && pastaDoProduto(p); if (!pasta) return json(res, 200, { itens: [] });
        const itens = [], ordem = (r) => (r.includes('/') ? (r.startsWith('_final') ? 2 : r.startsWith('_novas') ? 1 : 3) : 0);
        const andar = (dir, rel, n) => { let ls = []; try { ls = fs.readdirSync(dir, { withFileTypes: true }); } catch { return; }
          for (const d of ls) { if (d.name.startsWith('.') || itens.length >= 500) continue; const r = rel ? rel + '/' + d.name : d.name;
            if (d.isDirectory()) { if (n < 3) andar(path.join(dir, d.name), r, n + 1); } else if (/\.(jpe?g|png|webp)$/i.test(d.name)) itens.push({ rel: r }); } };
        andar(pasta, '', 0); itens.sort((a, b) => ordem(a.rel) - ordem(b.rel) || a.rel.localeCompare(b.rel, 'pt', { numeric: true }));
        return json(res, 200, { itens });
      }
    }
    if (req.method === 'GET' && rota === '/api/versao') { let m = 0; try { m = fs.statSync(jf('estado.json')).mtimeMs; } catch {} return json(res, 200, { v: m }); }
    if (req.method === 'GET' && rota === '/api/prompts-tecido') { const o = ler('prompts_tecido.json', {}); delete o._nota; return json(res, 200, o); }
    if (req.method === 'GET' && rota === '/api/banco') {   // banco de cores da ferramenta de troca de cor (só leitura)
      const cand = [ENV.RECOLOR_DIR, 'C:\\Users\\USER\\Downloads\\d Rossi · Studio_files\\recolor-estofado'].filter(Boolean);
      const dir = cand.find((d) => fs.existsSync(path.join(d, 'banco', 'banco_cores.json'))) || cand[cand.length - 1];
      try { const b = JSON.parse(fs.readFileSync(path.join(dir, 'banco', 'banco_cores.json'), 'utf8'));
        const claridade = Object.fromEntries(Object.entries(b.tecidos).map(([t, v]) => [t, Object.fromEntries(Object.entries(v.cores || {}).map(([c, e]) => { const bs = Object.values((e && e.bases) || {}); const L = bs.length && bs[0].perfil && bs[0].perfil.lab ? Number(bs[0].perfil.lab[0]) : null; return [c, L]; }))]));   // L (0-100) de cada cor: o painel Cores escolhe a raiz clara ou escura por ela
        return json(res, 200, { ok: true, tecidos: Object.fromEntries(Object.entries(b.tecidos).map(([t, v]) => [t, Object.keys(v.cores || {})])), claridade }); }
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
      return json(res, 200, { reusoSync, produto: p, baixado: !!pastaDoProduto(p), dados: cache, estado: { ...(ctxReuso().estado[p.id] || {}), runs }, novas, extras, mascarasArq: (() => { try { return fs.readdirSync(path.join(DATA, 'mascaras')).filter((f) => f.startsWith(p.id + '__') && f.endsWith('.png')).map((f) => f.slice(p.id.length + 2, -4)); } catch { return []; } })(), reuso: (() => { try { const c = ctxReuso(); return calcularReuso(c, p, construirFontes(c)); } catch (e) { return { status: 'nenhum', erro: String(e.message || e), copiar: [], faltam: [], fontes: [] }; } })(), custo: custoFlow('frente45', false), custoAmbiente: promptAmbienteUnico(p, '').ativo ? custos().gasto.flow_aberto : FLOW_AMBIENTE_META ? custos().gasto.ambiente_meta : custoFlow('ambiente', false), custoMascara: custoFlow('mascara', false), custoMascara2k: custoFlow('mascara_2k', false), custos: custos().gasto, flow: !!MAG_KEY, gemini: !!GEMINI_KEY, bootId: BOOT, pecas: (() => { try { const cx = ctxReuso(); return fotosDasPecas(p, calcularReuso(cx, p, construirFontes(cx))).map(({ arq, ...x }) => x); } catch { return []; } })(), mestres: (() => { try { const c = ctxReuso(); return mestresParaTrocaBase(c, p, construirFontes(c)); } catch { return []; } })(), tecidoOutro: (() => { try { const c = ctxReuso(); return tecidoOutro(c, p, construirFontes(c)); } catch { return []; } })(), custoFlowAberto: custos().gasto.flow_aberto, baseOutra: (() => { try { const c = ctxReuso(); return baseOutraCor(c, p, construirFontes(c)).map((o) => ({ ...o, banco: bancoDoProduto(c, p), mascaras: (o.self ? o.itens.map((i) => ({ ...o, srcId: i.mkSrc, comp: '', rotulo: i.cor, itens: [i] })) : (o.partes || [{ ...o, comp: '', rotulo: '' }])).flatMap((x) => ['frente45', 'costas45', 'ambiente'].filter((t) => (t === 'ambiente' ? fs.existsSync(caminhoMB(x.srcId, t, true)) || fs.existsSync(caminhoMB(x.srcId, t)) : x.itens.some((i) => i.tipo === t))).map((t) => { const ed = caminhoMB(x.srcId, t), editada = fs.existsSync(ed), em = editada ? fs.statSync(ed).mtime.toISOString() : '', aplicadas = ((c.estado[p.id] || {}).baseCor || []).filter((b) => !b.substituida && b.de === x.srcId && b.tipo === t); const ultima = aplicadas.map((b) => b.em).sort().slice(-1)[0] || ''; return { src: x.srcId, srcRef: x.srcRef, rotulo: x.rotulo || '', tipo: t, editada, em, temFotos: aplicadas.length, desatualizada: !!(editada && ultima && em > ultima) }; })) })); } catch { return []; } })() });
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
        // fotos próprias com a base em outra cor (tecido novo gerado sobre a foto da base antiga): a troca de base e o editor de máscara usam estas como mestre
        if (b.mestresBase && typeof b.mestresBase === 'object') { const mb = {}; for (const t of ['frente45', 'costas45']) { const x = b.mestresBase[t]; if (x && typeof x.rel === 'string' && x.rel) mb[t] = { rel: x.rel.slice(0, 300), cor: String(x.cor || '').slice(0, 40), de: String(x.de || '').slice(0, 40) }; } if (b.mestresBase.porCor && typeof b.mestresBase.porCor === 'object') { mb.porCor = {}; for (const [cor, v] of Object.entries(b.mestresBase.porCor)) { const o = {}; for (const t of ['frente45', 'costas45']) if (v && v[t] && typeof v[t].rel === 'string' && v[t].rel) o[t] = { rel: v[t].rel.slice(0, 300) }; if (Object.keys(o).length) mb.porCor[String(cor).slice(0, 40)] = o; } } if (Object.keys(mb).length) s.mestresBase = mb; }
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
          s.final = { removidos, dispensadas, itens: b.final.itens.slice(0, 200).map((i) => ({ rel: String(i.rel || ''), tipo: tipos.includes(i.tipo) ? i.tipo : 'outro', cor: String(i.cor || '').slice(0, 80), ...(i.comp ? { comp: String(i.comp).slice(0, 40) } : {}) }))
            .filter((i) => { const a = pasta && seguro(pasta, i.rel); if (!a || !fs.existsSync(a) || vistos.has(i.rel)) return false; vistos.add(i.rel); return true; }) };
        }
        for (const k of ['classes', 'ident', 'etapas', 'escolhas', 'detalhes', 'croqui', 'coresOrigem', 'kitDisp', 'kitMisto', 'kitManual']) if (b[k] !== undefined) s[k] = { ...(s[k] || {}), ...b[k] };
        if (b.luzReal !== undefined) s.luzReal = !!b.luzReal;   // opção por anúncio: "Luz sem lavar a cor" (curva em dois lados, desligada por padrão)
        if (b.tomIgual !== undefined) s.tomIgual = !!b.tomIgual;   // opção por anúncio: troca de cor com tom igual em várias peças (desligada por padrão)
        if (b.recado) ativ({ estado: 'aguardando', quem: 'sistema', texto: 'Você deixou um recado. O Claude vai ler.' }, 'Recado do usuário: ' + String(b.recado).slice(0, 80));
        if (b.recado) (s.recados ||= []).push({ em: new Date().toISOString(), de: 'usuario', texto: String(b.recado).slice(0, 2000) });
        s.atualizado = new Date().toISOString();
      });
      if (b.final) sincronizarDependentes(p.id).catch(() => {});   // quem reaproveitou fotos deste anúncio acompanha a mudança
      return json(res, 200, { ok: true });
    }
    if (req.method === 'GET' && (m = rota.match(/^\/api\/produto\/([^/]+)\/gemini-status$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const peca = String(new URL(req.url, 'http://x').searchParams.get('peca') || '').replace(/[^\w-]/g, '').slice(0, 40), st = estado()[p.id] || {}, dt = peca ? (st.detalhes?.pecas?.[peca] || {}) : (st.detalhes || {});
      return json(res, 200, { gemini: dt.gemini || null, bootId: BOOT });
    }
    // textos da etapa Detalhes escritos pelo Gemini (grava em estado.detalhes.texto; o usuário revisa e aprova como antes)
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/detalhes-gemini$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      if (!GEMINI_KEY) return json(res, 400, { erro: 'Sem GEMINI_API_KEY no .env do site (pasta correcao-fotos-antigas). Cole a chave e reinicie o servidor.' });
      const b = await corpo(req); const cache = ler(`produtos/${p.id}.json`, null); const st = estado()[p.id] || {};
      if (!cache || !cache.descricao) return json(res, 400, { erro: 'Este anúncio ainda não tem a descrição baixada (etapa Fotos).' });
      const peca = String(b.peca || '').replace(/[^\w-]/g, '').slice(0, 40), pecaNome = String(b.pecaNome || '').slice(0, 80), dtAtual = peca ? (st.detalhes?.pecas?.[peca] || {}) : (st.detalhes || {});
      const pedidos = String(b.pedidos ?? dtAtual.pedidos ?? '').split(/\r?\n/).map((x) => x.trim()).filter(Boolean).slice(0, 8);
      const id = st.ident || {};
      const partes = [{ text: [
        `PRODUTO (ref. ${p.ref}): ${cache.meta?.titulo_site || p.nome}`,
        ...(peca ? [`ATENÇÃO: este anúncio é um KIT com produtos diferentes. Escreva os textos SOMENTE da peça "${pecaNome || peca}" (use as medidas e características dela na descrição); ignore as outras peças do kit.`] : []),
        `IDENTIFICAÇÃO (etapa 2): tipo=${id.tipo || '?'}; modelo=${id.modelo || '?'}; base=${id.base || '?'}; tecido=${id.tecido || '?'}${id.cor ? '; cor=' + id.cor : ''}`,
        pedidos.length ? `DETALHES PEDIDOS PELO USUÁRIO (um por linha, nesta ordem):\n${pedidos.join('\n')}` : 'O usuário não pediu detalhes específicos: escolha os destaques mais fortes.',
        `DESCRIÇÃO DO ANÚNCIO:\n${String(cache.descricao).replace(/\s+\n/g, '\n').slice(0, 7000)}`,
      ].join('\n\n') }];
      // uma foto (frente 45°) para o Gemini conferir se a descrição bate com o produto; opcional
      try {
        const pasta = pastaDoProduto(p); const alvo = Object.entries(st.classes || {}).find(([, c]) => c && c.angulo === 'frente45');
        const arq = pasta && alvo && seguro(pasta, alvo[0]);
        if (!peca && arq && fs.existsSync(arq) && fs.statSync(arq).size <= 4e6) partes.push({ inline_data: { mime_type: MIME[path.extname(arq).toLowerCase()] || 'image/jpeg', data: fs.readFileSync(arq).toString('base64') } });
      } catch {}
      // roda em SEGUNDO PLANO e grava o andamento no estado (gerando / pronto / erro): a tela acompanha por /gemini-status e não depende de uma requisição aberta por minutos
      const marca = (g) => mexerEstado((e) => { const s = (e[p.id] ||= {}); const dt0 = (s.detalhes ||= {}); const dtx = peca ? ((dt0.pecas ||= {})[peca] ||= {}) : dt0; dtx.gemini = { ...(dtx.gemini || {}), ...g }; });
      const ant = dtAtual.gemini;
      if (ant && ant.status === 'gerando' && ant.boot === BOOT && Date.now() - Date.parse(ant.inicio) < 5 * 60000) return json(res, 409, { erro: 'O Gemini já está escrevendo os textos deste anúncio. Aguarde terminar.' });
      const inicio = new Date().toISOString(), t0g = Date.now(), logG = (m) => console.log(`[gemini ${new Date().toLocaleTimeString('pt-BR')}] ${p.ref}: ${m} (${Math.round((Date.now() - t0g) / 1000)}s)`);
      await marca({ status: 'gerando', inicio, boot: BOOT, fim: null, erro: '', modelo: GEMINI_MODEL });
      logG(`pedido recebido, ${pedidos.length} detalhe(s) pedido(s)${partes.length > 1 ? ', com foto' : ', sem foto'}`);
      (async () => {
        try {
          let r = null, j = {}, usado = GEMINI_MODEL, falhaRede = '';
          // modelo principal primeiro; se estiver sobrecarregado (503) ou fora do ar (404), tenta os de reserva
          const ESPERAS_G = [0, 5, 12, 25, 40, 60, 90];   // segundos de espera antes de cada rodada (total ~4 min)
          for (let rodada = 0; rodada < ESPERAS_G.length; rodada++) {   // 503 = pico de demanda: repete a lista inteira com espera crescente
          if (rodada) { logG(`todos sobrecarregados, nova tentativa em ${ESPERAS_G[rodada]}s`); await new Promise((ok) => setTimeout(ok, ESPERAS_G[rodada] * 1000)); }
          for (const modelo of [...new Set([GEMINI_MODEL, ...GEMINI_RESERVA])]) {
            try {
              r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(modelo)}:generateContent`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-goog-api-key': GEMINI_KEY }, body: JSON.stringify({ systemInstruction: { parts: [{ text: SISTEMA_DETALHES }] }, contents: [{ role: 'user', parts: partes }], generationConfig: { temperature: 0.3 } }), signal: AbortSignal.timeout(45000) });
              j = await r.json().catch(() => ({})); usado = modelo;
              logG(`${modelo} respondeu HTTP ${r.status}${r.ok ? '' : ' ' + String(j?.error?.message || '').slice(0, 90)}`);
              if (r.status !== 503 && r.status !== 404) break;
            } catch (e) { falhaRede = String(e.message || e); r = null; logG(`${modelo} falhou: ${falhaRede.slice(0, 90)}`); }
          }
          if (r && r.status !== 503 && r.status !== 404) break;
          }
          if (!r) throw new Error('Não consegui falar com o Gemini: ' + falhaRede);
          if (!r.ok) { const msg = String(j?.error?.message || '').slice(0, 300); throw new Error(r.status === 429 ? 'Limite do plano grátis do Gemini atingido. Espere um minuto e tente de novo.' : `O Gemini recusou o pedido (${r.status}). ${msg}`); }
          const texto = (j?.candidates?.[0]?.content?.parts || []).map((x) => x.text || '').join('').replace(/\*\*/g, '').trim();
          if (!texto) throw new Error('O Gemini não devolveu texto' + (j?.promptFeedback?.blockReason ? ' (bloqueado: ' + j.promptFeedback.blockReason + ')' : '') + '.');
          await mexerEstado((e) => {
            const s = (e[p.id] ||= {}); const dt0 = (s.detalhes ||= {}); const dt = peca ? ((dt0.pecas ||= {})[peca] ||= {}) : dt0;
            dt.pedidos = pedidos.join('\n'); dt.texto = texto; delete dt.texto_editado; dt.avisos = ''; dt.geradoPor = 'gemini:' + usado; dt.geradoEm = new Date().toISOString();
            dt.gemini = { ...(dt.gemini || {}), status: 'pronto', fim: new Date().toISOString(), erro: '', modelo: usado };
            if (s.etapas && s.etapas.detalhes === 'pedido') delete s.etapas.detalhes;
            s.atualizado = new Date().toISOString();
          });
          logG(`texto gravado (${usado})`);
          ativ({ estado: 'aguardando', quem: 'sistema', etapa: '4. Detalhes', produto: p.nome, texto: 'Textos dos detalhes gerados pelo Gemini. Revise e aprove.' }, `Detalhes (Gemini) gerados para ${p.ref}`);
        } catch (e) {
          logG('erro: ' + String(e.message || e).slice(0, 120));
          await marca({ status: 'erro', erro: String(e.message || e).slice(0, 400), fim: new Date().toISOString() }).catch(() => {});
        }
      })();
      return json(res, 200, { ok: true, iniciado: true });
    }
    // importar uma foto MESTRE aprovada (produção final) de outro anúncio para este: só copia um arquivo novo para _enviadas (grátis, nada é apagado nem sobrescrito)
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/importar-mestre$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const src = achar(String(b.srcId || '')); if (!src) return json(res, 400, { erro: 'anúncio de origem não existe' });
      const pa = pastaDoProduto(p), ps = pastaDoProduto(src), srcRel = String(b.srcRel || '');
      const arq = ps && seguro(ps, srcRel);
      if (!pa || !arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto de origem não encontrada' });
      if (!(estado()[src.id]?.final?.itens || []).some((i) => i.rel === srcRel)) return json(res, 400, { erro: 'essa foto não está na produção final do anúncio de origem' });
      const chave = `${src.id}|${srcRel}`, ja = (estado()[p.id]?.enviadas || []).find((x) => x.fonte === chave && fs.existsSync(path.join(pa, x.arquivo)));
      if (ja) return json(res, 200, { ok: true, rel: ja.arquivo, jaImportada: true });   // a mestre importada é só entrada da troca de base: fica oculta da lista de fotos do anúncio
      const dirE = path.join(pa, '_enviadas'); fs.mkdirSync(dirE, { recursive: true });
      const cor = String(b.cor || '').slice(0, 80), ext = path.extname(arq).toLowerCase() || '.jpg';
      const base = `mestre${src.ref}_${String(b.slot || 'foto').replace(/[^\w-]/g, '')}_${nomePasta(cor || 'sem-cor').replace(/ /g, '-')}`; let n = 1, nome;
      do { nome = `${base}_v${n++}${ext}`; } while (fs.existsSync(path.join(dirE, nome)));
      fs.copyFileSync(arq, path.join(dirE, nome), fs.constants.COPYFILE_EXCL);
      const rel = '_enviadas/' + nome;
      await mexerEstado((e) => { const st = (e[p.id] ||= {}); (st.enviadas ||= []).push({ arquivo: rel, cor, em: new Date().toISOString(), fonte: chave, deRef: src.ref, oculta: true }); });
      ativ({ quem: 'sistema', produto: p.nome }, `Foto mestre importada do anúncio ${src.ref}: ${nome}`);
      return json(res, 200, { ok: true, rel });
    }
    // mostra que cor a marcação na foto pegou (e onde), sem criar nada
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/base-amostra$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req), pasta = pastaDoProduto(p), a1 = pasta && seguro(pasta, String(b.foto || '')), x = Number(b.x), y = Number(b.y), temPonto = b.x !== undefined && b.x !== null && b.y !== undefined && b.y !== null;
      if (!a1 || !fs.existsSync(a1) || (temPonto && !(x >= 0 && x <= 1 && y >= 0 && y <= 1))) return json(res, 400, { erro: 'foto ou ponto inválido' });
      const r = await rodarPyJson([path.join(AQUI, 'trocar_cor_base.py'), '--ref-base', a1, ...(temPonto ? ['--ref-ponto', `${x},${y}`] : []), '--so-amostra'], 120000);
      return r.ok ? json(res, 200, r) : json(res, 422, { erro: r.erro || 'não deu para ler a cor' });
    }
    // ── máscara da base (editor): foto mestre, máscara (editada > automática; gera a automática se ainda não houver), salvar, voltar à automática, prévia ──
    if (req.method === 'GET' && rota === '/api/base-mascara/foto') {
      const a = mestreDaBase(String(u.searchParams.get('src') || ''), String(u.searchParams.get('tipo') || '')); if (!a) return json(res, 404, { erro: 'foto mestre não encontrada' });
      res.writeHead(200, { 'Content-Type': MIME[path.extname(a).toLowerCase()] || 'image/jpeg', 'Cache-Control': 'no-store' }); return res.end(fs.readFileSync(a));
    }
    if (req.method === 'GET' && rota === '/api/base-mascara') {
      const src = String(u.searchParams.get('src') || ''), tipo = String(u.searchParams.get('tipo') || ''), ed = caminhoMB(src, tipo), au = caminhoMB(src, tipo, true);
      let f = fs.existsSync(ed) ? ed : au;
      if (!fs.existsSync(f)) {
        const a = mestreDaBase(src, tipo); if (!a) return json(res, 404, { erro: 'foto mestre não encontrada' });
        fs.mkdirSync(MASC_BASE, { recursive: true });
        const r = await rodarPyJson([path.join(AQUI, 'trocar_cor_base.py'), '--mestre', a, '--so-mascara', au], 240000);
        if (!r.ok || !fs.existsSync(au)) return json(res, 422, { erro: r.erro || 'não consegui gerar a máscara automática' });
        f = au;
      }
      res.writeHead(200, { 'Content-Type': 'image/png', 'Cache-Control': 'no-store', 'X-Mascara': f === ed ? 'editada' : 'automatica' }); return res.end(fs.readFileSync(f));
    }
    if (req.method === 'GET' && rota === '/api/base-mascara/miniatura') {
      const src = String(u.searchParams.get('src') || ''), tipo = String(u.searchParams.get('tipo') || ''), ed = caminhoMB(src, tipo), au = caminhoMB(src, tipo, true); let mk = fs.existsSync(ed) ? ed : au;
      const a = mestreDaBase(src, tipo); if (!a) return json(res, 404, { erro: 'foto mestre não encontrada' });
      if (!fs.existsSync(mk)) {   // ainda não há máscara: gera a automática na hora (a mesma que o editor geraria), para a prévia sempre aparecer
        fs.mkdirSync(MASC_BASE, { recursive: true });
        const g = await rodarPyJson([path.join(AQUI, 'trocar_cor_base.py'), '--mestre', a, '--so-mascara', au], 240000);
        if (!g.ok || !fs.existsSync(au)) return json(res, 422, { erro: g.erro || 'não consegui gerar a máscara automática' });
        mk = au;
      }
      const saida = path.join(os.tmpdir(), `mini_base_${Date.now()}.jpg`);
      const r = await rodarPyJson([path.join(AQUI, 'trocar_cor_base.py'), '--mestre', a, '--mascara', mk, '--miniatura', saida], 60000);
      if (!r.ok || !fs.existsSync(saida)) return json(res, 422, { erro: r.erro || 'falhou' });
      const dados = fs.readFileSync(saida); try { fs.unlinkSync(saida); } catch {}
      res.writeHead(200, { 'Content-Type': 'image/jpeg', 'Cache-Control': 'no-store' }); return res.end(dados);
    }
    if (req.method === 'POST' && rota === '/api/base-mascara/salvar') {
      const src = String(u.searchParams.get('src') || ''), tipo = String(u.searchParams.get('tipo') || '');
      if (!mestreDaBase(src, tipo)) return json(res, 404, { erro: 'foto mestre não encontrada' });
      const partes = []; let n = 0; for await (const ch of req) { n += ch.length; if (n > 40e6) return json(res, 400, { erro: 'Arquivo maior que 40 MB.' }); partes.push(ch); }
      const dados = Buffer.concat(partes); if (dados.slice(1, 4).toString() !== 'PNG') return json(res, 400, { erro: 'Envie um PNG.' });
      const ed = caminhoMB(src, tipo); fs.mkdirSync(path.join(MASC_BASE, 'antigas'), { recursive: true });
      if (fs.existsSync(ed)) fs.copyFileSync(ed, path.join(MASC_BASE, 'antigas', path.basename(ed, '.png') + '_' + Date.now() + '.png'));
      fs.writeFileSync(ed, dados); return json(res, 200, { ok: true });
    }
    if (req.method === 'POST' && rota === '/api/base-mascara/automatica') {   // volta para a automática: a editada vai para "antigas" (nada é apagado)
      const b = await corpo(req), ed = caminhoMB(String(b.src || ''), String(b.tipo || ''));
      if (fs.existsSync(ed)) { fs.mkdirSync(path.join(MASC_BASE, 'antigas'), { recursive: true }); fs.renameSync(ed, path.join(MASC_BASE, 'antigas', path.basename(ed, '.png') + '_' + Date.now() + '.png')); }
      return json(res, 200, { ok: true });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/base-previa$/))) {   // prévia do dourado na foto mestre com a máscara atual (nada é gravado no produto)
      const p = achar(m[1]); const pasta = p && pastaDoProduto(p); if (!pasta) return json(res, 400, { erro: 'pasta do produto não baixada' });
      const b = await corpo(req), a = mestreDaBase(String(b.src || ''), String(b.tipo || '')); let aRef = seguro(pasta, String(b.refFoto || ''));
      if (b.usarBanco === true) { const bk = bancoDoProduto(ctxReuso(), p); if (!bk.tem) return json(res, 400, { erro: 'a cor desta base ainda não está no banco de bases' }); aRef = path.join(BANCO_DIR, bk.arquivo); if (Array.isArray(bk.ponto)) [b.refX, b.refY] = bk.ponto; }   // prévia com a cor do banco, sem pedir foto
      if (!a) return json(res, 404, { erro: 'foto mestre não encontrada' }); if (!aRef || !fs.existsSync(aRef)) return json(res, 400, { erro: 'escolha antes a foto com a cor da base' });
      const ed = caminhoMB(b.src, b.tipo), au = caminhoMB(b.src, b.tipo, true), mk = fs.existsSync(ed) ? ed : fs.existsSync(au) ? au : '';
      const temPonto = b.refX !== undefined && b.refX !== null && b.refY !== undefined && b.refY !== null;
      const saida = path.join(os.tmpdir(), `previa_base_${Date.now()}.jpg`);
      const r = await rodarPyJson([path.join(AQUI, 'trocar_cor_base.py'), '--mestre', a, '--ref-base', aRef, ...(temPonto ? ['--ref-ponto', `${Number(b.refX)},${Number(b.refY)}`] : []), ...(mk ? ['--mascara', mk] : []), '--entradas', a, '--saidas', saida], 240000);
      if (!r.ok || !fs.existsSync(saida)) return json(res, 422, { erro: r.erro || 'não consegui gerar a prévia' });
      const dados = fs.readFileSync(saida); try { fs.unlinkSync(saida); } catch {}
      return json(res, 200, { ok: true, imagem: 'data:image/jpeg;base64,' + dados.toString('base64') });
    }
    // ── banco de bases: lista, foto de cada cor e cadastro (copia a foto escolhida para data/banco_bases; nada é apagado) ──
    if (req.method === 'GET' && rota === '/api/banco-bases') {
      const b = lerBanco();
      return json(res, 200, { familias: Object.values(b).map((f) => ({ id: f.id, nome: f.nome, tipos: f.tipos, sugeridas: f.sugeridas, cores: Object.entries(f.cores).map(([cor, e]) => ({ cor, hex: e.hex, ponto: e.ponto, em: e.em, origem: e.origem || null, versoes: (e.versoes || []).length, foto: '/api/banco-bases/foto?arq=' + encodeURIComponent(e.arquivo) })) })) });
    }
    if (req.method === 'GET' && rota === '/api/banco-bases/foto') {
      const f = seguro(BANCO_DIR, String(u.searchParams.get('arq') || '')); if (!f || !fs.existsSync(f)) return json(res, 404, { erro: 'foto não encontrada' });
      res.writeHead(200, { 'Content-Type': MIME[path.extname(f).toLowerCase()] || 'image/jpeg', 'Cache-Control': 'no-store' }); return res.end(fs.readFileSync(f));
    }
    if (req.method === 'POST' && rota === '/api/banco-bases/amostra') {   // lê a cor da base numa foto enviada do computador (nada é gravado no banco)
      const b = await corpo(req), im = imagemDeDataUrl(b.imagem); if (!im) return json(res, 400, { erro: 'envie uma foto PNG, JPG ou WEBP' });
      const temPonto = b.x !== undefined && b.x !== null && b.y !== undefined && b.y !== null, x = Number(b.x), y = Number(b.y);
      if (temPonto && !(x >= 0 && x <= 1 && y >= 0 && y <= 1)) return json(res, 400, { erro: 'ponto inválido na foto' });
      const tmp = path.join(os.tmpdir(), `amostra_banco_${Date.now()}${im.ext}`); fs.writeFileSync(tmp, im.buf);
      try { const r = await rodarPyJson([path.join(AQUI, 'trocar_cor_base.py'), '--ref-base', tmp, ...(temPonto ? ['--ref-ponto', `${x},${y}`] : []), '--so-amostra'], 120000); return r.ok ? json(res, 200, r) : json(res, 422, { erro: r.erro || 'não deu para ler a cor' }); }
      finally { try { fs.unlinkSync(tmp); } catch {} }
    }
    if (req.method === 'POST' && rota === '/api/banco-bases/cor') {
      const b = await corpo(req); if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      const fam = String(b.familia || ''), cor = normCor(String(b.cor || '')).slice(0, 40);
      if (!FAMILIAS_BASE[fam]) return json(res, 400, { erro: 'família de base inválida' });
      if (!cor || /[\\/:*?"<>|]/.test(cor)) return json(res, 400, { erro: 'dê um nome simples para a cor (ex.: dourado, preto, castanho)' });
      const up = b.imagem ? imagemDeDataUrl(b.imagem) : null; if (b.imagem && !up) return json(res, 400, { erro: 'foto enviada inválida (PNG, JPG ou WEBP)' });
      const src = up ? null : achar(String(b.prodId || '')), pasta = src && pastaDoProduto(src), orig = pasta && seguro(pasta, String(b.foto || ''));
      if (!up && (!orig || !fs.existsSync(orig))) return json(res, 400, { erro: 'foto de origem não encontrada' });
      const temPonto = b.x !== undefined && b.x !== null && b.y !== undefined && b.y !== null, x = Number(b.x), y = Number(b.y);
      if (temPonto && !(x >= 0 && x <= 1 && y >= 0 && y <= 1)) return json(res, 400, { erro: 'ponto inválido na foto' });
      fs.mkdirSync(BANCO_DIR, { recursive: true });
      const ext = up ? up.ext : (path.extname(orig).toLowerCase() || '.jpg'); let n = 1, nome; do { nome = `${fam}__${nomePasta(cor).replace(/ /g, '-')}_v${n++}${ext}`; } while (fs.existsSync(path.join(BANCO_DIR, nome)));
      const dest = path.join(BANCO_DIR, nome); if (up) fs.writeFileSync(dest, up.buf, { flag: 'wx' }); else fs.copyFileSync(orig, dest, fs.constants.COPYFILE_EXCL);
      const r = await rodarPyJson([path.join(AQUI, 'trocar_cor_base.py'), '--ref-base', dest, ...(temPonto ? ['--ref-ponto', `${x},${y}`] : []), '--so-amostra'], 120000);
      if (!r.ok) return json(res, 422, { erro: r.erro || 'não consegui ler a cor da base nessa foto' });   // o arquivo copiado fica na pasta do banco (nada é apagado)
      const agora = new Date().toISOString(), todos = ler('banco_bases.json', { cores: {} }); todos.cores ||= {}; (todos.cores[fam] ||= {});
      const ant = todos.cores[fam][cor]; const versoes = [...(ant?.versoes || []), ...(ant ? [{ arquivo: ant.arquivo, hex: ant.hex, ponto: ant.ponto, em: ant.em, origem: ant.origem }] : [])];
      todos.cores[fam][cor] = { hex: r.hex, arquivo: nome, ponto: temPonto ? [x, y] : null, em: agora, origem: up ? { id: '', ref: 'foto enviada', foto: String(b.nomeArquivo || '').slice(0, 120) } : { id: src.id, ref: src.ref, foto: String(b.foto) }, versoes };
      gravar('banco_bases.json', todos);
      ativ({ quem: 'sistema', produto: src ? src.nome : 'Banco de bases' }, `Banco de bases: ${FAMILIAS_BASE[fam].nome} · ${cor} ${ant ? 'substituída' : 'cadastrada'} (${r.hex}) a partir ${src ? 'do ' + src.ref : 'de uma foto enviada'}`);
      return json(res, 200, { ok: true, hex: r.hex, arquivo: nome, substituiu: !!ant });
    }
    // MESMO produto com a base de outra cor: recolore só a base das fotos de frente/costas 45° de outro anúncio (molde da foto mestre de cada ângulo) e põe na produção final deste.
    // Local, sem créditos; só cria arquivos NOVOS em _final; as fotos do anúncio de origem não são tocadas.
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/base-outra-cor$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req), pasta = pastaDoProduto(p); if (!pasta) return json(res, 400, { erro: 'pasta do produto não baixada' });
      if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      // a cor da base vem de uma FOTO escolhida (e do ponto marcado na base dela), nunca do título
      // usarBanco: a foto e o ponto vêm da cor já cadastrada no banco de bases (família + cor deste anúncio)
      let aRef = seguro(pasta, String(b.refFoto || '')), rx = Number(b.refX), ry = Number(b.refY), temPonto = b.refX !== undefined && b.refX !== null && b.refY !== undefined && b.refY !== null;   // sem ponto: o detector acha os pés sozinho
      let refRotulo = String(b.refFoto || '');
      if (b.usarBanco === true) {
        const bk = bancoDoProduto(ctxReuso(), p); if (!bk.tem) return json(res, 400, { erro: `a cor "${bk.cor || 'da base'}" ainda não está no banco de bases${bk.familiaNome ? ' (' + bk.familiaNome + ')' : ''}` });
        aRef = path.join(BANCO_DIR, bk.arquivo); refRotulo = 'banco:' + bk.familia + '/' + bk.cor; temPonto = Array.isArray(bk.ponto); if (temPonto) { rx = bk.ponto[0]; ry = bk.ponto[1]; }
      }
      if (!aRef || !fs.existsSync(aRef)) return json(res, 400, { erro: 'escolha a foto com a cor da base desejada' });
      if (temPonto && !(rx >= 0 && rx <= 1 && ry >= 0 && ry <= 1)) return json(res, 400, { erro: 'ponto inválido na foto' });
      let hex = '';
      const c = ctxReuso(), op = baseOutraCor(c, p, construirFontes(c)).find((o) => o.srcId === b.origem);
      const antes = (estado()[p.id]?.baseCor || []).filter((x) => !x.substituida), refazer = b.refazer === true;   // refazer: troca só o que ESTA função criou antes (os arquivos antigos ficam na pasta)
      const feitoAntes = (i) => antes.find((x) => x.tipo === i.tipo && normCor(x.cor) === normCor(i.cor) && (x.comp || '') === (i.comp || ''));
      if (!op) return json(res, 400, { erro: 'não há anúncio de origem com a mesma composição (ou as peças do kit) e a base em outra cor' });
      const destDir = path.join(pasta, '_final'); fs.mkdirSync(destDir, { recursive: true });
      const novos = [], erros = []; const agora = new Date().toISOString();
      // anúncio inteiro com a mesma composição = 1 parte; kit = 1 parte por peça (cada uma vem do seu anúncio avulso)
      for (const parte of (op.partes || [{ ...op, comp: '' }])) {
        const src = achar(parte.srcId), pa = src && pastaDoProduto(src), rot = parte.rotulo ? parte.rotulo + ': ' : '';
        if (!pa) { erros.push(`${rot}pasta do anúncio de origem não encontrada`); continue; }
        for (const tipo of ['frente45', 'costas45']) {
          const soCores = Array.isArray(b.cores) && b.cores.length ? b.cores.map(normCor) : null;   // opcional: aplicar só em algumas cores de tecido (o resto continua "a criar")
          const lista = parte.itens.filter((i) => i.tipo === tipo && (!soCores || soCores.includes(normCor(i.cor))) && (!i.jaTem || (refazer && feitoAntes(i)))), mest = parte.mestres[tipo];
          if (!lista.length) continue;
          if (parte.self) {   // fotos próprias: cada foto é a sua própria mestra e tem a sua própria máscara (a cor principal usa a máscara do anúncio)
            for (const it of lista) {
              const ae = seguro(pa, it.rel); if (!ae || !fs.existsSync(ae)) { erros.push(`${it.cor} ${tipo}: foto não encontrada`); continue; }
              const base = `basecor${parte.srcRef}_${tipo}_${nomePasta(it.cor || 'sem-cor').replace(/ /g, '-')}`; let n = 1, nome; do { nome = `${base}_v${n++}.jpg`; } while (fs.existsSync(path.join(destDir, nome)));
              const sai1 = path.join(destDir, nome), mkEd1 = caminhoMB(it.mkSrc, tipo), mkAu1 = caminhoMB(it.mkSrc, tipo, true), mk1 = fs.existsSync(mkEd1) ? mkEd1 : fs.existsSync(mkAu1) ? mkAu1 : '';
              const r1 = await rodarPyJson([path.join(AQUI, 'trocar_cor_base_2x.py'), '--mestre', ae, '--ref-base', aRef, ...(temPonto ? ['--ref-ponto', `${rx},${ry}`] : []), ...(mk1 ? ['--mascara', mk1] : []), '--entradas', ae, '--saidas', sai1], 240000);
              if (r1.hex) hex = r1.hex;
              if (!r1.ok) { erros.push(`${it.cor} ${tipo}: ${r1.erro || 'falhou'}`); continue; }
              for (const av of (r1.avisos || [])) erros.push(`${it.cor}: ${av}`);
              if (fs.existsSync(sai1)) novos.push({ rel: '_final/' + nome, tipo, cor: it.cor, srcRel: it.rel, srcId: it.mkSrc, modo: r1.modo });
            }
            continue;
          }
          if (!mest) { erros.push(`${rot}${tipo === 'frente45' ? 'Frente' : 'Costas'} 45°: sem a foto da cor-base (${parte.corBase || 'não definida'}) para tirar o molde da base`); continue; }
          const am = seguro(pa, mest), ents = [], sais = [], metas = [];
          if (!am || !fs.existsSync(am)) { erros.push(`${rot}${tipo}: foto mestre não encontrada`); continue; }
          for (const it of lista) {
            const ae = seguro(pa, it.rel); if (!ae || !fs.existsSync(ae)) continue;
            const base = `basecor${parte.srcRef}_${parte.comp ? parte.comp + '_' : ''}${tipo}_${nomePasta(it.cor || 'sem-cor').replace(/ /g, '-')}`; let n = 1, nome; do { nome = `${base}_v${n++}.jpg`; } while (fs.existsSync(path.join(destDir, nome)));
            ents.push(ae); sais.push(path.join(destDir, nome)); metas.push({ rel: '_final/' + nome, tipo, cor: it.cor, srcRel: it.rel, ...(parte.comp ? { comp: parte.comp } : {}), srcId: parte.srcId });
          }
          if (!ents.length) continue;
          const mkEd = caminhoMB(parte.srcId, tipo), mkAu = caminhoMB(parte.srcId, tipo, true), mk = fs.existsSync(mkEd) ? mkEd : fs.existsSync(mkAu) ? mkAu : '';   // a mesma máscara que você vê no editor
          const r = await rodarPyJson([path.join(AQUI, 'trocar_cor_base_2x.py'), '--mestre', am, '--ref-base', aRef, ...(temPonto ? ['--ref-ponto', `${rx},${ry}`] : []), ...(mk ? ['--mascara', mk] : []), '--entradas', ...ents, '--saidas', ...sais], 240000);
          if (r.hex) hex = r.hex;
          if (!r.ok) { erros.push(`${rot}${r.erro || 'falhou'}`); continue; }
          for (const av of (r.avisos || [])) erros.push(`${rot}${av}`);
          for (const mt of metas) if (fs.existsSync(path.join(pasta, mt.rel))) novos.push({ ...mt, modo: r.modo });   // foto que o script pulou (base fora do lugar) não entra
        }
      }
      if (!novos.length) return json(res, 422, { erro: erros.join(' · ') || 'nada a fazer: as fotos já estão na produção final' });
      await mexerEstado((e) => {
        const s = (e[p.id] ||= {}); let fin = s.final?.itens || []; const sai = [];
        if (refazer) for (const x of novos) { const ant = feitoAntes(x); if (ant) { sai.push(ant.rel); const reg = (s.baseCor || []).find((y) => y.rel === ant.rel); if (reg) reg.substituida = true; } }
        fin = fin.filter((i) => !sai.includes(i.rel));
        s.final = { ...(s.final || {}), removidos: [...new Set([...(s.final?.removidos || []), ...sai])], itens: [...fin, ...novos.map((x) => ({ rel: x.rel, tipo: x.tipo, cor: x.cor, ...(x.comp ? { comp: x.comp } : {}) }))].slice(0, 200) };
        (s.baseCor ||= []).push(...novos.map((x) => ({ ...x, de: x.srcId || op.srcId, hex, refFoto: refRotulo, refPonto: temPonto ? [rx, ry] : 'auto', em: agora })));
      });
      ativ({ estado: 'aguardando', quem: 'sistema', produto: p.nome, texto: `${novos.length} imagem(ns) com a base trocada de cor foram para a produção final.` }, `Base de outra cor: ${p.ref} a partir do ${op.srcRef}${op.partes ? ' (por peça)' : ''} (${novos.length} imagens, ${hex})${erros.length ? ' · ' + erros.join(' · ') : ''}`);
      return json(res, 200, { ok: true, criadas: novos.length, erros });
    }
    // iguala a cor da base do resultado da troca de base à da imagem de referência (local, sem créditos); grava um arquivo NOVO ao lado do original
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/igualar-base$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req), pasta = pastaDoProduto(p); if (!pasta) return json(res, 400, { erro: 'pasta do produto não baixada' });
      const run = ((estado()[p.id] || {}).runs || []).find((r) => r.runId === b.runId && r.fluxo === 'troca_base' && r.status === 'pronto');
      if (!run || !run.ref) return json(res, 400, { erro: 'resultado da troca de base não encontrado' });
      const nomeArq = String(b.arquivo || ''); if (!(run.arquivos || []).includes(nomeArq)) return json(res, 400, { erro: 'arquivo não é deste resultado' });
      const ar = seguro(path.join(pasta, '_novas'), nomeArq), aref = seguro(pasta, String(run.ref));
      if (!ar || !fs.existsSync(ar) || !aref || !fs.existsSync(aref)) return json(res, 400, { erro: 'imagem não encontrada' });
      const dir = path.join(pasta, '_novas'); let n = 1, nome; const raiz = nomeArq.replace(/\.\w+$/, '');
      do { nome = `${raiz}_corigual${n > 1 ? '_v' + n : ''}.png`; n++; } while (fs.existsSync(path.join(dir, nome)));
      const saida = path.join(dir, nome);
      const r = await new Promise((ok) => { const py = spawn(RECOLOR_PY, [path.join(AQUI, 'igualar_base.py'), '--resultado', ar, '--ref', aref, '--saida', saida], { cwd: RECOLOR_DIR, env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, windowsHide: true }); let o = '', er = ''; py.stdout.on('data', (d) => (o += d)); py.stderr.on('data', (d) => (er += d)); const t = setTimeout(() => py.kill(), 60000); py.on('close', () => { clearTimeout(t); let j = null; try { j = JSON.parse((o.trim().split('\n').pop()) || '{}'); } catch {} if (!j || (!j.ok && !j.erro)) { try { j = JSON.parse((er.trim().split('\n').pop()) || '{}'); } catch {} } ok(j || { erro: 'falhou: ' + er.slice(-200) }); }); py.on('error', (e) => ok({ erro: String(e.message || e) })); });
      if (!r.ok) return json(res, 422, { erro: r.erro || 'não foi possível igualar a cor' });
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); s.runs = (s.runs || []).map((x) => x.runId === run.runId ? { ...x, arquivos: [...(x.arquivos || []), nome], igualadas: { ...(x.igualadas || {}), [nome]: { de: nomeArq, cor: r.para, em: new Date().toISOString() } } } : x); });
      ativ({ quem: 'sistema', produto: p.nome }, `Cor da base igualada (${r.de} → ${r.para}): ${nome}`);
      return json(res, 200, { ok: true, arquivo: nome, de: r.de, para: r.para });
    }
    // troca de base: a foto real (mestre) + a imagem com a base desejada (ref_base) vão ao flow; o resultado entra como frente/costas 45° em _novas
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/troca-base$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p);
      if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      const am = seguro(pasta, String(b.foto || '')), ar = seguro(pasta, String(b.ref || ''));
      if (!am || !fs.existsSync(am)) return json(res, 400, { erro: 'foto mestre inválida' });
      if (!ar || !fs.existsSync(ar)) return json(res, 400, { erro: 'imagem da base inválida' });
      if (am === ar) return json(res, 400, { erro: 'A foto mestre e a imagem da base são a mesma.' });
      const alvo = b.alvo === 'costas' ? 'costas45' : 'frente45';
      const url = (a) => `data:${MIME[path.extname(a).toLowerCase()] || 'image/jpeg'};base64,${fs.readFileSync(a).toString('base64')}`;
      const custo = custoFlow('troca_base');
      const dir = path.dirname(String(b.foto)); const cor = typeof b.cor === 'string' ? b.cor : (dir === '.' ? '' : dir);
      // espelhar a base desejada: só a cópia enviada ao flow é espelhada (o arquivo original não muda). A referência fica do mesmo lado da foto mestre e o gerador não precisa adivinhar o lado que não vê.
      let refUrl = url(ar); const espelhar = b.espelhar === true;
      if (espelhar) {
        const tmpE = path.join(os.tmpdir(), `espelho_${Date.now()}.jpg`);
        const okE = await new Promise((fim) => { const pr = spawn(RECOLOR_PY, [path.join(AQUI, 'espelhar_imagem.py'), ar, tmpE], { env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, windowsHide: true }); pr.on('close', (code) => fim(code === 0)); pr.on('error', () => fim(false)); });
        if (!okE || !fs.existsSync(tmpE)) return json(res, 500, { erro: 'não consegui espelhar a imagem da base' });
        refUrl = 'data:image/jpeg;base64,' + fs.readFileSync(tmpE).toString('base64'); try { fs.unlinkSync(tmpE); } catch {}
      }
      const tb = await entradasTrocaBase();
      const runId = await magnificRodar({ [tb.mestre]: [url(am)], [tb.ref]: [refUrl] }, FLOW_TROCA_BASE);
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); (s.runs ||= []).push({ runId, foto: b.foto, ref: b.ref, cor, alvo, em: new Date().toISOString(), status: 'rodando', custo, base: 'Troca de base', fluxo: 'troca_base', ...(espelhar ? { espelhada: true } : {}) }); });
      const cred = ler('creditos.json', { runs: 0, creditos: 0 }); cred.runs++; cred.creditos += custo; gravar('creditos.json', cred);
      ativ({ estado: 'trabalhando', quem: 'sistema', etapa: ETAPA_ALVO[alvo], produto: p.nome, texto: `Flow da Magnific trocando a base (${ROTULO_ALVO[alvo]})...`, progresso: null }, `Troca de base iniciada (${alvo}), run ${runId.slice(0, 8)}, ~${custo} créditos`);
      acompanhar(p.id, runId, alvo, cor, '_base');
      return json(res, 200, { ok: true, runId });
    }
    if (req.method === 'GET' && (m = rota.match(/^\/api\/produto\/([^/]+)\/ambiente-prompt$/))) { const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' }); const q = new URL(req.url, 'http://x').searchParams; return json(res, 200, promptAmbienteUnico(p, q.get('foto') || '', q.get('cena') || '', q.get('tipo') ? { tipo: q.get('tipo'), qtd: q.get('qtd') } : null)); }
    if (req.method === 'GET' && (m = rota.match(/^\/api\/produto\/([^/]+)\/ambiente-meta$/))) { const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' }); return json(res, 200, metaAmbienteTexto(p, new URL(req.url, 'http://x').searchParams.get('foto') || '')); }
    if (req.method === 'GET' && rota === '/api/prompts-flow-aberto') { const o = ler('prompts_flow_aberto.json', {}); delete o._nota; return json(res, 200, o); }
    // MESMA estrutura, OUTRO tecido: manda para o flow aberto a foto de frente/costas do anúncio de origem com o prompt do tecido desta demanda, uma execução por cor e ângulo. Gasta créditos, só com a confirmação.
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/tecido-outro$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      const receita = ler('prompts_flow_aberto.json', {})[String(b.tecido || '')]; if (!receita || !receita.texto) return json(res, 400, { erro: 'receita de tecido não encontrada' });
      const c = ctxReuso(), op = tecidoOutro(c, p, construirFontes(c)).find((o) => o.srcId === b.origem); if (!op) return json(res, 400, { erro: 'não há anúncio de origem com a mesma estrutura e outro tecido' });
      const src = achar(op.srcId), pa = src && pastaDoProduto(src), pasta = pastaDoProduto(p); if (!pa || !pasta) return json(res, 400, { erro: 'pasta do produto ou da origem não baixada' });
      // nunca "tudo de uma vez": o usuário escolhe as fotos; mais de uma só depois de um teste aprovado
      if (!Array.isArray(b.itens) || !b.itens.length) return json(res, 400, { erro: 'escolha as fotos a enviar' });
      const so = new Set(b.itens.map((x) => `${normCor(x.cor)}|${x.tipo}`)), ovs = new Map(b.itens.filter((x) => typeof x.origemLocal === 'string' && x.origemLocal.startsWith('_enviadas/')).map((x) => [`${normCor(x.cor)}|${x.tipo}`, x.origemLocal]));   // foto de origem escolhida pelo usuário (enviada do computador para a pasta deste anúncio)
      const lista = op.itens.filter((i) => !i.jaTem && so.has(`${normCor(i.cor)}|${i.tipo}`)).slice(0, 40); if (!lista.length) return json(res, 422, { erro: 'nada a fazer: essas fotos já foram criadas' });
      const texto = typeof b.texto === 'string' && b.texto.trim() ? b.texto.trim().slice(0, 8000) : receita.texto;   // prompt sem {COR} é aceito: a cor já vem escrita no texto (ex.: o prompt antigo do bouclê)
      const apr = op.config && op.config.aprovado;
      if (lista.length > 1 && !apr) return json(res, 400, { erro: 'faça um teste com UMA foto e aprove o resultado antes de enviar várias' });
      if (lista.length > 1 && apr.texto !== texto) return json(res, 400, { erro: 'o prompt foi alterado depois da aprovação: teste de novo com uma foto' });
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); const t = ((s.tecidoOutro ||= {})[op.srcId] ||= {}); t.texto = texto; t.versao = receita.versao || 0; });
      const custo = custos().gasto.flow_aberto, erros = []; let feitas = 0;
      for (const it of lista) {
        try {
          const ov = ovs.get(`${normCor(it.cor)}|${it.tipo}`), arq = ov ? seguro(pasta, ov) : seguro(pa, it.rel); if (!arq || !fs.existsSync(arq)) { erros.push(`${it.cor} ${it.tipo}: foto de origem não encontrada`); continue; }
          const prompt = texto.split('{COR}').join((receita.cores || {})[it.cor] || it.cor).split('{GRAO}').join(((receita.graos || {})[it.cor]) || (receita.graos || {}).padrao || ''), mime = MIME[path.extname(arq).toLowerCase()] || 'image/jpeg', rotulo = `${op.para} · ${it.cor}`.slice(0, 80);
          const runId = await magnificRodar({ [FLOW_ABERTO_IMG]: [`data:${mime};base64,${fs.readFileSync(arq).toString('base64')}`], [FLOW_ABERTO_PROMPT]: prompt }, FLOW_ABERTO);
          await mexerEstado((e) => { const s = (e[p.id] ||= {}); (s.runs ||= []).push({ runId, foto: ov || it.rel, cor: it.cor, alvo: it.tipo, em: new Date().toISOString(), status: 'rodando', custo, base: rotulo, tecido: rotulo, fluxo: 'flow_aberto', prompt, textoBase: texto, origem: ov ? { enviada: ov } : { id: op.srcId, ref: op.srcRef, srcCor: it.srcCor } }); });
          acompanhar(p.id, runId, it.tipo, it.cor, '_aberto'); feitas++;
        } catch (e) { erros.push(`${it.cor} ${it.tipo}: ${e.message || e}`); }
      }
      ativ({ estado: 'trabalhando', quem: 'sistema', produto: p.nome, texto: `Flow aberto trocando o tecido (${op.de} → ${op.para}) em ${feitas} foto(s)...`, progresso: null }, `Tecido de outro anúncio: ${p.ref} a partir do ${op.srcRef} (${feitas} execuções, ~${feitas * custo} créditos)${erros.length ? ' · ' + erros.join(' · ') : ''}`);
      return json(res, feitas ? 200 : 502, { ok: feitas > 0, iniciadas: feitas, creditos: feitas * custo, erros });
    }
    // aprova (ou desfaz a aprovação de) o teste: só depois disso o envio em lote é liberado. Não gasta créditos.
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/tecido-outro\/aprovar$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req), origem = String(b.origem || '');
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); const t = ((s.tecidoOutro ||= {})[origem] ||= {});
        if (b.desfazer) delete t.aprovado; else { const r = (s.runs || []).find((x) => x.runId === b.runId && x.fluxo === 'flow_aberto' && x.status === 'pronto'); if (r) t.aprovado = { runId: r.runId, cor: r.cor, alvo: r.alvo, texto: r.textoBase || '', em: new Date().toISOString() }; } });
      return json(res, 200, { ok: true });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/flow-aberto$/))) {   // qualquer receita: foto do produto + prompt. Só roda com a confirmação dos créditos
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p);
      if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      const arq = seguro(pasta, String(b.foto || '')); if (!arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto inválida' });
      const prompt = String(b.prompt || '').trim().slice(0, 8000); if (prompt.length < 20) return json(res, 400, { erro: 'prompt vazio' });
      const alvo = b.alvo === 'costas' || b.alvo === 'costas45' ? 'costas45' : b.alvo === 'ambiente' ? 'ambiente' : 'frente45';
      const custo = custos().gasto.flow_aberto; const mime = MIME[path.extname(arq).toLowerCase()] || 'image/jpeg';
      const dir = path.dirname(String(b.foto)); const cor = typeof b.cor === 'string' ? b.cor : (dir === '.' ? '' : dir);
      const runId = await magnificRodar({ [FLOW_ABERTO_IMG]: [`data:${mime};base64,${fs.readFileSync(arq).toString('base64')}`], [FLOW_ABERTO_PROMPT]: prompt }, FLOW_ABERTO);
      const rotulo = String(b.rotulo || 'Flow aberto').slice(0, 80);
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); (s.runs ||= []).push({ runId, foto: b.foto, cor, alvo, em: new Date().toISOString(), status: 'rodando', custo, base: rotulo, tecido: rotulo, fluxo: 'flow_aberto', prompt }); });
      ativ({ estado: 'trabalhando', quem: 'sistema', etapa: ETAPA_ALVO[alvo], produto: p.nome, texto: `Flow aberto (${rotulo}) gerando ${ROTULO_ALVO[alvo]}...`, progresso: null }, `Flow aberto iniciado (${rotulo}, ${alvo}), run ${runId.slice(0, 8)}, ~${custo} créditos`);
      acompanhar(p.id, runId, alvo, cor, '_aberto');
      return json(res, 200, { ok: true, runId });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/flow$/))) {
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p);
      if (b.confirmo !== true) return json(res, 400, { erro: 'sem confirmação do usuário' });
      const arq = seguro(pasta, String(b.foto || '')); if (!arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto inválida' });
      const alvo = b.alvo === 'costas' ? 'costas45' : b.alvo === 'ambiente' ? 'ambiente' : 'frente45';
      const buf = fs.readFileSync(arq); const mime = MIME[path.extname(arq).toLowerCase()] || 'image/jpeg';
      if (alvo === 'costas45' && !FLOW_COSTAS) return json(res, 400, { erro: 'Flow de costas não configurado. Crie MAGNIFIC_FLOW_ID_COSTAS (e, se o nome da entrada for outro, MAGNIFIC_FLOW_ENTRADA_COSTAS) no .env do gerador de imagens.' });
      let [flowId, entrada, custo] = alvo === 'costas45' ? [FLOW_COSTAS, FLOW_ENTRADA_COSTAS, CUSTO] : alvo === 'ambiente' ? [FLOW_AMBIENTE, FLOW_ENTRADA_AMBIENTE, custoFlow('ambiente', false)] : [FLOW_MELHORIA, FLOW_ENTRADA, CUSTO];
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
      const dataUrl = `data:${mime};base64,${buf.toString('base64')}`; let entradas = { [entrada]: alvo === 'ambiente' ? dataUrl : [dataUrl] }; if (textoEntrada) entradas[textoEntrada] = tecidoTexto;
      // ambiente com agente: o app manda foto + meta-prompt (editável na tela; vazio = o padrão do banco com as peças e o tecido do anúncio)
      let fluxoAmb = '', metaTxt = '', metaVer = 0;
      let extraRun = {};
      const pu = alvo === 'ambiente' && b.modo !== 'agente' && b.modo !== 'antigo' ? promptAmbienteUnico(p, b.foto, b.cena) : { ativo: false };
      if (pu.ativo) {   // prompt único: flow aberto (imagem + prompt), 2K; o texto pode ter sido editado na tela
        const txt = (typeof b.prompt === 'string' && b.prompt.trim().length >= 40 ? b.prompt.trim() : pu.texto).slice(0, 8000);
        flowId = FLOW_ABERTO; custo = custos().gasto.flow_aberto; entradas = { [FLOW_ABERTO_IMG]: [dataUrl], [FLOW_ABERTO_PROMPT]: txt };
        extraRun = { fluxo: 'flow_aberto', prompt: txt, promptModelo: pu.versao, promptCena: pu.cena, tecido: 'prompt único v' + pu.versao };
      } else if (alvo === 'ambiente' && FLOW_AMBIENTE_META && b.modo !== 'antigo') {
        const mt = metaAmbienteTexto(p, b.foto); if (!mt.texto) return json(res, 400, { erro: 'Falta o meta-prompt do ambiente (data/prompts_ambiente_meta.json).' });
        metaTxt = (typeof b.meta_prompt === 'string' && b.meta_prompt.trim() ? b.meta_prompt.trim() : mt.texto).slice(0, 12000); metaVer = mt.versao; fluxoAmb = 'ambiente_meta';
        flowId = FLOW_AMBIENTE_META; custo = mt.custo; entradas = { [ENTRADA_AMB_FOTO]: [dataUrl], [ENTRADA_AMB_META]: metaTxt };
      }
      const runId = await magnificRodar(entradas, flowId);
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); (s.runs ||= []).push({ runId, foto: b.foto, cor, alvo, em: new Date().toISOString(), status: 'rodando', custo, ...(tecidoTexto ? { tecido: String(b.tecido_nome || 'tecido trocado').slice(0, 80) } : {}), ...(fluxoAmb ? { fluxo: fluxoAmb, metaPrompt: metaTxt, metaVersao: metaVer } : {}), ...extraRun }); });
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
      const tomIgual = !!(estado()[p.id] || {}).tomIgual;   // opção do anúncio; sem ela a troca de cor funciona como sempre
      const luzReal = !!(estado()[p.id] || {}).luzReal;     // opção do anúncio: curva em dois lados (o sol não passa do claro do tecido real)
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); for (const c of cores) (s.runs ||= []).push({ runId: c.runId, foto: b.foto, cor: c.cor, alvo, em: agora, status: 'rodando', custo: 0, tecido: 'recolor · ' + c.banco, ...(tomIgual ? { tomIgual: true } : {}), ...(luzReal ? { luzReal: true } : {}) }); });
      rodarRecolor(p.id, { foto: String(b.foto), alvo, tecido, base, cores, tomIgual, luzReal });
      return json(res, 200, { ok: true, runs: cores.map((c) => c.runId) });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/kit-misto(\/plano)?$/))) {   // kit com produtos diferentes (ex.: 1 namoradeira + 2 poltronas), a partir das fotos prontas de outros anúncios
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p); if (!pasta) return json(res, 400, { erro: 'produto não baixado' });
      if (!fs.existsSync(RECOLOR_PY)) return json(res, 400, { erro: 'Não achei o Python da ferramenta de recolor (recolor-estofado/.venv).' });
      const c = ctxReuso(), r = calcularReuso(c, p, construirFontes(c));
      if (!r.alvo.misto) return json(res, 400, { erro: 'Este anúncio não é um kit de produtos diferentes.' });
      const cor = String(b.cor || ''); const total = r.alvo.comp.reduce((t, x) => t + x.qtd, 0);
      if (![2, 3, 4, 6, 8].includes(total)) return json(res, 400, { erro: `O kit tem ${total} peças e não há layout para isso (use 2, 3, 4, 6 ou 8).` });
      // uma foto de frente por componente, na cor pedida (as fotos vêm da produção final dos outros anúncios, nunca do cliente)
      const pecasFotos = fotosDasPecas(p, r);
      const fotoDe = (tipo) => { const it = pecasFotos.find((x) => x.slot === 'frente45' && x.comp === tipo && normCor(x.cor) === normCor(cor)); return it ? it.arq : null; };
      const tiposDoKit = r.alvo.comp.map((x) => x.tipo);
      const faltando = r.alvo.comp.filter((x) => !fotoDe(x.tipo)).map((x) => x.rotulo);
      if (faltando.length) return json(res, 400, { erro: `Falta a foto de frente 45° de ${faltando.join(' e ')} na cor ${cor || '(única)'}.` });
      const est = estado()[p.id] || {}, salvo = est.kitMisto || {};
      const dsp = dispEscolhida(est, b);
      // quem vai em cada posição: a escolha do pedido/salva (um tipo por posição) ou, no padrão, a ordem do título; no layout de 3 o tipo com mais peças vai nas duas de cima (2+1) ou o tipo único na célula larga de cima (1+2)
      const ordem = [...r.alvo.comp]; if (total === 3) ordem.sort((x, y) => dsp[3] === '1+2' ? x.qtd - y.qtd : y.qtd - x.qtd);
      const padrao = ordem.flatMap((x) => Array.from({ length: x.qtd }, () => x.tipo));
      const pedido = Array.isArray(b.slots) ? b.slots : salvo.slots;
      const slots = Array.isArray(pedido) && pedido.length === total && pedido.every((t) => tiposDoKit.includes(t)) ? pedido.map(String) : padrao;
      const fotos = slots.map(fotoDe);
      // altura real (cm) de cada componente, lida da descrição ("Dimensões da Poltrona: ... Altura total: 82 cm"): mantém a proporção entre os produtos no kit
      const desc = String(ler(`produtos/${p.id}.json`, null)?.descricao || '').replace(/\uFFFD/g, '').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
      const medida = (tipo, campo) => { const nome = { sofa: 'namoradeira|sofa', poltrona: 'poltrona', puff: 'puff|banqueta' }[tipo]; const m = nome && desc.match(new RegExp(String.raw`Dimens\w*\s+d\w*\s+(?:sof\w*\s+)?(?:${nome})[^\n]*\n[\s\S]{0,260}?${campo} total:\s*(\d{2,3})`, 'i')); return m ? Number(m[1]) : 0; };
      const dimDe = (tipo) => [medida(tipo, 'Altura'), medida(tipo, 'Largura'), medida(tipo, 'Profundidade')];
      const dims = slots.map(dimDe);
      const dimArgs = dims.every((d) => d[0] > 0) ? dims.flatMap((d) => ['--dim', d.join(',')]) : [];
      const base = ['--misto', '--layout', String(total), ...fotos.flatMap((f) => ['--foto', f]), ...dimArgs];
      if (m[2]) {   // só o plano do editor manual: miniaturas e caixas do encaixe automático (não grava nada, não entra no histórico)
        const o = await planoPy([...base, '--disp', dispArg(dsp)]);
        return json(res, o.erro ? 400 : 200, o.erro ? { erro: o.erro } : { ok: true, slots, pecas: o.pecas });
      }
      // ajuste manual (centro e escala de cada peça): do pedido ou o salvo no anúncio; só vale se tiver uma entrada por posição
      const pm = b.manual !== undefined ? b.manual : salvo.manual;
      const manual = Array.isArray(pm) && pm.length === total && pm.every((t) => t && [t.x, t.y, t.s].every((v) => Number.isFinite(Number(v)))) ? pm.map((t) => ({ x: Math.min(1.2, Math.max(-.2, Number(t.x))), y: Math.min(1.2, Math.max(-.2, Number(t.y))), s: Math.min(4, Math.max(.25, Number(t.s))) })) : null;
      const runId = 'kt' + Date.now().toString(36) + 'm' + Math.random().toString(36).slice(2, 5);
      const descricao = r.alvo.comp.map((x) => x.rotulo).join(' + ');
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); (s.runs ||= []).push({ runId, foto: descricao, cor, alvo: 'kit', kit: 'misto', disp: dsp[total], ...(manual ? { manual: true } : {}), ...(slots.join() !== padrao.join() ? { slots: slots.map((t) => (r.alvo.comp.find((x) => x.tipo === t) || {}).rotulo || t) } : {}), em: new Date().toISOString(), status: 'rodando', custo: 0 }); });
      rodarKit(p.id, { stem: 'misto-' + total, foto: '', cor, kits: [{ n: 'misto', runId }], disp: dispArg(dsp), args: [...base, ...(manual ? ['--manual', JSON.stringify(manual)] : [])] });
      return json(res, 200, { ok: true, runs: [runId] });
    }
    if (req.method === 'POST' && (m = rota.match(/^\/api\/produto\/([^/]+)\/kit(\/plano)?$/))) {   // gera kits 2/3/4/6/8 de uma foto de fundo infinito (local, sem crédito)
      const p = achar(m[1]); if (!p) return json(res, 404, { erro: 'produto não existe' });
      const b = await corpo(req); const pasta = pastaDoProduto(p); if (!pasta) return json(res, 400, { erro: 'produto não baixado' });
      if (!fs.existsSync(RECOLOR_PY)) return json(res, 400, { erro: 'Não achei o Python da ferramenta de recolor (recolor-estofado/.venv).' });
      if (!fs.existsSync(path.join(AQUI, '..', 'kit4-fundo-infinito', 'gerar_kits_cli.py')) && !ENV.CORRECAO_KIT4_DIR) return json(res, 400, { erro: 'Não achei o gerador de kits (kit4-fundo-infinito).' });
      const arq = seguro(pasta, String(b.foto || '')); if (!arq || !fs.existsSync(arq)) return json(res, 400, { erro: 'foto inválida' });
      if (m[2]) {   // plano do editor manual de um kit de N cópias da mesma foto
        const n = Number(b.n); if (![2, 3, 4, 6, 8].includes(n)) return json(res, 400, { erro: 'tamanho de kit inválido' });
        const o = await planoPy(['--misto', '--layout', String(n), ...Array.from({ length: n }, () => ['--foto', arq]).flat(), '--disp', dispArg(dispEscolhida(estado()[p.id], b))]);
        return json(res, o.erro ? 400 : 200, o.erro ? { erro: o.erro } : { ok: true, pecas: o.pecas });
      }
      const kits = [...new Set((Array.isArray(b.kits) ? b.kits : []).map(Number))].filter((n) => [2, 3, 4, 6, 8].includes(n)).sort((x, y) => x - y);
      if (!kits.length) return json(res, 400, { erro: 'Escolha ao menos um tamanho de kit (2, 3, 4, 6 ou 8).' });
      const cor = typeof b.cor === 'string' ? b.cor : ''; const agora = new Date().toISOString();
      const dsp = dispEscolhida(estado()[p.id], b);   // disposição escolhida (a do pedido ou a salva neste anúncio)
      const lista = kits.map((n, i) => ({ n, runId: 'kt' + Date.now().toString(36) + i + Math.random().toString(36).slice(2, 5) }));
      // ajuste manual (centro e escala de cada cópia) salvo no anúncio, por tamanho de kit; só vale com uma entrada por posição
      const salvoM = (estado()[p.id] || {}).kitManual || {}, manuais = {};
      for (const n of kits) { const v = salvoM[n]; if (Array.isArray(v) && v.length === n && v.every((t) => t && [t.x, t.y, t.s].every((x) => Number.isFinite(Number(x))))) manuais[n] = v.map((t) => ({ x: Math.min(1.2, Math.max(-.2, Number(t.x))), y: Math.min(1.2, Math.max(-.2, Number(t.y))), s: Math.min(4, Math.max(.25, Number(t.s))) })); }
      await mexerEstado((e) => { const s = (e[p.id] ||= {}); for (const k of lista) (s.runs ||= []).push({ runId: k.runId, foto: b.foto, cor, alvo: 'kit', kit: k.n, disp: dsp[k.n], ...(manuais[k.n] ? { manual: true } : {}), em: agora, status: 'rodando', custo: 0 }); });
      rodarKit(p.id, { foto: String(b.foto), cor, kits: lista, disp: dispArg(dsp), manualKits: manuais });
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
      await statusMasc(p.id, String(b.foto), { status: 'gerando', erro: '' }); mascaraMagnific(p.id, String(b.foto), b.dois_k === true);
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
    const f = seguro(PUB, rota === '/' ? 'index.html' : rota === '/teste' ? 'teste.html' : rota.slice(1));
    if (f && fs.existsSync(f) && fs.statSync(f).isFile()) { res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' }); return fs.createReadStream(f).pipe(res); }
    res.writeHead(404); res.end('não encontrado');
  } catch (e) { json(res, 500, { erro: String(e.message || e) }); }
});
// trabalhos locais (troca de cor, kits e máscara) morrem junto com o servidor; sem isto ficariam "rodando" para sempre e travariam os botões
mexerEstado((e) => {
  for (const s of Object.values(e)) {
    for (const r of s.runs || []) if (r.status === 'rodando' && !(r.custo > 0) && (String(r.tecido || '').startsWith('recolor') || r.alvo === 'kit')) { r.status = 'erro'; r.erro = 'Interrompido: o servidor foi reiniciado durante a troca. Gere de novo.'; }
    for (const x of s.enviadas || []) if (x.fonte && x.oculta === undefined) x.oculta = true;   // mestres importadas antes desta regra
    for (const m of Object.values(s.mascaras || {})) if (m.status === 'gerando') { m.status = 'erro'; m.erro = 'Interrompido: o servidor foi reiniciado. Gere a máscara de novo.'; }
  }
}).catch(() => {});
const SO_LOCAL = String(ENV.CORRECAO_REDE || '').toLowerCase() === 'local';   // rede desligada: o servidor só escuta neste computador
srv.listen(PORTA, SO_LOCAL ? '127.0.0.1' : undefined, () => {
  console.log(`Correção de Fotos Antigas em http://localhost:${PORTA}  (flow ${MAG_KEY ? 'configurado' : 'SEM chave'})`);
  if (SO_LOCAL) console.log('Rede local DESATIVADA: só abre neste computador.');
  else for (const ip of teste.enderecosRede()) console.log(teste.aberta ? `App aberto na rede local: http://${ip}:${PORTA}/` : `Aba de teste na rede: http://${ip}:${PORTA}/teste   (pela rede só essa aba abre)`);
  teste.retomar();
  mexerEstado((e) => { let n = 0; for (const s of Object.values(e)) { const mapa = new Map((s.baseCor || []).filter((b) => b.comp).map((b) => [b.rel, b.comp]));
    for (const i of s.final?.itens || []) if (!i.comp && mapa.has(i.rel)) { i.comp = mapa.get(i.rel); n++; } } if (n) console.log(`[migração] ${n} foto(s) da produção final passaram a guardar de qual peça são`); }).catch((er) => console.error('migração comp', er.message));
  // gerações do Magnific continuam lá mesmo com o servidor desligado: retoma o acompanhamento das que ficaram "rodando"
  for (const [pid, s] of Object.entries(estado())) for (const r of s.runs || []) {
    if (r.status === 'rodando' && r.runId && r.custo > 0 && r.alvo !== 'kit' && !String(r.tecido || '').startsWith('recolor')) {
      rodando.set(r.runId, { seg: 0 }); console.log('[retomado] run', r.runId, pid);
      acompanhar(pid, r.runId, r.alvo, r.cor || '', r.fluxo === 'troca_base' ? '_base' : '');
    }
  }
});
