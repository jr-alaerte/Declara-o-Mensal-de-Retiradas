#!/usr/bin/env python3
"""Reconstrói assets/biblia-livre.json.gz a partir dos arquivos-fonte da Bíblia Livre.

Uso de manutenção (não é necessário para criar estudos):
  git clone https://github.com/blivre/BibliaLivre
  python scripts/convert_blivre.py BibliaLivre/textos/f4/n4 assets/biblia-livre.json.gz

A conversão remove marcações, move notas e referências cruzadas para campos próprios e
normaliza espaços; a redação dos versículos não é alterada. Atualize 'commit' e
'data_commit' abaixo ao converter uma versão mais nova do repositório.
"""
import re, json, gzip, sys, pathlib
if len(sys.argv) != 3:
    sys.exit(__doc__)
src = pathlib.Path(sys.argv[1])
dst = pathlib.Path(sys.argv[2])
ORDER = "Gn Ex Lv Nm Dt Js Jz Rt 1Sm 2Sm 1Rs 2Rs 1Cr 2Cr Esd Ne Est Jo Sl Prv Ec Ct Is Jr Lm Ez Dn Os Joel Am Ob Jn Mq Na Hab Sf Ag Zc Ml Mt Mc Lc Joao At Rm 1Co 2Co Gl Ef Fp Cl 1Ts 2Ts 1Tm 2Tm Tt Flm Hb Tg 1Pd 2Pd 1Joao 2Joao 3Joao Jd Ap".split()
books = {}
fechadas_no_verso = []; fn_reabertas = []
for f in src.glob('*.txt'):
    lines = f.read_text(encoding='utf-8-sig').split('\n')
    meta = {}; verses = {}; notes = {}; titles = {}; refs = {}
    cur = None; mode = None; buf = []; pending_title = []
    stack = []
    i = 0
    def flush_note():
        pass
    for ln in lines:
        ln = ln.rstrip('\r')
        m = re.match(r'^\\(\*?)([a-zA-Z-]+)\s*(.*)$', ln)
        if m:
            close, tag, rest = m.groups()
            if tag == 'v':
                # O original tem notas que não se fecham antes do versículo seguinte:
                # um novo versículo fecha o que estiver aberto, sem perder o texto.
                while stack:
                    t, bb = stack.pop(); txt = ''.join(bb)
                    if t == 'fn':
                        if cur: notes.setdefault(cur, []).append(' '.join(txt.split()))
                    elif stack: stack[-1][1].append(txt)
                    elif cur is not None: verses[cur] += txt
                    fechadas_no_verso.append(f'{cur}:{t}')
                cur = rest.strip(); verses[cur] = ''
                if pending_title:
                    ch = cur.split('.')[1]
                    titles[ch] = ' '.join(''.join(pending_title).split())
                    pending_title = []
                continue
            if not close and tag == 'fn' and stack and stack[-1][0] == 'fn':
                close = '*'   # no original, uma nota fechada com \\fn em vez de \\*fn
                fn_reabertas.append(cur)
            if close:
                if stack and stack[-1][0] == tag:
                    t, b = stack.pop()
                    txt = ''.join(b)
                    if t in ('name-long','name-short','abbreviation','ubs-code'):
                        meta[t] = txt.strip()
                    elif t == 'fn':
                        if cur: notes.setdefault(cur, []).append(' '.join(txt.split()))
                    elif t == 'psalm-title':
                        pending_title.append(txt)
                    elif t == 'ref':
                        if cur: refs.setdefault(cur, []).append(' '.join(txt.split()))
                    elif t in ('added','key'):
                        # texto corrido: mantém as palavras; numa nota, o lema (\key) vem seguido de ": "
                        if stack and t == 'key' and stack[-1][0] == 'fn': stack[-1][1].append(' '.join(txt.split()) + ': ')
                        elif stack: stack[-1][1].append(txt)
                        elif cur is not None and t == 'added' and len(txt.split()) > 7 and re.search(r'[.!?”]\s*$', verses[cur]):
                            # acréscimo longo depois de um versículo já terminado: é a subscrição final
                            # do livro (ex.: 1Co 16:24), não texto do versículo; vai para as notas
                            notes.setdefault(cur, []).append('subscrição (acréscimo da tradução): ' + ' '.join(txt.split()))
                        elif cur is not None: verses[cur] += txt
                continue
            stack.append((tag, []))
            continue
        if stack:
            stack[-1][1].append(ln)
        elif cur is not None:
            verses[cur] += ln
    ab = meta['abbreviation']
    caps = {}
    for ref, t in verses.items():
        _, c, v = ref.split('.')
        t = re.sub(r'\s+', ' ', t).strip()
        t = re.sub(r'\s+([,.;:!?])', r'\1', t)
        t = re.sub(r'(\w) -(?=[a-zà-ú])', r'\1-', t)  # ênclise marcada como \added em linha separada
        caps.setdefault(int(c), {})[int(v)] = t
    nt = {}
    for ref, ns in notes.items():
        _, c, v = ref.split('.')
        nt[f'{c}.{v}'] = ns
    for ref, rs in refs.items():
        _, c, v = ref.split('.')
        nt.setdefault(f'{c}.{v}', []).extend('ref.: ' + r for r in rs)
    books[ab] = {'id': ab, 'nome': meta['name-short'], 'nome_longo': meta['name-long'], 'ubs': meta['ubs-code'],
                 'caps': {str(c): {str(v): caps[c][v] for v in sorted(caps[c])} for c in sorted(caps)},
                 'notas': nt, 'titulos': titles}
assert set(books) == set(ORDER), set(books) ^ set(ORDER)
out = {'meta': {
    'sigla': 'BLIVRE', 'nome': 'Bíblia Livre',
    'edicao': 'Edição com Novo Testamento segundo o texto crítico (Nestle 1904); arquivos-fonte textos/f4/n4',
    'copyright': 'Copyright © Diego Santos, Mario Sérgio e Marco Teles',
    'licenca': 'Creative Commons Atribuição 3.0 Brasil (CC BY 3.0 BR)',
    'licenca_url': 'http://creativecommons.org/licenses/by/3.0/br/',
    'site': 'http://sites.google.com/site/biblialivre/',
    'repositorio': 'https://github.com/blivre/BibliaLivre',
    'commit': 'a315a15e9f4d01883b62206fe441d57762f126b3', 'data_commit': '2025-01-12',
    'aviso': 'A Bíblia Livre é um trabalho em andamento; cite sempre a data da versão. Texto convertido sem alterações de redação (apenas remoção de marcações e normalização de espaços).'},
  'livros': [books[a] for a in ORDER]}
raw = json.dumps(out, ensure_ascii=False, separators=(',',':')).encode('utf-8')
with open(dst, 'wb') as f, gzip.GzipFile(filename='', fileobj=f, mode='wb', mtime=0) as g:
    g.write(raw)
print(f"Correções de marcação do original: {len(fn_reabertas)} nota(s) fechada(s) com \\fn, {len(fechadas_no_verso)} marcação(ões) aberta(s) fechada(s) no versículo seguinte")
print(f"{dst}: {dst.stat().st_size} bytes, {len(out['livros'])} livros, {sum(len(vs) for b in out['livros'] for vs in b['caps'].values())} versículos")
