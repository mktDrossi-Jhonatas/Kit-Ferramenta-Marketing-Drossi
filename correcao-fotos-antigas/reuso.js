// Reaproveitamento de fotos prontas: procura, na PRODUÇÃO FINAL de outros anúncios, as imagens do mesmo produto
// (mesmo modelo + tecido + base + cor). Não grava nada: só calcula o que existe e o que falta.
// Um anúncio de kit é decomposto em componentes (ex.: 1 Namoradeira + 2 Poltronas); cada componente busca as
// suas imagens (frente 45°, costas 45°, detalhe) no anúncio do produto avulso ou de um kit do mesmo tipo.
// O ambiente e o kit montado só servem quando a composição é a mesma (mesmo tipo e mesma quantidade).

export const ROTULO_SLOT = { frente45: 'frente 45°', costas45: 'costas 45°', ambiente: 'ambiente', detalhe: 'detalhe', kit: 'kit' };
const ROTULO_TIPO = { sofa: 'Namoradeira', poltrona: 'Poltrona', puff: 'Puff' };
const POR_COMPONENTE = ['frente45', 'costas45', 'detalhe'];

// minúsculas, sem acento e sem o caractere quebrado que vem da planilha
const sa = (t) => String(t || '').replace(/�/g, '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/\s+/g, ' ').trim();
const tipoDe = (w) => (/namoradeira|\bsofa/.test(w) ? 'sofa' : /poltrona/.test(w) ? 'poltrona' : /puff|banqueta/.test(w) ? 'puff' : '');
const CORES = ['azul marinho', 'marrom rato', 'off white', 'rosa bebe', 'bege', 'cinza', 'grafite', 'marrom', 'preto', 'preta', 'verde', 'rose', 'mostarda', 'terracota', 'terra', 'cappuccino', 'pistache', 'branco', 'whisky', 'menta', 'azul', 'amarelo', 'vermelho', 'creme'];
const BASE_COR = /(palito|madeira|ferro|aco|tubular|tubo|industrial|metalica|giratoria|fixa)(?: \w+){0,3}? (castanho|natural|dourad[oa]|preta|preto|pto|pta|cromad[oa]|champanhe)\b/;

export function composicao(p, titulo, ident) {
  const n = sa(titulo || p.nome);
  const doisTipos = /(namoradeira|\bsofa)/.test(n) && /poltronas?\b/.test(n);   // "Namoradeira e Poltrona": kit sem a palavra "kit"
  const kit = !!p.kit || /\bkit\b/.test(n) || doisTipos;
  if (!kit) return [{ tipo: tipoDe(n) || tipoDe(sa(ident?.tipo)) || 'poltrona', qtd: 1 }];
  const comp = {};
  for (const m of n.matchAll(/(\d+) ?(?:sofa )?(namoradeira|sofa|poltronas?|puffs?|banquetas?)/g)) { const t = tipoDe(m[2]); if (t) comp[t] = (comp[t] || 0) + Number(m[1]); }
  if (doisTipos) { comp.sofa ||= 1; comp.poltrona ||= 1; }   // a peça sem número ("Namoradeira e 2 Poltronas") vale 1
  if (!Object.keys(comp).length) comp[tipoDe(n) || 'poltrona'] = Number((n.match(/kit ?0?(\d)/) || [])[1]) || Number(ident?.qtd) || 2;
  return Object.entries(comp).map(([tipo, qtd]) => ({ tipo, qtd }));
}
// mesma cor com nomes diferentes entre anúncios (confirmado pelo usuário em 2026-11-23: Nozes = Whisky). Chaves já normalizadas (sa).
const GRUPOS_COR = [['nozes', 'whisky']];
const chavesDeCor = (cor) => { const k = sa(cor), g = GRUPOS_COR.find((x) => x.includes(k)); return g ? [k, ...g.filter((x) => x !== k)] : [k]; };
export const tecidoDe = (t) => { const n = sa(t); return /suede/.test(n) ? 'suede' : /corino/.test(n) ? 'corino' : /sint|\bpu\b|corano/.test(n) ? 'sintetico' : /linho/.test(n) ? 'linho' : /boucl/.test(n) ? 'boucle' : /veludo/.test(n) ? 'veludo' : ''; };
export const baseTipoDe = (t) => { const n = sa(t); return /girat/.test(n) ? 'giratoria' : /palito/.test(n) ? 'palito' : /tubular|\btubo\b/.test(n) ? 'tubular' : /industrial|metalic/.test(n) ? 'industrial' : /ferro/.test(n) ? 'ferro' : /madeira|\bmade\b|fixa/.test(n) ? 'madeira' : ''; };
// MARISA tem formatos que o nome genérico juntava em "industrial": armação ALTA (sobe pela lateral), base em X e a quadrada baixa. "Pé Aço" é o pé de ferro.
// A 36974 se chama "Fixa Base Dourada", mas a foto mostra a base quadrada de metal.
export const baseMarisa = (t) => { const n = sa(t); return /industrial alta/.test(n) ? 'industrial_alta' : /\bbase x\b|industrial x\b/.test(n) ? 'x' : /\bpe (de )?aco\b/.test(n) ? 'ferro' : /fixa base dourad/.test(n) ? 'industrial' : ''; };
export const baseCorDe = (t) => { const n = sa(t), m = n.match(BASE_COR); return m ? m[2].replace(/[ao]$/, 'o').replace(/^(preta|pto|pta)$/, "preto") : ''; };
// cor do tecido quando o anúncio é de uma cor só: a palavra de cor que sobra depois de tirar a frase da base ("pés palito castanho")
function corUnica(titulo) {
  const n = sa(titulo).replace(BASE_COR, ' ');
  return CORES.find((c) => new RegExp(`\\b${c}\\b`).test(n)) || '';
}
const iniciais = (s) => String(s || '').split(' ').map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');

// o título lido do site às vezes vem errado (ex.: "0.80 m" no lugar do nome do anúncio): só vale se parece nome de produto; senão usa o nome da planilha
export const tituloUtil = (t) => { const x = String(t || '').replace(/\s+/g, ' ').trim(); return x.length >= 15 && x.split(' ').filter((w) => /[a-zà-ÿ]{2,}/i.test(w)).length >= 3 ? x : ''; };
// kit "Namoradeira + Poltronas Giratória": o título fala da base giratória (das poltronas), mas a namoradeira tem outra base, dita na descrição ("a Namoradeira dispõe de pés palito")
const baseSofaDe = (desc) => { const n = sa(desc); const m = n.match(/(namoradeira|sofa)[^.;]{0,90}?(pes? (?:de )?palito|palito|base de madeira|madeira fixa|pes? de madeira)/); return m ? (baseTipoDe(m[2]) || (/palito/.test(m[2]) ? 'palito' : 'madeira')) : ''; };
// CÓDIGO DA BASE (ex.: MA30, MM30): bases de códigos diferentes são peças diferentes (formato e cor), mesmo com o resto do anúncio igual.
// Só maiúsculas, para não confundir com a unidade "mm". Sai do título; se o título não disser, da descrição.
export const baseCodDe = (...textos) => { for (const t of textos) { const m = String(t || '').match(/(?<![A-Za-z])M([AM])[ -]?(\d{2})(?!\d)/); if (m) return `M${m[1]}${m[2]}`; } return ''; };
// só bloqueia quando OS DOIS anúncios dizem o código e eles diferem
export const mesmaBaseCod = (a, b) => !a?.baseCod || !b?.baseCod || a.baseCod === b.baseCod;
// memória por ctx (cada ctx é uma foto do estado): identificar e construirFontes são chamados centenas de vezes no mesmo pedido. Os resultados são só leitura.
const _memo = new WeakMap();
const memoDe = (ctx) => { let m = _memo.get(ctx); if (!m) _memo.set(ctx, m = { infos: new Map(), fontes: null }); return m; };
export function identificar(ctx, p) { const m = memoDe(ctx).infos; let v = m.get(p.id); if (!v) m.set(p.id, v = identificar_(ctx, p)); return v; }
function identificar_(ctx, p) {
  const meta = ctx.meta(p), ident = ctx.estado[p.id]?.ident || null, titulo = tituloUtil(meta.titulo_site) || meta.nome_planilha || p.nome;
  const cores = (meta.variacoes || []).map((v) => v.cor).filter(Boolean);
  const unica = corUnica(titulo) || sa(ident?.cor);
  return {
    id: p.id, ref: p.ref, titulo, modelo: sa(p.aba), comp: composicao(p, titulo, ident),
    tecido: tecidoDe(ident?.tecido) || tecidoDe(titulo), baseTipo: (sa(p.aba) === 'marisa' && baseMarisa(titulo)) || baseTipoDe(ident?.base) || baseTipoDe(titulo), baseCor: baseCorDe(`${ident?.base || ''} ${titulo}`),
    cores: cores.length ? cores : [unica ? iniciais(unica) : ''],
    baseSofa: baseSofaDe(ctx.desc ? ctx.desc(p) : ''),
    baseCod: baseCodDe(titulo, meta.nome_planilha, p.nome, ctx.desc ? ctx.desc(p) : ''),
  };
}

// anúncios que já têm produção final: as imagens agrupadas por cor
export function construirFontes(ctx) { const m = memoDe(ctx); return m.fontes || (m.fontes = construirFontes_(ctx)); }
function construirFontes_(ctx) {
  const out = [];
  for (const p of ctx.produtos) {
    // as imagens que este anúncio recebeu por reaproveitamento não contam como fonte (senão o produto de origem apontaria de volta para a cópia)
    const copias = new Set(Object.values(ctx.estado[p.id]?.reaproveitados || {}));
    const todosItens = ctx.estado[p.id]?.final?.itens || [], itens = todosItens.filter((i) => !copias.has(i.rel)); if (!itens.length && !todosItens.length) continue;
    const info = identificar(ctx, p), porCor = new Map();
    for (const i of itens) { const k = sa(i.cor); if (!porCor.has(k)) porCor.set(k, []); porCor.get(k).push(i); }
    // porCorTodas: inclui as cópias recebidas por reaproveitamento (fotos reais e aprovadas deste anúncio); só a TROCA DE COR DA BASE as usa como fonte
    const porCorTodas = new Map(); for (const i of todosItens) { const k = sa(i.cor); if (!porCorTodas.has(k)) porCorTodas.set(k, []); porCorTodas.get(k).push(i); }
    out.push({ p, info, porCor, porCorTodas });
    // KIT com fotos POR PEÇA (itens com `comp`: ex. a namoradeira de um kit, já feita com a base certa): cada peça vira uma fonte avulsa,
    // como se fosse o anúncio daquele produto sozinho. Assim o anúncio avulso da mesma peça (mesmo modelo, tecido e base) puxa essas fotos.
    if (info.comp.length > 1) for (const c of info.comp) {
      const pecaItens = itens.filter((i) => i.comp === c.tipo); if (!pecaItens.length) continue;
      const pc = new Map(); for (const i of pecaItens) { const k = sa(i.cor); if (!pc.has(k)) pc.set(k, []); pc.get(k).push(i); }
      out.push({ p, info: { ...info, comp: [{ tipo: c.tipo, qtd: 1 }] }, porCor: pc, porCorTodas: pc, daPeca: true });
    }
  }
  return out;
}

const mesmoProduto = (a, b) => a.modelo === b.modelo && a.tecido === b.tecido && a.baseTipo === b.baseTipo && (!a.baseCor || !b.baseCor || a.baseCor === b.baseCor) && mesmaBaseCod(a, b);
const nomeComp = (c) => `${ROTULO_TIPO[c.tipo] || c.tipo}${c.qtd > 1 ? ` ×${c.qtd}` : ''}`;
const lista = (a) => (a.length === 1 ? a[0] : `${a.slice(0, -1).join(', ')} e ${a[a.length - 1]}`);

// base do componente: a do título, exceto a namoradeira de um kit com poltronas giratórias (base dita na descrição)
const baseDoComp = (A, c) => (c.tipo === 'sofa' && A.baseTipo === 'giratoria' && A.baseSofa ? A.baseSofa : A.baseTipo);
export function calcularReuso(ctx, p, fontes) {
  const A = identificar(ctx, p), jaCop = ctx.estado[p.id]?.reaproveitados || {};
  const misto = A.comp.length > 1, unico = misto ? null : A.comp[0];
  const candidatas = fontes.filter((f) => f.p.id !== p.id && mesmoProduto(A, f.info));
  const copiar = [], usadas = new Map(), faltam = {};
  const marca = (chave, cor) => { (faltam[chave] ||= []).push(cor); };
  const pega = (srcs, cor, slot, comp, rotuloComp) => {
    for (const f of srcs) {
      const itens = [...new Set(chavesDeCor(cor))].flatMap((k) => f.porCor.get(k) || []).filter((i) => i.tipo === slot);   // nomes de cor que são a MESMA cor (ex.: Nozes = Whisky) valem entre anúncios
      if (!itens.length) continue;
      for (const i of itens) copiar.push({ cor, slot, comp: comp.tipo, rotuloComp, srcId: f.p.id, srcRef: f.p.ref, srcRel: i.rel, jaCopiado: !!jaCop[`${f.p.id}|${i.rel}`] });
      const u = usadas.get(`${rotuloComp}|${f.p.id}`) || { comp: rotuloComp, id: f.p.id, ref: f.p.ref, titulo: f.info.titulo, cores: new Set() }; u.cores.add(cor); usadas.set(`${rotuloComp}|${f.p.id}`, u);
      return true;
    }
    return false;
  };
  for (const cor of A.cores) {
    for (const c of A.comp) {
      // fontes do componente: anúncio avulso ou kit do MESMO tipo (as imagens individuais valem para os dois)
      const srcs = (baseDoComp(A, c) === A.baseTipo ? candidatas : fontes.filter((f) => f.p.id !== p.id && f.info.modelo === A.modelo && f.info.tecido === A.tecido && f.info.baseTipo === baseDoComp(A, c)))
        .filter((f) => f.info.comp.length === 1 && f.info.comp[0].tipo === c.tipo);
      for (const slot of POR_COMPONENTE) if (!pega(srcs, cor, slot, c, nomeComp(c))) marca(`${nomeComp(c)}: ${ROTULO_SLOT[slot]}`, cor);
    }
    // ambiente e kit montado só existem prontos quando a composição é a mesma (tipo e quantidade)
    // (kit misto: vale um anúncio com a MESMA composição, ex. outro anúncio do mesmo "Kit 02 Poltronas + 01 Puff")
    const chaveComp = (comp) => comp.map((x) => `${x.tipo}:${x.qtd}`).sort().join('+'), minha = chaveComp(A.comp);
    const mesmos = candidatas.filter((f) => chaveComp(f.info.comp) === minha);
    const cm = misto ? { tipo: 'misto', qtd: 1 } : unico, rotCm = misto ? A.comp.map(nomeComp).join(' + ') : nomeComp(unico);
    if (!pega(mesmos, cor, 'ambiente', cm, rotCm)) marca(misto ? 'Ambiente do kit' : 'Ambiente', cor);
    if (misto || unico.qtd > 1) { if (!pega(mesmos, cor, 'kit', cm, rotCm)) marca(misto ? 'Kit montado (composição mista)' : 'Kit montado', cor); }
  }
  const todas = A.cores.length;
  // itens que faltam em todas as cores ficam um a um; os que faltam só em algumas cores são agrupados por cor ("Rose e Verde: sem ...")
  const faltaTxt = [], grupos = new Map();
  for (const [k, cs] of Object.entries(faltam)) {
    if (cs.length === todas) faltaTxt.push(`${k}${todas > 1 ? ' (todas as cores)' : ''}`);
    else { const g = lista(cs); grupos.set(g, [...(grupos.get(g) || []), k]); }
  }
  for (const [g, ks] of grupos) faltaTxt.push(`${g}: sem ${ks.join('; ')}`);
  const novas = copiar.filter((c) => !c.jaCopiado).length;
  const status = !copiar.length ? 'nenhum' : faltaTxt.length ? 'parcial' : 'completo';
  return {
    status, alvo: { titulo: A.titulo, comp: A.comp.map((c) => ({ ...c, rotulo: nomeComp(c) })), cores: A.cores, misto },
    fontes: [...usadas.values()].map((u) => ({ ...u, cores: [...u.cores], semCores: A.cores.filter((c) => !u.cores.has(c)) })),
    copiar, total: copiar.length, novas, faltam: faltaTxt,
  };
}

// fotos MESTRE para a troca de base: frente/costas 45° da produção final de outros anúncios do mesmo modelo e tecido, com QUALQUER base
// (a base é justamente o que vai mudar); o assento tem de ser do mesmo tipo (poltrona, namoradeira...)
export function mestresParaTrocaBase(ctx, p, fontes) {
  const A = identificar(ctx, p), out = [];
  for (const f of fontes) {
    if (f.p.id === p.id || f.info.modelo !== A.modelo || f.info.tecido !== A.tecido) continue;
    if (!f.info.comp.some((c) => A.comp.some((a) => a.tipo === c.tipo))) continue;
    for (const itens of f.porCor.values()) for (const i of itens) {
      if (i.tipo !== 'frente45' && i.tipo !== 'costas45') continue;
      out.push({ srcId: f.p.id, srcRef: f.p.ref, srcTitulo: f.info.titulo, baseTipo: f.info.baseTipo, comp: f.info.comp.map((c) => nomeComp(c)).join(' + '), cor: i.cor || '', slot: i.tipo, srcRel: i.rel });
    }
  }
  return out;
}

// só o status, para a lista lateral
export function statusReuso(ctx, p, fontes) { return calcularReuso(ctx, p, fontes).status; }

// MESMO produto com a base de OUTRA COR (ex.: "Base de Madeira Fixa Castanho" x "... Preto"): as fotos de frente/costas 45° do outro anúncio servem
// se só a cor da base for trocada. A foto mestre de cada ângulo (a da cor-base) dá o "molde" da base, que vale para todas as cores de tecido.
const chaveComp = (comp) => comp.map((x) => `${x.tipo}:${x.qtd}`).sort().join('+');
export const COR_BASE_HEX = { preto: '#1e1e1e', castanho: '#6b4a2d', natural: '#b58a52', branco: '#e8e6e1', champanhe: '#cdb98a', dourado: '#b08d3c', cromado: '#9a9a9a' };
export function baseOutraCor(ctx, p, fontes) {
  const A = identificar(ctx, p), out = [];
  const meu = ctx.estado[p.id]?.final?.itens || [];
  for (const f of fontes) {
    const I = f.info;
    if (f.p.id === p.id || I.modelo !== A.modelo || I.tecido !== A.tecido || I.baseTipo !== A.baseTipo || !mesmaBaseCod(A, I) || chaveComp(I.comp) !== chaveComp(A.comp)) continue;
    if (I.baseCor === A.baseCor) continue;   // base igual (ou nenhum dos dois diz a cor): é reaproveitamento comum, não troca de cor de base
    const itens = [], todos = [];   // todos: frente/costas de todas as cores da origem (o molde da base sai da cor-base, mesmo que este anúncio não a venda)
    // só as cores que ESTE anúncio vende (anúncio de uma cor só, como "... Suede Azul Marinho", não recebe as outras cores do anúncio de origem)
    const minhas = new Set(A.cores.filter(Boolean).map((c) => sa(c)));
for (const [k, lst] of (f.porCorTodas || f.porCor)) for (const i of lst) if (i.tipo === 'frente45' || i.tipo === 'costas45') { const it = { cor: i.cor || k, tipo: i.tipo, rel: i.rel }; todos.push(it); if ((!minhas.size || minhas.has(sa(it.cor))) && !itens.some((x) => x.tipo === it.tipo && sa(x.cor) === sa(it.cor))) itens.push(it); }   // uma foto por cor e ângulo (a cópia reaproveitada da mesma foto não duplica)
    if (!itens.length) continue;
    const corBase = sa(ctx.estado[f.p.id]?.corBase || '');
    const mestres = {};
    for (const tipo of ['frente45', 'costas45']) { const m = todos.find((i) => i.tipo === tipo && sa(i.cor) === corBase) || null; if (m) mestres[tipo] = m.rel; }
    const faltaMestre = ['frente45', 'costas45'].filter((t) => itens.some((i) => i.tipo === t) && !mestres[t]);
    const ja = (i) => meu.some((m) => m.tipo === i.tipo && sa(m.cor) === sa(i.cor));
    out.push({ srcId: f.p.id, srcRef: f.p.ref, srcTitulo: I.titulo, partes: null, de: I.baseCor, para: A.baseCor, hex: COR_BASE_HEX[A.baseCor] || '#1e1e1e', corBase: ctx.estado[f.p.id]?.corBase || '', mestres, faltaMestre, itens: itens.map((i) => ({ ...i, jaTem: ja(i) })), novas: itens.filter((i) => !ja(i)).length });
  }
  // FOTOS PRÓPRIAS COM A BASE EM OUTRA COR: o próprio anúncio guarda as fotos-mestras (estado.mestresBase: a cor principal em frente45/costas45 e as demais em porCor) e a troca da base sai delas;
  // cada foto-mestra tem a SUA máscara (chave mkSrc: o id do anúncio, mais '--cor' nas outras cores), porque cada geração sai com o desenho um pouco diferente
  { const mb = ctx.estado[p.id]?.mestresBase || {}, meu2 = ctx.estado[p.id]?.final?.itens || [], pc = mb.porCor || {}, slug = (c) => String(c || '').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_|_$/g, '');
    const itens = [], mestres = {};
    for (const t of ['frente45', 'costas45']) {
      if (mb[t] && mb[t].rel) { mestres[t] = mb[t].rel; itens.push({ cor: mb[t].cor || '', tipo: t, rel: mb[t].rel, mkSrc: p.id }); }
      for (const [cor, v] of Object.entries(pc)) if (v && v[t] && v[t].rel) itens.push({ cor, tipo: t, rel: v[t].rel, mkSrc: p.id + '--' + slug(cor) });
    }
    if (itens.length && A.baseCor && A.comp.length === 1) {
      const ja2 = (i) => meu2.some((m) => m.tipo === i.tipo && sa(m.cor) === sa(i.cor) && /basecor/.test(m.rel || ''));
      const de = mb.frente45?.de || mb.costas45?.de || 'de outra cor';
      out.push({ self: true, srcId: p.id, srcRef: p.ref, srcTitulo: 'Fotos deste anúncio com a base ' + de, partes: null, de, para: A.baseCor, hex: COR_BASE_HEX[A.baseCor] || '#1e1e1e', corBase: mb.frente45?.cor || mb.costas45?.cor || '', mestres, faltaMestre: [], itens: itens.map((i) => ({ ...i, jaTem: ja2(i) })), novas: itens.filter((i) => !ja2(i)).length });
    } }
  // KIT (mais de um componente): cada peça vem de um anúncio avulso do mesmo modelo/tecido/tipo de base, só com a base em outra cor
  // (ex.: kit "Namoradeira + 2 Poltronas Base Industrial Dourado" ← "Namoradeira ... Industrial Preto" + "Kit 2 Poltronas ... Industrial Preto")
  if (A.comp.length > 1 && A.baseCor) {
    const minhas = new Set(A.cores.filter(Boolean).map((c) => sa(c))), meuBC = (ctx.estado[p.id]?.baseCor || []).filter((x) => !x.substituida);
    const partes = [], semFonte = [];
    for (const c of A.comp) {
      const bt = baseDoComp(A, c), cands = [];
      for (const f of fontes) {
        const I = f.info;
        if (f.p.id === p.id || I.modelo !== A.modelo || I.tecido !== A.tecido || I.baseTipo !== bt || I.comp.length !== 1 || I.comp[0].tipo !== c.tipo || !I.baseCor || I.baseCor === A.baseCor || (bt === A.baseTipo && !mesmaBaseCod(A, I))) continue;
        const itens = [], todos = [];
        for (const [k, lst] of f.porCor) for (const i of lst) if (i.tipo === 'frente45' || i.tipo === 'costas45') { const it = { cor: i.cor || k, tipo: i.tipo, rel: i.rel, comp: c.tipo, srcId: f.p.id }; todos.push(it); if (!minhas.size || minhas.has(sa(it.cor))) itens.push(it); }
        if (!itens.length) continue;
        const corBase = sa(ctx.estado[f.p.id]?.corBase || ''), mestres = {};
        for (const tipo of ['frente45', 'costas45']) { const m = todos.find((i) => i.tipo === tipo && sa(i.cor) === corBase); if (m) mestres[tipo] = m.rel; }
        const cobre = new Set(itens.map((i) => sa(i.cor))).size;
        cands.push({ f, I, itens, mestres, corBase, cobre });
      }
      cands.sort((a, b) => b.cobre - a.cobre);   // a origem que cobre mais cores de tecido (empate: a primeira da lista)
      const w = cands[0]; if (!w) { semFonte.push(nomeComp(c)); continue; }
      const ja = (i) => meuBC.some((m) => m.comp === c.tipo && m.tipo === i.tipo && sa(m.cor) === sa(i.cor));
      const semFotoCor = [...minhas].filter((k) => !w.itens.some((i) => sa(i.cor) === k)).map((k) => A.cores.find((x) => sa(x) === k));
      partes.push({ comp: c.tipo, rotulo: nomeComp(c), srcId: w.f.p.id, srcRef: w.f.p.ref, srcTitulo: w.I.titulo, de: w.I.baseCor, corBase: ctx.estado[w.f.p.id]?.corBase || '', mestres: w.mestres,
        faltaMestre: ['frente45', 'costas45'].filter((t) => w.itens.some((i) => i.tipo === t) && !w.mestres[t]), semFotoCor, itens: w.itens.map((i) => ({ ...i, jaTem: ja(i) })) });
    }
    if (partes.length) {
      const itens = partes.flatMap((x) => x.itens), faltaMestre = partes.flatMap((x) => x.faltaMestre.map((t) => `${x.rotulo}: ${t === 'frente45' ? 'frente' : 'costas'} (cor-base ${x.corBase || 'não definida'} em #${x.srcRef})`));
      out.push({ srcId: 'comp:' + partes.map((x) => x.srcId).join('+'), srcRef: partes.map((x) => x.srcRef).join(' + '), srcTitulo: partes.map((x) => `${x.rotulo}: ${x.srcTitulo}`).join(' · '),
        partes, semFonte, de: partes[0].de, para: A.baseCor, corBase: partes.map((x) => x.corBase).filter(Boolean)[0] || '', mestres: {}, faltaMestre, itens, novas: itens.filter((i) => !i.jaTem).length });
    }
  }
  return out;
}

// MESMA estrutura com OUTRO TECIDO (ex.: "Elisa Bouclê ... Pé de Ferro Dourado" x "Elisa Suede ... Pé de Ferro Dourado"): modelo, tipo e cor da base e tipo de peça iguais, só o tecido muda.
// As fotos de frente/costas 45° do outro anúncio servem de molde: o tecido e a cor são refeitos por um flow (créditos), mantendo posição, estrutura e base.
// Para cada cor deste anúncio usa a foto da MESMA cor da origem; se a origem não tem essa cor, usa a foto da cor-base dela (marcado como "outraCor").
export function tecidoOutro(ctx, p, fontes) {
  const A = identificar(ctx, p), out = [], meu = ctx.estado[p.id]?.final?.itens || [];
  const runs = (ctx.estado[p.id]?.runs || []).filter((r) => r.fluxo === 'flow_aberto' && !r.descartado && r.status !== 'erro');
  const minhas = A.cores.filter(Boolean); if (!minhas.length || !A.tecido || A.comp.length !== 1) return out;
  for (const f of fontes) {
    const I = f.info;
    if (f.p.id === p.id || I.modelo !== A.modelo || !I.tecido || I.tecido === A.tecido || I.baseTipo !== A.baseTipo) continue;
    if (I.baseCor && A.baseCor && I.baseCor !== A.baseCor) continue;
    if (!mesmaBaseCod(A, I)) continue;
    if (I.comp.length !== 1 || I.comp[0].tipo !== A.comp[0].tipo) continue;
    const corBase = sa(ctx.estado[f.p.id]?.corBase || ''), itens = [], semFoto = [];
    for (const tipo of ['frente45', 'costas45']) {
      const achaDe = (k) => (f.porCor.get(k) || []).find((i) => i.tipo === tipo);
      for (const cor of minhas) {
        const k = sa(cor); let it = achaDe(k), outraCor = false;
        if (!it) { it = achaDe(corBase) || [...f.porCor.keys()].map(achaDe).find(Boolean); outraCor = !!it; }
        if (!it) { semFoto.push(`${cor} (${tipo === 'frente45' ? 'frente' : 'costas'})`); continue; }
        const naFinal = meu.some((m) => m.tipo === tipo && sa(m.cor) === k), r = runs.filter((x) => x.alvo === tipo && sa(x.cor) === k).slice(-1)[0];
        itens.push({ cor, tipo, rel: it.rel, srcCor: it.cor || '', outraCor, jaTem: naFinal || !!r, naFinal, ...(r ? { run: { runId: r.runId, status: r.status, arquivo: (r.arquivos || [])[0] || '' } } : {}) });
      }
    }
    if (!itens.length) continue;
    out.push({ srcId: f.p.id, srcRef: f.p.ref, srcTitulo: I.titulo, de: I.tecido, para: A.tecido, config: ctx.estado[p.id]?.tecidoOutro?.[f.p.id] || {}, itens, semFoto, novas: itens.filter((i) => !i.jaTem).length });
  }
  return out;
}
