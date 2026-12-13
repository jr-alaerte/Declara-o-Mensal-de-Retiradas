#!/usr/bin/env node
/* Inspeção de renderização de um estudo do Atlas Bíblico Visual (opcional).

   Abre o HTML local em celular e desktop, tira capturas de tela e testa o que
   só aparece renderizado: transbordo horizontal, textos de SVG cortados ou
   sobrepostos, erros de console, requisições externas, alvos de toque pequenos
   e o funcionamento das interações (diagramas, referências, camadas, panorama,
   teclado). Requer Node + Playwright com Chromium. Se não houver, o script
   avisa e sai com código 2: registre então a inspeção visual como pendente.

   Uso:  node scripts/check_render.mjs estudo.html [--out pasta-das-capturas]
*/
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const args = process.argv.slice(2);
const arquivo = args.find(a => !a.startsWith('--'));
const iOut = args.indexOf('--out');
if (!arquivo) { console.error('Uso: node scripts/check_render.mjs estudo.html [--out pasta]'); process.exit(2); }
const out = iOut >= 0 ? args[iOut + 1] : path.join(path.dirname(path.resolve(arquivo)), 'capturas');

let chromium;
try {
  const require = createRequire(import.meta.url);
  ({ chromium } = require('playwright'));
} catch {
  console.error('Playwright não está disponível neste ambiente. Inspeção de renderização PENDENTE (não a declare como feita).');
  process.exit(2);
}

fs.mkdirSync(out, { recursive: true });
const url = pathToFileURL(path.resolve(arquivo)).href;
const base = path.basename(arquivo, path.extname(arquivo));
const perfis = [
  { nome: 'celular', viewport: { width: 375, height: 812 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  { nome: 'desktop', viewport: { width: 1366, height: 900 }, deviceScaleFactor: 1 },
];
const relatorio = { arquivo, perfis: [], erros: [], avisos: [] };
const erro = m => relatorio.erros.push(m);
const aviso = m => relatorio.avisos.push(m);

let browser;
try { browser = await chromium.launch(); }
catch (e) { console.error('Não foi possível iniciar o Chromium: ' + e.message + '\nInspeção de renderização PENDENTE.'); process.exit(2); }

for (const perfil of perfis) {
  const { nome, ...opts } = perfil;
  const ctx = await browser.newContext({ ...opts, reducedMotion: 'reduce' });
  const page = await ctx.newPage();
  const r = { perfil: nome, console: [], externas: [] };
  page.on('console', m => { if (m.type() === 'error') r.console.push(m.text()); });
  page.on('pageerror', e => r.console.push(String(e)));
  page.on('request', q => { const u = q.url(); if (!u.startsWith('file:') && !u.startsWith('data:') && !u.startsWith('about:')) r.externas.push(u); });
  await page.goto(url);
  await page.waitForTimeout(300);

  // 1. transbordo horizontal e elementos que saem da tela
  r.layout = await page.evaluate(() => {
    const vw = document.documentElement.clientWidth;
    const fora = [];
    for (const el of document.querySelectorAll('main *')) {
      if (el.closest('svg') && el.tagName.toLowerCase() !== 'svg') continue;
      if (el.closest('.rolavel')) continue;
      const b = el.getBoundingClientRect();
      if (b.width && (b.right > vw + 2 || b.left < -2)) fora.push(`${el.tagName.toLowerCase()}.${(el.getAttribute('class') || '').split(' ')[0]} (${Math.round(b.left)}→${Math.round(b.right)} de ${vw})`);
    }
    return { transbordo: document.documentElement.scrollWidth - vw, fora: fora.slice(0, 8) };
  });
  if (r.layout.transbordo > 1) erro(`[${nome}] a página transborda ${r.layout.transbordo}px na horizontal: ${r.layout.fora.join('; ')}`);

  // 2. textos de SVG: tamanho efetivo, corte e sobreposição
  r.svg = await page.evaluate(() => {
    const prob = [];
    document.querySelectorAll('svg[role="img"]').forEach((svg, i) => {
      const sb = svg.getBoundingClientRect();
      if (!sb.width) return;
      const nome = (svg.querySelector('title') || {}).textContent || `svg ${i + 1}`;
      const ts = [...svg.querySelectorAll('text')].filter(t => t.getBoundingClientRect().width > 0);
      const caixas = ts.map(t => ({ t, b: t.getBoundingClientRect() }));
      const rolavel = svg.closest('.rolavel');
      for (const { t, b } of caixas) {
        if (!rolavel && (b.left < sb.left - 1 || b.right > sb.right + 1 || b.top < sb.top - 1 || b.bottom > sb.bottom + 1))
          prob.push({ tipo: 'corte', svg: nome, texto: t.textContent.trim().slice(0, 40) });
        const px = parseFloat(getComputedStyle(t).fontSize) * (sb.width / (svg.viewBox.baseVal.width || sb.width));
        if (!rolavel && px < 9) prob.push({ tipo: 'pequeno', svg: nome, texto: t.textContent.trim().slice(0, 40), px: +px.toFixed(1) });
      }
      for (let a = 0; a < caixas.length; a++) for (let c = a + 1; c < caixas.length; c++) {
        const A = caixas[a].b, B = caixas[c].b;
        const w = Math.min(A.right, B.right) - Math.max(A.left, B.left), h = Math.min(A.bottom, B.bottom) - Math.max(A.top, B.top);
        if (w > 3 && h > 3 && w * h > 0.18 * Math.min(A.width * A.height, B.width * B.height))
          prob.push({ tipo: 'sobreposicao', svg: nome, texto: caixas[a].t.textContent.trim().slice(0, 28) + ' × ' + caixas[c].t.textContent.trim().slice(0, 28) });
      }
    });
    return prob;
  });
  for (const p of r.svg) {
    const msg = `[${nome}] SVG “${p.svg}”: ${p.tipo === 'corte' ? 'texto cortado' : p.tipo === 'pequeno' ? `texto com ${p.px}px efetivos` : 'textos sobrepostos'} — “${p.texto}”`;
    p.tipo === 'pequeno' ? aviso(msg) : erro(msg);
  }

  // 3. alvos de toque
  r.toque = await page.evaluate(() => [...document.querySelectorAll('button, summary, a.ref, .chip')]
    .filter(e => e.offsetParent !== null).map(e => ({ e, b: e.getBoundingClientRect() }))
    .filter(x => x.b.height < 24 && !x.e.matches('a.ref, .termo > button')).map(x => (x.e.textContent || '').trim().slice(0, 30) + ` (${Math.round(x.b.height)}px)`).slice(0, 6));
  if (nome === 'celular' && r.toque.length) aviso(`[celular] alvos de toque baixos: ${r.toque.join('; ')}`);
  // partes de diagrama: a área que responde ao toque (pintada ou rect.f-nada) precisa ter ao menos 24 px
  r.toque_diagrama = await page.evaluate(() => [...document.querySelectorAll('.alvo')]
    .map(a => ({ id: a.getAttribute('data-alvo'), b: a.getBoundingClientRect() }))
    .filter(x => x.b.width && (x.b.width < 24 || x.b.height < 24))
    .map(x => `${x.id} (${Math.round(x.b.width)}×${Math.round(x.b.height)}px)`).slice(0, 6));
  if (nome === 'celular' && r.toque_diagrama.length) aviso(`[celular] partes de diagrama pequenas para o dedo: ${r.toque_diagrama.join('; ')}. Aumente o alvo ou cubra a cena com um rect.f-nada.`);

  // 4. capturas: a página inteira (para ver o ritmo) e um recorte por seção e por figura (para ler)
  await page.screenshot({ path: path.join(out, `${base}-${nome}.png`), fullPage: true });
  const pasta = path.join(out, `${base}-${nome}-recortes`);
  fs.mkdirSync(pasta, { recursive: true });
  for (const f of fs.readdirSync(pasta)) if (f.endsWith('.png')) fs.unlinkSync(path.join(pasta, f));
  const pecas = await page.$$('header.hero, main > section, main > header, .fig');
  let k = 0;
  for (const el of pecas) {
    const b = await el.boundingBox();
    if (!b || b.width < 10 || b.height < 10) continue;
    const cls = (await el.getAttribute('class') || '').split(' ')[0];
    const id = await el.getAttribute('id') || cls || (await el.evaluate(e => e.tagName.toLowerCase()));
    k += 1;
    // seções muito altas: corta em telas para que cada imagem continue legível
    if (b.height > 2400) {
      for (let y = 0, j = 1; y < b.height; y += 1800, j++)
        await page.screenshot({ path: path.join(pasta, `${String(k).padStart(2, '0')}-${id}-${j}.png`), fullPage: true,
          clip: { x: b.x, y: b.y + y, width: b.width, height: Math.min(1800, b.height - y) } });
    } else {
      await el.screenshot({ path: path.join(pasta, `${String(k).padStart(2, '0')}-${id}.png`) });
    }
  }
  r.recortes = k;

  // 5. interações
  const it = r.interacoes = {};
  const chips = await page.$$('.explora-chips .chip');
  it.diagramas = chips.length;
  if (chips.length > 1) {
    const box = await page.$('[data-explora]');
    const antes = await box.$eval('.explora-item.ativo', e => e.id);
    await (await box.$$('.chip'))[1].click();
    const depois = await box.$eval('.explora-item.ativo', e => e.id);
    if (antes === depois) erro(`[${nome}] diagrama explorável não troca de painel ao acionar o botão.`);
    const alvo = await box.$('.alvo');
    if (alvo) {
      await alvo.scrollIntoViewIfNeeded();
      const b = await alvo.boundingBox();
      if (b) { nome === 'celular' ? await page.touchscreen.tap(b.x + b.width / 2, b.y + b.height / 2) : await page.mouse.click(b.x + b.width / 2, b.y + b.height / 2); }
      const viaAlvo = await box.$eval('.explora-item.ativo', e => e.id);
      const esperado = await alvo.getAttribute('data-alvo');
      if (viaAlvo !== esperado) erro(`[${nome}] tocar no diagrama não abriu o detalhe correspondente (${esperado}).`);
    }
    await (await box.$$('.chip'))[0].focus();
    await page.keyboard.press('ArrowRight');
    const viaTecla = await box.$eval('.explora-item.ativo', e => e.id);
    it.teclado_diagrama = viaTecla !== (await box.$eval('.explora-item', e => e.id));
    if (!it.teclado_diagrama) erro(`[${nome}] setas do teclado não navegam entre as partes do diagrama.`);
  }
  const det = await page.$('main details:not([open]) > summary');
  if (det) {
    await det.scrollIntoViewIfNeeded(); await det.focus(); await page.keyboard.press('Enter');
    it.camada_teclado = await det.evaluate(s => s.parentElement.open);
    if (!it.camada_teclado) erro(`[${nome}] camada expansível não abre com Enter.`);
    await page.keyboard.press('Enter');
    if (await det.evaluate(s => s.parentElement.open)) erro(`[${nome}] camada expansível não recolhe.`);
  }
  // a primeira referência visível (uma dentro de camada fechada não pode ser tocada)
  const refs = await page.$$('a.ref'); let ref = null;
  for (const r of refs) { if (await r.isVisible()) { ref = r; break; } }
  if (!ref && refs.length) {
    await refs[0].evaluate(el => { let d = el.closest('details'); while (d) { d.open = true; d = d.parentElement.closest('details'); } });
    ref = refs[0];
  }
  if (ref) {
    await ref.scrollIntoViewIfNeeded(); await ref.click();
    const pop = await page.$('.ref-pop');
    it.referencia = !!pop;
    if (!pop) erro(`[${nome}] a referência não abre a prévia da fonte.`);
    else {
      const pb = await pop.boundingBox(); const vw = page.viewportSize().width;
      if (pb.x < 0 || pb.x + pb.width > vw + 1) erro(`[${nome}] prévia da fonte sai da tela.`);
      it.referencia_tem_link = await pop.$$eval('a[href^="http"]', a => a.length) > 0;
      await page.screenshot({ path: path.join(out, `${base}-${nome}-referencia.png`) });
      await page.keyboard.press('Escape');
      if (await page.$('.ref-pop')) erro(`[${nome}] a prévia da fonte não fecha com Esc.`);
    }
  }
  const modo = await page.$('#btn-modo');
  if (modo) {
    const h0 = await page.evaluate(() => document.documentElement.scrollHeight);
    await modo.click(); await page.waitForTimeout(100);
    const h1 = await page.evaluate(() => document.documentElement.scrollHeight);
    it.panorama_reduz = +(h1 / h0).toFixed(2);
    if (h1 >= h0) erro(`[${nome}] o modo Panorama não reduz o conteúdo.`);
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: path.join(out, `${base}-${nome}-panorama.png`), fullPage: true });
    await modo.click();
  }
  if (nome === 'celular') {
    const menu = await page.$('#btn-menu');
    if (menu && await menu.isVisible()) {
      await menu.click();
      it.menu = await page.$eval('#indice', n => getComputedStyle(n).display !== 'none' && n.querySelectorAll('a').length > 0);
      if (!it.menu) erro('[celular] o botão “Seções” não abre o índice.');
      await page.keyboard.press('Escape');
    }
  }
  // foco visível por teclado
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.keyboard.press('Tab');
  it.primeiro_foco = await page.evaluate(() => (document.activeElement && document.activeElement.className) || '');
  r.links_externos = await page.$$eval('ol.fontes a[href^="http"]', a => a.length);
  if (r.console.length) erro(`[${nome}] erros de console: ${r.console.slice(0, 3).join(' | ')}`);
  if (r.externas.length) erro(`[${nome}] o estudo fez requisições externas ao abrir: ${[...new Set(r.externas)].slice(0, 3).join(', ')}`);
  relatorio.perfis.push(r);
  await ctx.close();
}

// sem JavaScript: o conteúdo principal continua disponível?
{
  const ctx = await browser.newContext({ viewport: { width: 1366, height: 900 }, javaScriptEnabled: false });
  const page = await ctx.newPage(); await page.goto(url);
  const s = await page.evaluate(() => ({
    // palavras visíveis em <main> sem JavaScript: deve ficar perto da contagem com JS (nada escondido)
    palavras: document.querySelector('main').innerText.split(/\s+/).length,
    itensVisiveis: [...document.querySelectorAll('.explora-item')].filter(e => e.offsetParent !== null).length,
    itens: document.querySelectorAll('.explora-item').length,
    figuras: [...document.querySelectorAll('.fig')].filter(e => getComputedStyle(e).opacity === '1').length,
    totalFig: document.querySelectorAll('.fig').length,
  }));
  relatorio.sem_js = s;
  if (s.itens && s.itensVisiveis < s.itens) erro('Sem JavaScript, parte dos detalhes dos diagramas fica inacessível.');
  if (s.figuras < s.totalFig) erro('Sem JavaScript, há figuras invisíveis.');
  await ctx.close();
}
await browser.close();

fs.writeFileSync(path.join(out, `${base}-render.json`), JSON.stringify(relatorio, null, 1));
for (const e of relatorio.erros) console.log('ERRO  ' + e);
for (const a of relatorio.avisos) console.log('AVISO ' + a);
console.log(`Capturas e relatório em: ${out} (recortes legíveis por seção e figura em *-recortes/)`);
console.log(`Resultado: ${relatorio.erros.length ? 'REPROVADO' : 'APROVADO'} — ${relatorio.erros.length} erro(s), ${relatorio.avisos.length} aviso(s). Abra as capturas e olhe: a máquina não julga composição.`);
process.exit(relatorio.erros.length ? 1 : 0);
