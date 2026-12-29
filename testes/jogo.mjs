// Joga o Hedgehog.risk inteiro pela interface, no Chromium: as 30 missões em ordem (com cada tipo de exercício; as
// bancadas recebem a solução do conteúdo), erra de propósito para ver o retorno, usa as dicas,
// confere o mapa, a caixa de linhas, os selos, a revisão, o "Já sei um pouco", o projeto final e o certificado; também PT/EN e celular. Uso: node testes/jogo.mjs http://localhost:8765/
import { createRequire } from 'module';
import { C, CHAVE, jogarMissao, fazerProjeto, responder, irAtePergunta, botao } from './ajudante.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
let falhas = 0, oks = 0;
const ok = (c, m) => { if (c) oks++; else { falhas++; console.log('  FALHOU:', m); } };

const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR' });
const p = await ctx.newPage(); p.setDefaultTimeout(6000);
const erros = [];
p.on('pageerror', e => erros.push(e.message));
p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|ERR_/.test(m.text())) erros.push(m.text()); });

// início
await p.goto(BASE);
await p.locator('.entrada h1').waitFor();
ok(await p.locator('.mapa .peca').count() === 10, 'o quadro tem os 10 mundos');
ok(await p.locator('.mapa .peca.fechado').count() === 9, 'só o primeiro mundo aberto no começo');
ok(await p.locator('.final:not(.aberta)').count() === 1, 'projeto final fechado no começo');
await p.goto(`${BASE}#/projeto`); await p.locator('main .papel h1').waitFor();
ok(/30/.test(await p.locator('main .papel').textContent()), 'o projeto fechado diz quanto falta');
await p.goto(`${BASE}#/`); await p.locator('.entrada h1').waitFor();
ok(await p.locator('.voltar-cf[href="/code-fauna/"]').count() === 1, 'botão de voltar à Code Fauna no topo');
ok(await p.locator('a[href="/code-fauna/privacidade/"]').count() === 1, 'link de privacidade no rodapé');

// primeira missão: errar, pedir dica, depois acertar
await p.goto(`${BASE}#/missao/m01a`);
await botao(p, 'Começar a missão').click();
await botao(p, 'Verificar').click();
ok(await p.locator('.retorno.aviso').count() === 1, 'verificar sem escolher avisa');
await responder(p, await irAtePergunta(p, 'm01a'), false);
await botao(p, 'Verificar').click();
ok(await p.locator('.retorno.nao').count() === 1, 'resposta errada mostra o retorno de erro');
ok((await p.locator('.balao').textContent()).length > 10, 'o Hedgehog dá a primeira dica sozinha depois do erro');
await p.locator('.piso-botoes .btn').first().click();
await p.locator('.piso-botoes .btn').first().click();
ok(await p.locator('.foco-corpo .raciocinio .rac-tit').count() === 1 && (await p.locator('.raciocinio').textContent()).length > 40, 'a última dica mostra o raciocínio inteiro na folha');
// sair no meio da missão pede confirmação; "continuar" fica na missão
await p.locator('.foco-fechar').click();
ok(await p.locator('dialog.sair-dialogo[open]').count() === 1, 'o ✕ no meio da missão pede confirmação');
await p.locator('dialog.sair-dialogo button', { hasText: 'Continuar na missão' }).click();
ok(await p.locator('dialog.sair-dialogo[open]').count() === 0 && /#\/missao\/m01a/.test(p.url()), 'continuar fecha o diálogo e fica na missão');

// conversa simulada: quem entrega algo é acolhido e volta ao mesmo ponto; parar e conferir encerra em segurança
{ const c4 = await b.newContext({ locale: 'pt-BR' }), g = await c4.newPage(); g.setDefaultTimeout(6000);
  await g.addInitScript(([k, ids]) => localStorage.setItem(k, JSON.stringify({ v: 1, xp: 0, missoes: Object.fromEntries(ids.map(id => [id, { concluida: true, concluidaEm: Date.now(), etapas: {} }])) })), [CHAVE, C.ordem.slice(0, C.ordem.indexOf('m06a'))]);
  await g.goto(`${BASE}#/missao/m06a`); await botao(g, 'Começar a missão').click();
  const cv = C.missoes.m06a.etapas[0], p2 = cv.passos[1].opcoes;
  await g.locator('.cv-acoes [data-op]').nth(cv.passos[0].opcoes.findIndex(o => o.efeito === 'segue')).click();
  await g.locator('.cv-acoes [data-op]').nth(p2.findIndex(o => o.efeito === 'cai')).click();
  ok(/Acontece com muita gente/.test(await g.locator('.cv-nota.cai').textContent()), 'entregar o código recebe acolhimento');
  await g.locator('.cv-acoes button').click();
  await g.locator('.cv-parar').click();
  ok(await g.locator('.cv-nota.fim').count() === 1, 'parar e conferir encerra a conversa'); await botao(g, 'Verificar').click();
  ok(await g.locator('.retorno.ok').count() === 1, 'quem voltou e conferiu acertou'); await c4.close(); }

// todas as missões: cinco navegadores ao mesmo tempo, dois mundos cada um (os mundos anteriores entram semeados como prontos)
const tipos = new Set(), jogadas = {};
let xpTotal = 0;
await Promise.all([0, 1, 2, 3, 4].map(async parte => {
  const ids = C.ordem.slice(parte * 6, parte * 6 + 6), cx = await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR' }), q = await cx.newPage();
  q.setDefaultTimeout(15000); q.on('pageerror', e => erros.push(e.message));
  await q.goto(BASE); await q.locator('.entrada h1').waitFor();
  await q.evaluate(([k, antes]) => localStorage.setItem(k, JSON.stringify({ v: 1, xp: 0, missoes: Object.fromEntries(antes.map(id => [id, { concluida: true, concluidaEm: Date.now(), etapas: {} }])) })), [CHAVE, C.ordem.slice(0, parte * 6)]);
  for (const id of ids) {
    await jogarMissao(q, BASE, id, { aoExercicio: ex => tipos.add(ex.tipo) });
    const t1 = await q.locator('.fim h1').textContent();
    ok(id.endsWith('c') ? t1.endsWith('figura completa!') : t1 === 'Missão concluída', `${id} concluída (${t1})`);
    ok(await botao(q, id === C.ordem.at(-1) ? 'Projeto final' : 'Próxima missão').count() === 1, `${id}: botão para seguir`);
  }
  const e = await q.evaluate(k => JSON.parse(localStorage.getItem(k)), CHAVE);
  xpTotal += e.xp; for (const id of ids) jogadas[id] = e.missoes[id];
  await cx.close();
}));
// junta o que cada navegador salvou e continua como uma pessoa só
await p.goto(BASE); await p.locator('.entrada h1').waitFor();
await p.evaluate(([k, m, xp]) => { const e = JSON.parse(localStorage.getItem(k)); e.missoes = m; e.xp = xp; localStorage.setItem(k, JSON.stringify(e)); }, [CHAVE, jogadas, xpTotal]); await p.reload();
ok(['escolha', 'multipla', 'classificar', 'ordenar', 'lab', 'numero', 'conversa', 'trecho'].every(t => tipos.has(t)), `todos os tipos jogados (${[...tipos].join(', ')})`);
const st = await p.evaluate(k => JSON.parse(localStorage.getItem(k)), CHAVE);
ok(C.ordem.length === 30 && C.ordem.every(id => st.missoes[id]?.concluida), 'progresso salvo com as 30 missões');
ok(st.xp > 1000, `XP acumulado (${st.xp})`);

// quadro completo, mundo, caixa de linhas
await p.goto(`${BASE}#/`); await p.locator('.entrada h1').waitFor();
ok(await p.locator('.mapa .peca.pronto').count() === 10, 'os 10 mundos prontos');
ok(await p.locator('.final.aberta').count() === 1, 'projeto final aberto');
await p.goto(`${BASE}#/mundo/5`); await p.locator('.sumario li').first().waitFor();
ok(await p.locator('.sumario li.concluida').count() === 3, 'mundo 5 com as 3 missões concluídas');
await p.goto(`${BASE}#/diario`); await p.locator('.medida-mundo').first().waitFor();
ok(await p.locator('.medida-mundo').count() === 10, 'caixa de linhas com os 10 mundos');

// projeto final: os três casos passam com as melhores decisões e montam a folha do plano
for (const [k, c] of C.projeto.casos.entries()) {
  await fazerProjeto(p, BASE, k);
  ok((await p.locator('.foco-corpo h1').textContent()).includes('segurou'), `projeto final aprovado: ${c.id}`);
  ok(/100/.test(await p.locator('.fim-xp').textContent()), `nota 100 com as melhores decisões: ${c.id}`);
  ok(await p.locator('.folha-plano tbody tr').count() >= 5, `folha do plano com as proteções: ${c.id}`);
}
await p.goto(`${BASE}#/conquistas`);
ok(await p.locator('.selos li.ganho').count() >= 6, 'selos ganhos');
await p.goto(`${BASE}#/certificado`);
await p.locator('.certificado').waitFor();
ok((await p.locator('.cert-texto').textContent()).includes('30 missões'), 'certificado com as 30 missões');

// plano de bolso: fica só no aparelho; glossário, regras com fontes e a página do ouriço
await p.goto(`${BASE}#/bolso`); await p.locator('.bolso-campo input').first().waitFor();
await p.locator('.bolso-campo input').first().fill('Vizinha da frente');
await p.reload(); await p.locator('.bolso-campo input').first().waitFor();
ok(await p.locator('.bolso-campo input').first().inputValue() === 'Vizinha da frente', 'o plano de bolso fica guardado no aparelho');
ok((await p.locator('.bolso-folha').textContent()).includes('Vizinha da frente'), 'o plano aparece na folha de imprimir');
ok(await p.evaluate(k => !localStorage.getItem(k).includes('Vizinha'), CHAVE), 'o texto do plano não entra no progresso que vai para a nuvem');
await p.goto(`${BASE}#/glossario`); await p.locator('#gl-busca').fill('franquia');
ok(await p.locator('.glossario dt').count() >= 1, 'o glossário encontra franquia');
for (const [r, n] of [['ourico', 2], ['regras', 12]]) { await p.goto(`${BASE}#/${r}`); await p.locator('.papel h1').waitFor(); ok(await p.locator('.papel a[href^="https://"]').count() >= n, `${r}: página com fontes`); }

// falha ao baixar o conteúdo: avisa e deixa tentar de novo
{ const c3 = await b.newContext({ locale: 'pt-BR' }), f = await c3.newPage(); p.setDefaultTimeout(6000); let cai = true;
  await f.route('**/conteudo/jogo.json*', r => cai ? r.abort() : r.continue());
  await f.goto(BASE); await f.locator('.erro-carga').waitFor(); cai = false; await f.locator('.erro-carga button').click();
  ok(await f.locator('.mapa').waitFor({ timeout: 5000 }).then(() => true, () => false), 'tentar de novo carrega o jogo'); await c3.close(); }

// revisão (fichas vencidas: volta a data de conclusão em 2 dias)
await p.evaluate(k => { const e = JSON.parse(localStorage.getItem(k)); for (const m of Object.values(e.missoes)) if (m.concluidaEm) m.concluidaEm -= 2 * 86400000; localStorage.setItem(k, JSON.stringify(e)); }, CHAVE);
await p.goto(`${BASE}#/revisao`); await p.reload();
await p.locator('.foco-corpo h1').waitFor();
ok(await p.locator('.foco-corpo .fichas label').count() >= 3, 'revisão mostra uma ficha');

// "Já sei um pouco" num navegador limpo libera o ato 2
const ctx2 = await b.newContext({ viewport: { width: 390, height: 844 }, locale: 'pt-BR', isMobile: true, hasTouch: true });
const q = await ctx2.newPage(); p.setDefaultTimeout(6000);
q.on('pageerror', e => erros.push(e.message));
await q.goto(`${BASE}#/diagnostico/2`);
const ato2 = C.mundos.filter(m => m.ato === 2);
for (const id of [0, 1, 2, 3].map(k => ato2[k % ato2.length].missoes[(k + Math.floor(k / ato2.length)) % 2])) {
  const ex = C.missoes[id].revisao[0];
  await q.locator('.foco-corpo .fichas label').nth(ex.opcoes.findIndex(o => o.certa)).click();
  await q.locator('.piso-botoes .btn').click();
}
await q.goto(BASE);
await q.locator('.entrada h1').waitFor();
ok(await q.locator('.mapa a[href="#/mundo/5"]').count() === 1, 'diagnóstico liberou o ato 2');
ok(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'celular sem rolagem lateral');

// inglês
await q.goto(`${BASE}?lang=en`);
await q.locator('.entrada h1').waitFor();
ok(/Start|Continue/.test(await q.locator('.entrada .btn').textContent()), 'inglês pelo ?lang=en');
ok(await q.evaluate(() => document.documentElement.lang) === 'en', 'lang="en" no html');

ok(!erros.length, 'sem erros de JavaScript: ' + erros.join(' | '));
await b.close();
console.log(`jogo: ${oks} verificações certas, ${falhas} falhas`);
process.exit(falhas ? 1 : 0);
