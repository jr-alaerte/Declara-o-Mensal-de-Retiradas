#!/usr/bin/env node
/**
 * Exporta um estudo para PDF (A4), usando a folha de estilos de impressão do template:
 * camadas abertas, numeração de páginas, endereços das fontes por extenso.
 *
 *   node scripts/export_pdf.mjs estudo.html [saida.pdf]
 *
 * Requer Node com Playwright (Chromium). Sem ele, o mesmo resultado sai pelo
 * botão "Imprimir" do estudo → "Salvar como PDF" no navegador.
 */
import { createRequire } from 'module';
import path from 'path';
import fs from 'fs';

const [arquivo, saidaArg] = process.argv.slice(2);
if (!arquivo) { console.error('Uso: node scripts/export_pdf.mjs estudo.html [saida.pdf]'); process.exit(2); }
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

await navegador.close();
