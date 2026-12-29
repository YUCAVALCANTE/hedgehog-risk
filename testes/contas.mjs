// Confere as contas do jogo: os números do GDD, todas as bancadas (o começo não passa, a solução passa) e o projeto final.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { MODELOS, cumpre, inicial, perdaMedia, meses, aoAno, indeniza } from '../js/jogo/contas.js';
const perto = (a, b, m, tol = 0.0051) => assert.ok(Math.abs(a - b) < tol, `${m}: ${a} ≠ ${b}`);
perto(perdaMedia(.05, 24000), 1200, 'perda média'); perto(meses(9000, 1800), 5, 'meses'); perto(aoAno(10), 213.84, '10% ao mês em um ano'); assert.equal(indeniza(8000, 1500, 30000), 6500); assert.equal(indeniza(900, 1500), 0); assert.equal(indeniza(50000, 1500, 30000), 30000); assert.equal(indeniza(24000, 3000, 20000), 20000);
// o clube do GDD: 100 pessoas, R$ 1.000 cada, 10% ao mês, sem ninguém novo: paga exatamente dez meses
const clube = MODELOS.caixa({ pessoas: 100, cota: 1000 }, { taxa: 10, novos: 0 }); assert.equal(clube.dura, 10); assert.equal(clube.pagoTotal, 100000);
const C = JSON.parse(fs.readFileSync(new URL('../conteudo/jogo.json', import.meta.url)));
const labs = [];
for (const m of Object.values(C.missoes)) for (const e of [...m.etapas, m.transf]) if (e.tipo === 'lab') labs.push([m.id, e]);
for (const c of C.projeto?.casos || []) for (const d of c.decisoes) if (d.lab?.tipo === 'lab') labs.push([`projeto ${c.id} · ${d.tema.pt}`, d.lab]);
let falhas = 0;
for (const [id, e] of labs) {
  const passa = v => { const o = MODELOS[e.modelo](e.cenario, v); return e.metas.filter(m => !cumpre(m.c, o)); };
  const ini = inicial(e.cenario), f0 = passa(ini), f1 = passa({ ...ini, ...e.solucao });
  if (!f0.length) { falhas++; console.error(`${id}: a posição inicial já passa`); }
  const mostra = v => JSON.stringify(MODELOS[e.modelo](e.cenario, v), (k, x) => (Array.isArray(x) && x.length > 8 ? undefined : typeof x === 'number' ? Math.round(x * 100) / 100 : x)).slice(0, 900);
  if (f1.length) { falhas++; console.error(`${id}: a solução não cumpre ${JSON.stringify(f1.map(m => m.c))}`, mostra({ ...ini, ...e.solucao })); }
  if (process.argv.includes('--ver')) console.log(id, mostra({ ...ini, ...e.solucao }));
}
if (falhas) process.exit(1);
console.log(`contas ok: números do GDD e ${labs.length} bancadas.`);
