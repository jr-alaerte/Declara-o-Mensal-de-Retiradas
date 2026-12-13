#!/usr/bin/env node
/**
 * Exporta um estudo para PDF (A4), usando a folha de estilos de impressão do template:
 * camadas abertas, numeração de páginas, endereços das fontes por extenso.
 *
 *   node scripts/export_pdf.mjs estudo.html [saida.pdf] [--capturas pasta]
 *
 * Requer Node com Playwright (Chromium). Sem ele, o mesmo resultado sai pelo
 * botão "Imprimir" do estudo → "Salvar como PDF" no navegador.
 * Com --capturas, grava também um PNG por página, para revisão visual.
 */
import { createRequire } from 'module';
import path from 'path';
import fs from 'fs';

const args = process.argv.slice(2);
const iCap = args.indexOf('--capturas');
const pastaCap = iCap >= 0 ? args.splice(iCap, 2)[1] : null;
const [arquivo, saidaArg] = args;
if (!arquivo) { console.error('Uso: node scripts/export_pdf.mjs estudo.html [saida.pdf] [--capturas pasta]'); process.exit(2); }
const saida = saidaArg || arquivo.replace(/\.html?$/i, '') + '.pdf';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); }
catch { console.error('Playwright não está disponível. Use o botão "Imprimir" do estudo e escolha "Salvar como PDF".'); process.exit(2); }

const navegador = await chromium.launch();
const pagina = await navegador.newPage({ viewport: { width: 794, height: 1123 } });
await pagina.goto('file://' + path.resolve(arquivo));
await pagina.emulateMedia({ media: 'print' });
await pagina.evaluate(() => { document.querySelectorAll('details').forEach(d => { d.open = true; }); return document.fonts.ready; });
await pagina.pdf({ path: saida, preferCSSPageSize: true, printBackground: true });
const bytes = fs.readFileSync(saida);
const paginas = (bytes.toString('latin1').match(/\/Type\s*\/Page[^s]/g) || []).length;
console.log(`OK: ${saida} — ${paginas} página(s), ${Math.round(bytes.length / 1024)} KB.`);

if (pastaCap) {
  // Uma imagem por página: fatia a página renderizada em mídia de impressão na altura útil da folha.
  fs.mkdirSync(pastaCap, { recursive: true });
  const util = { w: 794 - 2 * 60, h: 1123 - 64 - 72 }; // área útil aproximada (margens do @page a 96 dpi)
  await pagina.setViewportSize({ width: util.w, height: util.h });
  const total = await pagina.evaluate(() => document.documentElement.scrollHeight);
  const n = Math.min(Math.ceil(total / util.h), 60);
  for (let i = 0; i < n; i++) {
    await pagina.evaluate(y => window.scrollTo(0, y), i * util.h);
    await pagina.screenshot({ path: path.join(pastaCap, `trecho-${String(i + 1).padStart(2, '0')}.png`) });
  }
  console.log(`Capturas (aproximação da paginação, para revisão visual): ${pastaCap} — ${n} imagem(ns).`);
}
await navegador.close();
