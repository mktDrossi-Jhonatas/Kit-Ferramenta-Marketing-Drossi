// Palpite de identificação (Tipo / Modelo / Base / Tecido) a partir do título. Só sugestão: o usuário confirma na etapa 2.
// Os nomes da planilha têm caracteres quebrados (U+FFFD), então o texto é limpo antes de comparar.
function chuteProduto(p) {
  const n = String(p.nome || p.titulo || '').replace(/�/g, '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const tipo = /\bkit\b/.test(n) ? 'Kit' : /\bsof|namoradeira/.test(n) ? 'Sofá' : /puff|banqueta/.test(n) ? 'Puff' : 'Poltrona';
  const tec = [['suede', 'Suede'], ['sint|\\bpu\\b', 'Sintético PU'], ['linho', 'Linho'], ['boucl', 'Bouclê'], ['corano', 'Corano'], ['veludo', 'Veludo'], ['corino', 'Corino']].find(([r]) => new RegExp(r).test(n));
  const base = /girat/.test(n) && /madeira|made|m[ma]30/.test(n) ? 'Base giratória madeira'
    : /palito/.test(n) ? 'Pé palito'
    : /tubular|\btubo\b/.test(n) ? 'Base tubular alta'
    : /industrial|metlica|metalica/.test(n) ? 'Base industrial'
    : /\bp\w? (de )?ferro/.test(n) ? 'Pé de ferro'
    : /madeira|made/.test(n) ? 'Base madeira' : '';
  return { tipo, modelo: p.aba, base, tecido: tec ? tec[1] : '', cor: '', qtd: (n.match(/kit\s*0?(\d)/) || [])[1] || '' };
}
