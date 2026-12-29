// Hedgehog.risk: o único módulo de conta do jogo. Missões, bancada, projeto e testes usam estas funções.
// São modelos de estudo: números didáticos, sorteio por semente registrada, nenhuma promessa sobre a vida real.
export const arred = (v, casas = 2) => { const f = 10 ** casas; return Math.round((v + Number.EPSILON * Math.sign(v)) * f) / f; };
const soma = a => a.reduce((s, x) => s + x, 0);
// sorteio repetível: a mesma semente conta sempre a mesma história (mulberry32)
export function sorteio(semente) {
  let a = semente >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export const perdaMedia = (chance, perda) => chance * perda;                 // chance por ano × perda
export const meses = (reserva, despesa) => reserva / despesa;                // quanto tempo a reserva segura
export const aoAno = taxaMes => ((1 + taxaMes / 100) ** 12 - 1) * 100;       // juros sobre juros em 12 meses
// quanto o seguro paga num dano parcial: desconta a franquia e para no limite; dano abaixo da franquia fica com a pessoa
export const indeniza = (dano, franquia, limite = Infinity) => Math.max(0, Math.min(dano - franquia, limite));

export const MODELOS = {
  // trama: cada proteção é um fio que sai de um ponto de apoio (alfinete) e segura uma ou mais ameaças.
  // Dois fios no mesmo apoio caem juntos: por isso contam os apoios diferentes, e não os fios.
  trama(c, v) {
    const o = { ...v, gasto: 0, seguras: 0, firmes: 0, exposta: 0 };
    const quebra = v.queda && v.queda !== 'nada' ? v.queda : null;
    const ativos = c.fios.filter(f => f.fixo || v[`f_${f.id}`]); o.gasto = soma(ativos.map(f => f.custo)); o.nFios = ativos.length;
    o.sobra = (c.orcamento ?? 0) - o.gasto; o.cabe = c.orcamento == null || o.gasto <= c.orcamento;
    o.ativos = ativos.map(f => f.id); o.caidos = ativos.filter(f => f.apoio === quebra).map(f => f.id);
    for (const a of c.ameacas) {
      const fs = ativos.filter(f => f.segura.includes(a.id)), dep = new Set(fs.map(f => f.apoio)), ficam = fs.filter(f => f.apoio !== quebra);
      o[`n_${a.id}`] = fs.length; o[`a_${a.id}`] = dep.size; o[`s_${a.id}`] = ficam.length > 0; o[`r_${a.id}`] = dep.size >= 2;
      if (ficam.length) o.seguras++; else o.exposta += a.perda || 0;
      if (dep.size >= 2) o.firmes++;
    }
    return o;
  },
  // anos: o mesmo ano vivido em várias versões. Cada ameaça tem chance por ano e perda; cada proteção muda a chance ou a perda e tem custo.
  anos(c, v) {
    const N = c.versoes || 30, rnd = sorteio(c.semente || 7), prot = c.protecoes.filter(p => v[`p_${p.id}`]);
    const riscos = c.riscos.map(r => { let { p, perda } = r; for (const q of prot) if (q.risco === r.id) { if (q.p != null) p = q.p; if (q.perda != null) perda = q.perda; } return { ...r, p, perda }; });
    const fixo = soma(prot.map(q => q.custo)), anos = [];
    for (let i = 0; i < N; i++) { const houve = c.riscos.map((r, j) => { const x = rnd(); return x < riscos[j].p ? r.id : null; }).filter(Boolean); anos.push({ i: i + 1, houve, custo: fixo + soma(houve.map(id => riscos.find(r => r.id === id).perda)) }); }
    const reserva = v.reserva ?? c.reserva ?? 0, custos = anos.map(a => a.custo);
    return { ...v, anos, fixo, riscos, media: fixo + soma(riscos.map(r => r.p * r.perda)), vista: soma(custos) / N, pior: Math.max(...custos), maxima: fixo + soma(riscos.map(r => r.perda)), reserva, quebra: custos.filter(x => x > reserva).length, aguenta: fixo + soma(riscos.map(r => r.perda)) <= reserva, calmos: anos.filter(a => !a.houve.length).length };
  },
  // reserva: doze meses de renda que sobe e desce, com um imprevisto
  reserva(c, v) {
    const ess = c.essencial, extra = v.corte ? 0 : c.extra || 0; let s = v.reserva; const linha = [], o = { ...v, faltou: 0, mesesRuins: 0, usou: 0, maiorFuro: 0 }; let run = 0;
    c.renda.forEach((r, i) => {
      const imp = c.imprevisto && c.imprevisto.mes === i + 1 ? c.imprevisto.valor : 0, dif = r - ess - extra - imp;
      run = Math.min(0, run + dif); o.maiorFuro = Math.max(o.maiorFuro, -run);
      if (dif < 0) { o.mesesRuins++; o.usou += Math.min(s, -dif); }
      if (s + dif < 0) { o.faltou += -(s + dif); s = 0; } else s += dif;
      linha.push({ mes: i + 1, renda: r, gasto: ess + extra + imp, imp, saldo: s });
    });
    o.linha = linha; o.menor = Math.min(...linha.map(x => x.saldo)); o.fim = s; o.meses = v.reserva / ess; return o;
  },
  // apolice: três planos e os mesmos acontecimentos
  apolice(c, v) {
    const p = c.planos.find(x => x.id === v.plano) || c.planos[0], o = { ...v, premio: p.premio, casos: [] };
    for (const k of c.casos) { const cobre = p.cobre.includes(k.tipo), paga = cobre ? indeniza(k.dano, p.franquia, p.limite) : 0; o.casos.push({ ...k, cobre, paga, voce: k.dano - paga }); o[`v_${k.id}`] = k.dano - paga; o[`c_${k.id}`] = cobre; }
    o.piorBolso = Math.max(...o.casos.map(k => k.voce)); o.franquia = p.franquia; o.limite = p.limite; o.reserva = c.reserva; o.aguenta = o.piorBolso <= c.reserva && p.premio <= (c.verba ?? Infinity); return o;
  },
  // caixa: um clube que paga "rendimento" com o dinheiro que entrou
  caixa(c, v) {
    let pessoas = c.pessoas, caixa = c.pessoas * c.cota; const linha = [{ mes: 0, caixa, pessoas, pago: 0, entrou: caixa }]; let dura = null, novos = v.novos ?? 0, prometido = 0;
    const cresce = v.cresce ?? 0, ganho = v.ganho ?? c.ganho ?? 0;
    for (let m = 1; m <= (c.maximo || 36); m++) {
      const entrou = Math.round(novos) * c.cota; caixa += entrou + caixa * ganho / 100; pessoas += Math.round(novos); novos *= 1 + cresce / 100;
      const pago = pessoas * c.cota * v.taxa / 100, saque = v.saque && v.saque === m ? pessoas * c.cota : 0;
      if (caixa + 1e-6 < pago + saque) { dura = m - 1; linha.push({ mes: m, caixa: 0, falta: pago + saque - caixa, pessoas, pago: 0, entrou, quebrou: true }); break; }
      caixa -= pago + saque; prometido += pago; linha.push({ mes: m, caixa, pessoas, pago, entrou }); if (saque) { dura = m; break; }
    }
    const fim = linha.at(-1);
    return { ...v, linha, dura: dura ?? (c.maximo || 36), quebrou: dura != null, pessoas, pagoTotal: prometido, ano: aoAno(v.taxa), devido: pessoas * c.cota, temCaixa: fim.caixa, faltaria: pessoas * c.cota - fim.caixa };
  },
};
const EPS = 1e-6;
// meta = [saída, operador, valor]
export function cumpre(m, o) {
  const [k, op, a, b] = m, x = o[k];
  if (typeof x === 'number' && !Number.isFinite(x)) return false;
  const v = typeof x === 'number' ? arred(x, 2) : x;
  return op === '>=' ? v >= a - EPS : op === '<=' ? v <= a + EPS : op === '=' ? v === a : op === 'entre' ? v >= a - EPS && v <= b + EPS : op === 'sim' ? !!x : op === 'nao' ? !x : false;
}
export const inicial = c => Object.fromEntries(c.campos.map(k => [k.id, k.ini]));
