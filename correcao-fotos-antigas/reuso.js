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
const BASE_COR = /(palito|madeira|ferro|tubular|tubo|industrial|metalica|giratoria|fixa)(?: \w+){0,3}? (castanho|natural|dourad[oa]|preta|preto|cromad[oa]|champanhe)\b/;

export function composicao(p, titulo, ident) {
  const n = sa(titulo || p.nome);
  const kit = !!p.kit || /\bkit\b/.test(n);
  if (!kit) return [{ tipo: tipoDe(n) || tipoDe(sa(ident?.tipo)) || 'poltrona', qtd: 1 }];
  const comp = {};
  for (const m of n.matchAll(/(\d+) ?(?:sofa )?(namoradeira|sofa|poltronas?|puffs?|banquetas?)/g)) { const t = tipoDe(m[2]); if (t) comp[t] = (comp[t] || 0) + Number(m[1]); }
  if (!Object.keys(comp).length) comp[tipoDe(n) || 'poltrona'] = Number((n.match(/kit ?0?(\d)/) || [])[1]) || Number(ident?.qtd) || 2;
  return Object.entries(comp).map(([tipo, qtd]) => ({ tipo, qtd }));
}
export const tecidoDe = (t) => { const n = sa(t); return /suede/.test(n) ? 'suede' : /sint|\bpu\b|corano|corino/.test(n) ? 'sintetico' : /linho/.test(n) ? 'linho' : /boucl/.test(n) ? 'boucle' : /veludo/.test(n) ? 'veludo' : ''; };
export const baseTipoDe = (t) => { const n = sa(t); return /girat/.test(n) ? 'giratoria' : /palito/.test(n) ? 'palito' : /tubular|\btubo\b/.test(n) ? 'tubular' : /industrial|metalic/.test(n) ? 'industrial' : /ferro/.test(n) ? 'ferro' : /madeira|\bmade\b|fixa/.test(n) ? 'madeira' : ''; };
export const baseCorDe = (t) => { const n = sa(t), m = n.match(BASE_COR); return m ? m[2].replace(/[ao]$/, 'o').replace('preta', 'preto') : ''; };
// cor do tecido quando o anúncio é de uma cor só: a palavra de cor que sobra depois de tirar a frase da base ("pés palito castanho")
function corUnica(titulo) {
  const n = sa(titulo).replace(BASE_COR, ' ');
  return CORES.find((c) => new RegExp(`\\b${c}\\b`).test(n)) || '';
}
const iniciais = (s) => String(s || '').split(' ').map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');

export function identificar(ctx, p) {
  const meta = ctx.meta(p), ident = ctx.estado[p.id]?.ident || null, titulo = meta.titulo_site || p.nome;
  const cores = (meta.variacoes || []).map((v) => v.cor).filter(Boolean);
  const unica = corUnica(titulo) || sa(ident?.cor);
  return {
    id: p.id, ref: p.ref, titulo, modelo: sa(p.aba), comp: composicao(p, titulo, ident),
    tecido: tecidoDe(ident?.tecido) || tecidoDe(titulo), baseTipo: baseTipoDe(ident?.base) || baseTipoDe(titulo), baseCor: baseCorDe(`${ident?.base || ''} ${titulo}`),
    cores: cores.length ? cores : [unica ? iniciais(unica) : ''],
  };
}

// anúncios que já têm produção final: as imagens agrupadas por cor
export function construirFontes(ctx) {
  const out = [];
  for (const p of ctx.produtos) {
    // as imagens que este anúncio recebeu por reaproveitamento não contam como fonte (senão o produto de origem apontaria de volta para a cópia)
    const copias = new Set(Object.values(ctx.estado[p.id]?.reaproveitados || {}));
    const itens = (ctx.estado[p.id]?.final?.itens || []).filter((i) => !copias.has(i.rel)); if (!itens.length) continue;
    const info = identificar(ctx, p), porCor = new Map();
    for (const i of itens) { const k = sa(i.cor); if (!porCor.has(k)) porCor.set(k, []); porCor.get(k).push(i); }
    out.push({ p, info, porCor });
  }
  return out;
}

const mesmoProduto = (a, b) => a.modelo === b.modelo && a.tecido === b.tecido && a.baseTipo === b.baseTipo && (!a.baseCor || !b.baseCor || a.baseCor === b.baseCor);
const nomeComp = (c) => `${ROTULO_TIPO[c.tipo] || c.tipo}${c.qtd > 1 ? ` ×${c.qtd}` : ''}`;
const lista = (a) => (a.length === 1 ? a[0] : `${a.slice(0, -1).join(', ')} e ${a[a.length - 1]}`);

export function calcularReuso(ctx, p, fontes) {
  const A = identificar(ctx, p), jaCop = ctx.estado[p.id]?.reaproveitados || {};
  const misto = A.comp.length > 1, unico = misto ? null : A.comp[0];
  const candidatas = fontes.filter((f) => f.p.id !== p.id && mesmoProduto(A, f.info));
  const copiar = [], usadas = new Map(), faltam = {};
  const marca = (chave, cor) => { (faltam[chave] ||= []).push(cor); };
  const pega = (srcs, cor, slot, comp, rotuloComp) => {
    for (const f of srcs) {
      const itens = (f.porCor.get(sa(cor)) || []).filter((i) => i.tipo === slot);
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
      const srcs = candidatas.filter((f) => f.info.comp.length === 1 && f.info.comp[0].tipo === c.tipo);
      for (const slot of POR_COMPONENTE) if (!pega(srcs, cor, slot, c, nomeComp(c))) marca(`${nomeComp(c)}: ${ROTULO_SLOT[slot]}`, cor);
    }
    // ambiente e kit montado só existem prontos quando a composição é a mesma (tipo e quantidade)
    const mesmos = unico ? candidatas.filter((f) => f.info.comp.length === 1 && f.info.comp[0].tipo === unico.tipo && f.info.comp[0].qtd === unico.qtd) : [];
    if (!(unico && pega(mesmos, cor, 'ambiente', unico, nomeComp(unico)))) marca(misto ? 'Ambiente do kit' : 'Ambiente', cor);
    if (misto || (unico && unico.qtd > 1)) { if (!(unico && pega(mesmos, cor, 'kit', unico, nomeComp(unico)))) marca(misto ? 'Kit montado (composição mista)' : 'Kit montado', cor); }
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

// só o status, para a lista lateral
export function statusReuso(ctx, p, fontes) { return calcularReuso(ctx, p, fontes).status; }
