#!/usr/bin/env python3
"""Valida um estudo do Atlas Bíblico Visual antes da entrega.

Confere o que pode ser conferido por máquina: lacunas esquecidas, recursos
externos, âncoras quebradas, atribuições sem fonte, citações literais sem
lastro no registro de evidências, SVGs sem descrição acessível e volume de
texto na leitura principal. Não substitui a revisão teológica nem a visual.

Uso:
  python scripts/validate_study.py estudo.html
  python scripts/validate_study.py estudo.html --evidencias registro-evidencias.json
  python scripts/validate_study.py estudo.html --json     # saída para máquina

Código de saída: 0 sem erros (avisos não reprovam); 1 com erros.
Apenas biblioteca padrão do Python.
"""
import argparse
import json
import re
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

VAZIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
CLASSES_FONTE = {"biblia", "primaria", "secundaria", "academica", "fornecida", "dados"}
TIPOS = {"literal", "parafrase", "sintese", "secundaria", "fornecido"}
# Traduções com direitos reservados: reproduzir trechos longos exige autorização.
PROTEGIDAS = {"NVI", "ARA", "NAA", "NVT", "NTLH", "ACF", "ARC", "A21", "KJA", "BJ", "NBV", "TEB", "ESV", "NIV", "NASB", "CSB", "NLT"}


class No:
    def __init__(self, tag, attrs=None, pai=None):
        self.tag, self.attrs, self.pai, self.filhos = tag, dict(attrs or {}), pai, []

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def tem(self, c):
        return c in self.classes()

    def todos(self):
        for f in self.filhos:
            if isinstance(f, No):
                yield f
                yield from f.todos()

    def texto(self, pular=()):
        out = []
        for f in self.filhos:
            if isinstance(f, str):
                out.append(f)
            elif f.tag not in ("script", "style") and not any(p(f) for p in pular):
                out.append(f.texto(pular))
        return "".join(out)

    def ancestral(self, pred):
        p = self.pai
        while p is not None:
            if pred(p):
                return p
            p = p.pai
        return None


class Arvore(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.raiz = No("#doc")
        self.atual = self.raiz
        self.bruto_style, self.bruto_script = [], []

    def handle_starttag(self, tag, attrs):
        n = No(tag, attrs, self.atual)
        self.atual.filhos.append(n)
        if tag not in VAZIOS:
            self.atual = n

    def handle_startendtag(self, tag, attrs):
        self.atual.filhos.append(No(tag, attrs, self.atual))

    def handle_endtag(self, tag):
        p = self.atual
        while p is not None and p.tag != tag:
            p = p.pai
        if p is not None and p.pai is not None:
            self.atual = p.pai

    def handle_data(self, data):
        if self.atual.tag == "style":
            self.bruto_style.append(data)
        elif self.atual.tag == "script":
            self.bruto_script.append(data)
        self.atual.filhos.append(data)


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'").replace("—", "-").replace("–", "-")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def palavras(s):
    return len(re.findall(r"\w+", s, flags=re.UNICODE))


def validar(caminho, evidencias=None):
    bruto = Path(caminho).read_text(encoding="utf-8")
    arv = Arvore()
    arv.feed(bruto)
    doc = arv.raiz
    nos = list(doc.todos())
    erros, avisos, info = [], [], {}

    def E(cod, msg):
        erros.append(f"[{cod}] {msg}")

    def A(cod, msg):
        avisos.append(f"[{cod}] {msg}")

    # --- E01 lacunas -----------------------------------------------------
    lac = re.findall(r"\[\[[^\]]{0,80}\]\]", bruto)
    if lac:
        E("E01", f"{len(lac)} lacuna(s) do template não preenchida(s), ex.: {lac[0]}")
    if "ATLAS:CONTENT" in bruto or "ESQUELETO DE CONTEÚDO" in bruto:
        E("E01", "restos do esqueleto do template (marcadores ATLAS ou comentário de instruções).")
    if re.search(r"lorem ipsum", bruto, re.I):
        E("E01", "texto de preenchimento (lorem ipsum).")

    # --- E02 recursos externos -------------------------------------------
    ext = re.compile(r"^(https?:)?//", re.I)
    for n in nos:
        a = n.attrs
        if n.tag == "script" and a.get("src"):
            E("E02", f"script externo: {a['src']} — o estudo deve ser autocontido.")
        if n.tag == "link" and (a.get("rel") or "").lower() in ("stylesheet", "preload", "preconnect", "icon") and a.get("href"):
            E("E02", f"<link> para recurso externo: {a['href']}")
        if n.tag in ("img", "image", "iframe", "video", "audio", "source", "embed", "object", "use"):
            alvo = a.get("src") or a.get("href") or a.get("xlink:href") or a.get("data") or ""
            if ext.match(alvo):
                E("E02", f"<{n.tag}> carrega recurso remoto: {alvo}")
    css = "\n".join(arv.bruto_style) + "\n".join(n.attrs.get("style", "") for n in nos)
    if re.search(r"@import|url\(\s*['\"]?(https?:)?//", css, re.I):
        E("E02", "CSS carrega recurso remoto (@import ou url(http…)). Use fontes do sistema.")
    js = "\n".join(arv.bruto_script)
    if re.search(r"\bfetch\s*\(|XMLHttpRequest|\bimport\s*\(|localStorage|sessionStorage", js):
        A("A02", "o script usa rede ou armazenamento do navegador; isso costuma falhar em Artifacts e ao abrir o arquivo local.")

    # --- E09 estrutura básica --------------------------------------------
    html_no = next((n for n in nos if n.tag == "html"), None)
    if not html_no or not (html_no.attrs.get("lang") or "").lower().startswith("pt"):
        E("E09", 'falta lang="pt-BR" em <html>.')
    if not any(n.tag == "meta" and n.attrs.get("name") == "viewport" for n in nos):
        E("E09", "falta <meta name=viewport> (responsividade).")
    titulo = next((n for n in nos if n.tag == "title"), None)
    if not titulo or not titulo.texto().strip():
        E("E09", "falta <title>.")
    h1 = [n for n in nos if n.tag == "h1"]
    if len(h1) != 1:
        E("E09", f"o estudo deve ter exatamente um <h1> (encontrados: {len(h1)}).")

    # --- ids e âncoras ----------------------------------------------------
    ids = {}
    for n in nos:
        i = n.attrs.get("id")
        if i:
            if i in ids:
                E("E03", f'id duplicado: "{i}".')
            ids[i] = n
    for n in nos:
        if n.tag == "a":
            hrf = n.attrs.get("href") or ""
            if hrf.startswith("#") and len(hrf) > 1 and hrf[1:] not in ids:
                E("E03", f'âncora quebrada: href="{hrf}".')
            if hrf in ("", "#") or hrf.lower().startswith("javascript:"):
                E("E03", f'link sem destino real: "{n.texto().strip()[:40]}".')
        alvo = n.attrs.get("data-alvo")
        if alvo and alvo not in ids:
            E("E03", f'data-alvo="{alvo}" não corresponde a nenhum .explora-item.')
    secoes = [n for n in nos if n.tag == "section" and n.tem("bloco")]
    for s in secoes:
        if not s.attrs.get("id") or not s.attrs.get("data-nav"):
            E("E11", "toda <section class=bloco> precisa de id e data-nav (índice do estudo).")
        if not any(f.tem("gist") for f in s.todos()):
            A("A05", f'seção "{s.attrs.get("data-nav", "?")}" sem .gist (frase-síntese usada no modo Panorama).')

    # --- fontes e atribuições --------------------------------------------
    listas = [n for n in nos if n.tag == "ol" and n.tem("fontes")]
    fontes = {}
    for ol in listas:
        for li in ol.filhos:
            if isinstance(li, No) and li.tag == "li":
                fid = li.attrs.get("id")
                if not fid:
                    E("E07", "item de fonte sem id.")
                    continue
                fontes[fid] = li
                cl = li.attrs.get("data-classe")
                if cl not in CLASSES_FONTE:
                    E("E07", f'fonte #{fid}: data-classe ausente ou inválida ("{cl}"). Use: {", ".join(sorted(CLASSES_FONTE))}.')
                tem_link = any(x.tag == "a" and ext.match(x.attrs.get("href") or "") for x in li.todos())
                if not tem_link and not li.attrs.get("data-sem-link"):
                    E("E07", f'fonte #{fid} sem link externo. Se não há link legítimo, declare data-sem-link="motivo".')
                for x in li.todos():
                    if x.tag == "a" and "example.org" in (x.attrs.get("href") or ""):
                        E("E07", f"fonte #{fid} com link de exemplo (example.org).")
    refs = [n for n in nos if n.tag == "a" and n.tem("ref")]
    usados = set()
    for r in refs:
        alvo = (r.attrs.get("href") or "")[1:]
        usados.add(alvo)
        if alvo not in fontes:
            E("E04", f'referência aponta para "#{alvo}", que não é um item de <ol class="fontes">.')
    citacoes = [n for n in nos if n.tag == "blockquote"]
    literais = []
    for c in citacoes:
        tipo, fonte = c.attrs.get("data-tipo"), c.attrs.get("data-fonte")
        if tipo not in TIPOS:
            E("E05", f'blockquote sem data-tipo válido ({", ".join(sorted(TIPOS))}): "{c.texto().strip()[:50]}…"')
        if not fonte or fonte not in fontes:
            E("E05", f'blockquote sem data-fonte válido: "{c.texto().strip()[:50]}…"')
        else:
            usados.add(fonte)
        original = next((x for x in c.todos() if x.tem("original")), None)
        if c.attrs.get("data-traducao") == "propria" and original is None:
            E("E05", "citação traduzida pelo estudo sem o texto original consultado (.original).")
        if tipo == "literal":
            corpo = c.texto(pular=(lambda x: x.tag in ("footer", "details"),)).strip()
            orig = ""
            if original is not None:
                orig = original.texto(pular=(lambda x: x.tag == "summary",)).strip()
            literais.append({"fonte": fonte, "texto": corpo, "original": orig})
    for sp in nos:
        if not (sp.tem("tipo-literal") and sp.pai is not None and not sp.ancestral(lambda x: x.tag in ("blockquote", "figcaption", "footer"))):
            continue
        irmaos = sp.pai.filhos
        i = irmaos.index(sp)
        ref = next((x for x in irmaos[i + 1:i + 4] if isinstance(x, No) and x.tag == "a" and x.tem("ref")), None)
        anc = sp.pai
        while ref is None and anc is not None and anc.tag not in ("main", "#doc"):
            # sem referência logo após a etiqueta: vale a do bloco que contém a citação (cartão, leitura, autor)
            ref = next((x for x in anc.todos() if x.tag == "a" and x.tem("ref")), None)
            anc = anc.pai
        if ref is None:
            E("E22", f'citação literal em linha sem referência a uma fonte: "{sp.pai.texto().strip()[:60]}…"')
            continue
        antes = []
        for x in reversed(irmaos[:i]):
            if isinstance(x, No) and (x.tem("tipo") or (x.tag == "a" and x.tem("ref"))):
                break
            antes.append(x if isinstance(x, str) else x.texto())
        trecho = "".join(reversed(antes))
        for q in re.findall(r"“([^”]+)”", trecho):
            if palavras(q) >= 4:
                literais.append({"fonte": (ref.attrs.get("href") or "").lstrip("#"), "texto": q, "original": "", "em_linha": True})
    for n in nos:
        f = n.attrs.get("data-fonte")
        if f and n.tag != "blockquote":
            usados.add(f)
            if f not in fontes:
                E("E04", f'data-fonte="{f}" não existe na lista de fontes.')
    autores = [n for n in nos if n.tem("autor")]
    for a in autores:
        if not any(x.tag == "a" and x.tem("ref") for x in a.todos()):
            nome = next((x.texto().strip() for x in a.todos() if x.tag == "h3"), "?")
            E("E06", f'bloco de autor "{nome}" sem nenhuma referência (a.ref) a uma fonte.')
        if not any(x.tem("tipo") for x in a.todos()):
            nome = next((x.texto().strip() for x in a.todos() if x.tag == "h3"), "?")
            E("E06", f'bloco de autor "{nome}" sem etiqueta de tipo (citação literal, paráfrase ou síntese).')
    if (autores or citacoes or refs) and not fontes:
        E("E10", "há atribuições, mas não há seção de fontes (<ol class=\"fontes\">).")
    if any(n.tag == "details" and n.tem("escritura") for n in nos):
        usados.update(fid for fid, li in fontes.items() if li.attrs.get("data-classe") == "biblia")
    for fid in fontes:
        if fid not in usados:
            A("A03", f"fonte #{fid} listada, mas nunca referenciada no texto.")

    # --- tradução bíblica --------------------------------------------------
    for n in nos:
        if n.tag == "details" and n.tem("escritura"):
            sig = next((x.texto().strip().upper() for x in n.todos() if x.tem("sigla")), "")
            nv = sum(1 for x in n.todos() if x.tag == "li")
            if not any(x.tem("credito") for x in n.todos()):
                E("E08", "bloco de texto bíblico sem crédito/licença da tradução (.credito).")
            if sig in PROTEGIDAS and nv > 12:
                A("A09", f"{nv} versículos reproduzidos de {sig}, tradução com direitos reservados. Mantenha apenas se o usuário forneceu o texto; caso contrário use a BLIVRE.")

    # --- acessibilidade dos SVGs ------------------------------------------
    for n in nos:
        if n.tag != "svg" or n.ancestral(lambda p: p.tag == "svg"):
            continue
        if n.attrs.get("aria-hidden") == "true":
            continue
        tem_nome = n.attrs.get("aria-label") or any(isinstance(f, No) and f.tag == "title" and f.texto().strip() for f in n.filhos)
        if n.attrs.get("role") != "img" or not tem_nome:
            E("E12", 'SVG informativo sem role="img" + <title> (ou aria-hidden="true" se for decorativo).')
        elif not any(isinstance(f, No) and f.tag == "desc" for f in n.filhos) and not n.attrs.get("aria-label"):
            A("A07", "SVG sem <desc>: descreva o que a ilustração ensina para quem não a vê.")
        vb = (n.attrs.get("viewbox") or n.attrs.get("viewBox") or "").replace(",", " ").split()
        minimo = round(float(vb[2]) / 33, 1) if len(vb) == 4 else 11.0
        for t in n.todos():
            m = re.search(r"font-size\s*:\s*([\d.]+)px", t.attrs.get("style", "")) or re.match(r"([\d.]+)$", t.attrs.get("font-size", "") or "")
            if t.tag in ("text", "tspan") and m and float(m.group(1)) < minimo:
                A("A08", f"texto de SVG com {m.group(1)}px num viewBox de {vb[2] if len(vb) == 4 else '?'}: "
                         f"ilegível no celular (mínimo {minimo:g}, a largura do viewBox ÷ 33).")
                break

    # --- concisão ----------------------------------------------------------
    main = next((n for n in nos if n.tag == "main"), doc)
    camada = lambda x: x.tag == "details" or x.tem("explora-item") or x.tem("termo-nota") or (x.tag == "ol" and x.tem("fontes")) or x.tag == "svg" or x.tem("rodape")
    total = palavras(main.texto(pular=(lambda x: x.tag == "svg",)))
    principal = palavras(main.texto(pular=(camada,)))
    info["palavras_leitura_principal"] = principal
    info["palavras_em_camadas"] = total - principal
    info["tamanho_kb"] = round(len(bruto.encode("utf-8")) / 1024)
    info["svgs"] = sum(1 for n in nos if n.tag == "svg" and n.attrs.get("role") == "img")
    info["camadas_expansiveis"] = sum(1 for n in nos if n.tag == "details")
    info["fontes"] = len(fontes)
    info["citacoes_literais"] = len(literais)
    for p in (n for n in nos if n.tag == "p" and not n.ancestral(camada)):
        w = palavras(p.texto())
        if w > 110:
            A("A04", f'parágrafo com {w} palavras na leitura principal: divida ou mova parte para "Aprofundar". Início: "{p.texto().strip()[:60]}…"')
    if principal > 2600:
        A("A04", f"leitura principal com {principal} palavras. Para um capítulo ou perícope, acima de 2.600 costuma indicar que falta mover conteúdo para as camadas.")
    if info["tamanho_kb"] > 700:
        A("A01", f"arquivo com {info['tamanho_kb']} KB; verifique SVGs com detalhe excessivo.")
    if info["svgs"] == 0:
        A("A06", "nenhuma ilustração ou diagrama informativo: o estudo deve ensinar também visualmente.")

    # --- registro de evidências -------------------------------------------
    if evidencias:
        try:
            reg = json.loads(Path(evidencias).read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            E("E20", f"registro de evidências ilegível: {e}")
            reg = None
        if reg:
            rf = {f.get("id"): f for f in reg.get("fontes", [])}
            afirm = reg.get("afirmacoes", [])
            for fid, li in fontes.items():
                if li.attrs.get("data-classe") in ("primaria", "secundaria", "academica") and fid not in rf:
                    E("E20", f"fonte #{fid} está no estudo, mas não no registro de evidências.")
            for a in afirm:
                if a.get("tipo") not in TIPOS:
                    E("E20", f'afirmação {a.get("id")}: tipo inválido "{a.get("tipo")}".')
                if a.get("tipo") != "sintese":
                    if not a.get("verificado"):
                        E("E21", f'afirmação {a.get("id")} atribuída a uma fonte, mas não verificada. Remova-a do estudo ou registre-a em "nao_verificado" e declare a lacuna.')
                    if a.get("fonte") not in rf:
                        E("E20", f'afirmação {a.get("id")} aponta para fonte inexistente no registro: {a.get("fonte")}.')
                    if a.get("tipo") in ("literal", "parafrase", "secundaria", "fornecido") and len((a.get("trecho_fonte") or "").strip()) < 20:
                        E("E21", f'afirmação {a.get("id")}: falta "trecho_fonte" (o trecho lido na fonte que sustenta a atribuição).')
            for q in literais:
                bruto_q = q["original"] or q["texto"]
                # cada frase da citação (reticências também separam) tem de estar contida
                # num trecho verificado da mesma fonte: o que foi lido, ou a tradução registrada
                pedacos = re.split(r"\[\s*(?:\.\.\.|…)\s*\]|\(\s*(?:\.\.\.|…)\s*\)|…|\.\.\.|(?<=[.!?;])\s+|(?<=[.!?;])(?=[A-ZÀ-Ú“])", bruto_q)
                partes = [norm(x) for x in pedacos if norm(x)]
                lidos = []
                for a in afirm:
                    if a.get("tipo") == "literal" and a.get("fonte") == q["fonte"] and a.get("verificado"):
                        lidos += [t for t in (norm(a.get("trecho_fonte") or ""), norm(a.get("traducao") or "")) if t]
                ok = bool(partes) and all(any(x in t for t in lidos) for x in partes)
                if not ok:
                    E("E22", f'citação literal sem lastro no registro (fonte {q["fonte"]}): "{(q["original"] or q["texto"])[:70]}…". O texto citado precisa coincidir com um "trecho_fonte" verificado.')
            info["afirmacoes_registradas"] = len(afirm)
            info["lacunas_declaradas"] = len(reg.get("nao_verificado", []))
    elif literais or autores:
        A("A10", "validação sem --evidencias: as citações não foram cruzadas com o registro de evidências.")

    return erros, avisos, info


def main():
    ap = argparse.ArgumentParser(description="Valida um estudo do Atlas Bíblico Visual.")
    ap.add_argument("html")
    ap.add_argument("--evidencias", help="registro-evidencias.json do estudo")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    erros, avisos, info = validar(a.html, a.evidencias)
    if a.json:
        print(json.dumps({"erros": erros, "avisos": avisos, "info": info}, ensure_ascii=False, indent=1))
    else:
        print(f"Arquivo: {a.html}")
        print("Medidas: " + ", ".join(f"{k}={v}" for k, v in info.items()))
        for e in erros:
            print("ERRO  " + e)
        for w in avisos:
            print("AVISO " + w)
        print(f"Resultado: {'REPROVADO' if erros else 'APROVADO'} — {len(erros)} erro(s), {len(avisos)} aviso(s).")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
