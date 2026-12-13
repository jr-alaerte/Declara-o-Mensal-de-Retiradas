#!/usr/bin/env python3
"""Monta um estudo autocontido: injeta um fragmento de conteúdo no template.

Por que existe: o CSS e o JavaScript do Atlas ficam no template. Escrever só o
conteúdo (seções, textos e SVGs) evita reescrever o CSS e o JS do template (dezenas de KB) a cada estudo
e garante que todos os estudos compartilhem o mesmo sistema visual testado.

Uso:
  python scripts/build_study.py conteudo.html -o estudo.html

O fragmento começa com metadados em comentários HTML:
  <!-- atlas:title = Do tribunal à casa do Pai — Romanos 8:1-17 -->
  <!-- atlas:description = Estudo visual de Romanos 8:1-17 ... -->
  <!-- atlas:destaque = terracota -->   (opcional: terracota | petroleo | dourado)
Depois vem o HTML que ficará dentro de <main> (hero, seções, fontes).
Um <style> próprio do estudo pode vir no fragmento; ele é preservado.
"""
import argparse
import html
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TEMPLATE = RAIZ / "templates" / "study-template.html"
DESTAQUES = {
    "terracota": ("var(--terracota)", "var(--terracota-escura)"),
    "petroleo": ("var(--petroleo)", "var(--petroleo-escuro)"),
    "dourado": ("var(--dourado-escuro)", "var(--dourado-escuro)"),
}


def main() -> None:
    ap = argparse.ArgumentParser(description="Monta o HTML final do estudo a partir do fragmento de conteúdo.")
    ap.add_argument("conteudo", help="Arquivo com o fragmento de conteúdo (HTML).")
    ap.add_argument("-o", "--saida", required=True, help="Arquivo HTML final.")
    ap.add_argument("--template", default=str(TEMPLATE))
    ap.add_argument("--sem-fontes", action="store_true",
                    help="Não embute a fonte tipográfica (arquivo ~125 KB menor; usa fontes do sistema).")
    a = ap.parse_args()

    tpl = Path(a.template).read_text(encoding="utf-8")
    # Fonte tipográfica (Gentium Book Plus, licença OFL) embutida como data URI: o estudo
    # continua sendo um arquivo só, sem rede. Sem o arquivo, valem as fontes do sistema.
    fontes = Path(__file__).resolve().parent.parent / "assets" / "fontes.css"
    if "/*ATLAS:FONTES*/" in tpl and fontes.exists() and not a.sem_fontes:
        tpl = tpl.replace("/*ATLAS:FONTES*/", fontes.read_text(encoding="utf-8").strip(), 1)
    frag = Path(a.conteudo).read_text(encoding="utf-8")

    meta = dict((k.lower(), v.strip()) for k, v in re.findall(r"<!--\s*atlas:([\w-]+)\s*=\s*(.*?)\s*-->", frag))
    frag = re.sub(r"<!--\s*atlas:[\w-]+\s*=.*?-->\s*", "", frag)
    if "title" not in meta:
        sys.exit("ERRO: falta o metadado <!-- atlas:title = ... --> no início do fragmento.")
    if "<main" in frag or "<body" in frag or "<html" in frag:
        sys.exit("ERRO: o fragmento deve conter só o interior de <main> (sem <html>, <body> ou <main>).")

    ini, fim = "<!--ATLAS:CONTENT-->", "<!--/ATLAS:CONTENT-->"
    if ini not in tpl or fim not in tpl:
        sys.exit("ERRO: template sem os marcadores ATLAS:CONTENT.")
    antes, resto = tpl.split(ini, 1)
    _, depois = resto.split(fim, 1)
    out = antes + "\n" + frag.strip() + "\n" + depois

    out = re.sub(r"<!--ATLAS:TITLE-->.*?<!--/ATLAS:TITLE-->", lambda m: html.escape(meta["title"], quote=False), out, flags=re.S)
    desc = html.escape(meta.get("description", meta["title"]), quote=True)
    out = out.replace('content="[[ATLAS:DESCRIPTION]]"', f'content="{desc}"')
    cor = meta.get("destaque", "terracota").lower()
    if cor not in DESTAQUES:
        sys.exit(f"ERRO: destaque desconhecido '{cor}'. Use: {', '.join(DESTAQUES)}.")
    if cor != "terracota":
        c1, c2 = DESTAQUES[cor]
        out = out.replace("--destaque:var(--terracota); --destaque-escuro:var(--terracota-escura);",
                          f"--destaque:{c1}; --destaque-escuro:{c2};")

    Path(a.saida).write_text(out, encoding="utf-8")
    print(f"OK: {a.saida} ({len(out.encode('utf-8'))/1024:.0f} KB). Agora rode: python scripts/validate_study.py {a.saida} --evidencias <registro>.json")


if __name__ == "__main__":
    main()
