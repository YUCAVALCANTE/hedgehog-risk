// Ajudante dos testes do Hedgehog.risk: responde cada tipo de exercício pela interface, usando a resposta certa do conteúdo.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
export const RAIZ = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
export const C = JSON.parse(fs.readFileSync(path.join(RAIZ, 'conteudo/jogo.json'), 'utf8'));
const tx = (o, l = 'pt') => typeof o === 'string' ? o : o[l];
const limpa = s => s.replace(/\*\*/g, '').replace(/\s+/g, ' ').trim();

export async function responder(p, ex, certo = true) {
  const corpo = p.locator('.foco-corpo');
  if (ex.tipo === 'escolha') {
    const i = ex.opcoes.findIndex(o => o.certa === certo);
    await corpo.locator('.fichas label').nth(i).click();
  } else if (ex.tipo === 'multipla') {
    for (const [i, o] of ex.opcoes.entries()) if (o.certa) await corpo.locator('.fichas label').nth(i).click();
  } else if (ex.tipo === 'classificar') {
    for (const [i, it] of ex.itens.entries()) {
      let k = ex.categorias.findIndex(c => c.id === it.cat);
      if (!certo && i === 0) k = (k + 1) % ex.categorias.length; // erra de propósito o primeiro item
      await corpo.locator('fieldset.item-cl').nth(i).locator('.gaveta-op').nth(k).click();
    }
  } else if (ex.tipo === 'ordenar') {
    const certos = ex.itens.map(o => limpa(tx(o)));
    for (let pos = 0; pos < certos.length; pos++) {
      for (let g = 0; g < 20; g++) {
        const atuais = (await corpo.locator('.ord-item .ft').allTextContents()).map(limpa);
        const onde = atuais.indexOf(certos[pos]);
        if (onde === pos) break;
        await corpo.locator('.ord-item').nth(onde).locator('.ord-btn').first().click();
      }
    }
  } else if (ex.tipo === 'lab') {
    // aplica na bancada a solução escrita no conteúdo (a mesma que testes/contas.mjs confere sem navegador)
    await aplicarLab(corpo, ex.solucao);
  } else if (ex.tipo === 'numero') {
    await corpo.locator('input.num-campo').fill(String(ex.resposta).replace('.', ','));
  } else if (ex.tipo === 'conversa') {
    // segue a conversa até um fim seguro; na versão errada, entrega algo no primeiro passo em que dá
    for (const ps of ex.passos) {
      const de = ef => ps.opcoes.findIndex(o => o.efeito === ef), k = de('segue') >= 0 ? de('segue') : de('fim');
      if (!certo && de('cai') >= 0) { await corpo.locator('.cv-acoes [data-op]').nth(de('cai')).click(); return; }
      await corpo.locator('.cv-acoes [data-op]').nth(k).click();
      if (ps.opcoes[k].efeito === 'fim') break;
    }
  } else if (ex.tipo === 'trecho') {
    await corpo.locator('.clausula').nth(ex.clausulas.findIndex(c => c.certa === certo)).click();
    await corpo.locator('.ap-ver label').nth(ex.veredictos.findIndex(v => v.certa)).click();
  } else throw new Error('tipo ' + ex.tipo);
}

export async function aplicarLab(onde, solucao) {
  const lab = onde.locator('.bancada').first();
  await lab.waitFor();
  await lab.evaluate((el, sol) => el.resolver(sol), solucao);
}

export const CHAVE = 'hedgehog-risk:v1';
export const botao = (p, nome) => p.locator('.piso-botoes .btn', { hasText: nome });

// Joga uma missão inteira; devolve a página na tela de fim
export async function jogarMissao(p, base, id, { aoExercicio } = {}) {
  const mi = C.missoes[id];
  // começa do início da missão (sem retomar de onde parou) e recarrega a página
  await p.evaluate(([m, k]) => { try { const e = JSON.parse(localStorage.getItem(k)); if (e?.missoes?.[m]) { e.missoes[m].passo = 0; localStorage.setItem(k, JSON.stringify(e)); } } catch { /* nada */ } }, [id, CHAVE]).catch(() => {});
  await p.goto(`${base}?m=${id}#/missao/${id}`);
  await botao(p, 'Começar a missão').click();
  for (const [k, ex] of [...mi.etapas, mi.transf].entries()) {
    await p.locator('.foco-corpo h1').waitFor();
    if (aoExercicio) await aoExercicio(ex, k);
    await responder(p, ex);
    await botao(p, 'Verificar').click();
    await p.locator('.retorno.ok').waitFor({ timeout: 3000 }).catch(async () => {
      throw new Error(`${id} exercício ${k + 1} (${ex.tipo}) não ficou certo: ${await p.locator('.retorno').textContent().catch(() => '')}`);
    });
    await botao(p, 'Seguir').click();
  }
  await botao(p, 'Guardar e concluir').click();
  await p.locator('.fim').waitFor();
}

export async function fazerProjeto(p, base, qual = 0, aoPasso) {
  await p.goto(`${base}?c=${qual}#/projeto`);
  await p.locator('.comunidades label').nth(qual).click();
  await botao(p, 'Começar o projeto').click();
  for (const [k, d] of C.projeto.casos[qual].decisoes.entries()) {
    await p.locator('.foco-corpo h1').waitFor();
    if (aoPasso) await aoPasso(d, k);
    if (d.lab) {
      await responder(p, d.lab);
      await botao(p, 'Registrar').click();
      continue;
    }
    const melhor = d.opcoes.reduce((m, o, i) => o.pontos > d.opcoes[m].pontos ? i : m, 0);
    await p.locator('.foco-corpo .fichas label').nth(melhor).click();
    await botao(p, 'Registrar').click();
  }
  await p.locator('.parecer').waitFor();
}

// Numa missão já começada, avança até a primeira pergunta em que dá para errar de propósito; devolve essa pergunta
export async function irAtePergunta(p, id) {
  for (const ex of C.missoes[id].etapas) {
    if (['escolha', 'classificar'].includes(ex.tipo)) return ex;
    await responder(p, ex); await botao(p, 'Verificar').click(); await p.locator('.retorno.ok').waitFor(); await botao(p, 'Seguir').click();
  }
  throw new Error(`${id} não tem pergunta para errar`);
}
