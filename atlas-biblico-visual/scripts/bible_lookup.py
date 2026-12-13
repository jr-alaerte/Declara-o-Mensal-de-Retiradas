#!/usr/bin/env python3
"""Consulta o texto bíblico da Bíblia Livre (BLIVRE) empacotada com a Skill.

Por que existe: o texto bíblico do estudo precisa ser exato e de uso legal.
Citar de memória mistura traduções e pode reproduzir versões protegidas; este
script devolve o texto literal de uma tradução de licença livre (CC BY 3.0 BR).

Uso:
  python scripts/bible_lookup.py "Romanos 8:1-17"
  python scripts/bible_lookup.py "Sl 23" --format html
  python scripts/bible_lookup.py "Jo 1:14; Ef 2:1-10; Gn 1:1-2:3" --format json
  python scripts/bible_lookup.py --buscar "adoção"          # busca por palavra
  python scripts/bible_lookup.py --livros                   # lista livros e siglas

Formatos: text (padrão), html (bloco pronto para o template), json.
Apenas biblioteca padrão do Python.
"""
import argparse
import gzip
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

DADOS = Path(__file__).resolve().parent.parent / "assets" / "biblia-livre.json.gz"

# Nomes e abreviações aceitos (sem acento, minúsculas, sem espaços/pontos).
APELIDOS = {
    "Gn": "genesis gen gn ge",
    "Ex": "exodo exod ex",
    "Lv": "levitico lev lv",
    "Nm": "numeros num nm",
    "Dt": "deuteronomio deut dt",
    "Js": "josue jos js",
    "Jz": "juizes juiz jz",
    "Rt": "rute rt",
    "1Sm": "1samuel 1sam 1sm 1sa isamuel",
    "2Sm": "2samuel 2sam 2sm 2sa iisamuel",
    "1Rs": "1reis 1rs ireis",
    "2Rs": "2reis 2rs iireis",
    "1Cr": "1cronicas 1cron 1cr icronicas",
    "2Cr": "2cronicas 2cron 2cr iicronicas",
    "Esd": "esdras esd ed",
    "Ne": "neemias nee ne",
    "Est": "ester est et",
    "Jo": "jo job",  # o livro de Jó (ver regra especial para João abaixo)
    "Sl": "salmos salmo sal sl",
    "Prv": "proverbios prov prv pv",
    "Ec": "eclesiastes ecl ec",
    "Ct": "cantares cantico canticos cantaresdesalomao canticodoscanticos cant ct",
    "Is": "isaias isa is",
    "Jr": "jeremias jer jr",
    "Lm": "lamentacoes lam lm",
    "Ez": "ezequiel eze ez",
    "Dn": "daniel dan dn",
    "Os": "oseias ose os",
    "Joel": "joel jl",
    "Am": "amos am",
    "Ob": "obadias oba ob",
    "Jn": "jonas jon jn",
    "Mq": "miqueias miq mq",
    "Na": "naum na",
    "Hab": "habacuque hab hc",
    "Sf": "sofonias sof sf",
    "Ag": "ageu ag",
    "Zc": "zacarias zac zc",
    "Ml": "malaquias mal ml",
    "Mt": "mateus mat mt",
    "Mc": "marcos mar mc",
    "Lc": "lucas luc lc",
    "Joao": "joao",
    "At": "atos atosdosapostolos at",
    "Rm": "romanos rom rm ro",
    "1Co": "1corintios 1cor 1co icorintios",
    "2Co": "2corintios 2cor 2co iicorintios",
    "Gl": "galatas gal gl",
    "Ef": "efesios efes ef",
    "Fp": "filipenses fil fp",
    "Cl": "colossenses col cl",
    "1Ts": "1tessalonicenses 1tes 1ts itessalonicenses",
    "2Ts": "2tessalonicenses 2tes 2ts iitessalonicenses",
    "1Tm": "1timoteo 1tim 1tm itimoteo",
    "2Tm": "2timoteo 2tim 2tm iitimoteo",
    "Tt": "tito tt",
    "Flm": "filemom filemon flm fm",
    "Hb": "hebreus heb hb",
    "Tg": "tiago tiag tg",
    "1Pd": "1pedro 1ped 1pd 1pe ipedro",
    "2Pd": "2pedro 2ped 2pd 2pe iipedro",
    "1Joao": "1joao 1jo ijoao",
    "2Joao": "2joao 2jo iijoao",
    "3Joao": "3joao 3jo iiijoao",
    "Jd": "judas jud jd",
    "Ap": "apocalipse apo ap",
}


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[\s.ºª]", "", s.lower())


def carregar() -> dict:
    if not DADOS.exists():
        sys.exit(f"ERRO: arquivo de dados não encontrado: {DADOS}")
    with gzip.open(DADOS, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def resolver_livro(nome: str) -> str:
    bruto = nome.strip()
    n = _norm(bruto)
    # "Jó" (com acento) é o livro de Jó; "Jo" sem acento, por convenção das
    # abreviações brasileiras, é João.
    if n == "jo":
        return "Jo" if "ó" in bruto.lower() else "Joao"
    for sigla, nomes in APELIDOS.items():
        if n in nomes.split():
            return sigla
    candidatos = [s for s, nomes in APELIDOS.items() if any(a.startswith(n) for a in nomes.split())]
    if len(candidatos) == 1:
        return candidatos[0]
    raise ValueError(f"Livro não reconhecido: '{nome}'. Use --livros para ver nomes aceitos.")


REF = re.compile(
    r"^\s*(?P<livro>(?:[1-3]|I{1,3})?\s*[A-Za-zÀ-ÿ]+(?:\s+(?:d[oae]s?\s+)?[A-Za-zÀ-ÿ]+)*)\.?\s*"
    r"(?P<resto>\d.*)?$"
)


def interpretar(ref: str, biblia: dict):
    """Devolve (livro, [(cap, verso), ...]) para uma referência."""
    m = REF.match(ref)
    if not m:
        raise ValueError(f"Referência não compreendida: '{ref}'")
    sigla = resolver_livro(m.group("livro"))
    livro = next(b for b in biblia["livros"] if b["id"] == sigla)
    caps = livro["caps"]
    resto = (m.group("resto") or "").replace(" ", "").replace("–", "-").replace("—", "-")
    pares = []

    def versos_do_cap(c):
        if str(c) not in caps:
            raise ValueError(f"{livro['nome']} não tem capítulo {c}.")
        return sorted(int(v) for v in caps[str(c)])

    if not resto:  # livro inteiro
        for c in sorted(int(x) for x in caps):
            pares += [(c, v) for v in versos_do_cap(c)]
        return livro, pares

    cap_atual = None
    for parte in resto.split(","):
        if not parte:
            continue
        ini, _, fim = parte.partition("-")

        def cv(tok, cap_padrao):
            tok = tok.replace(".", ":")
            if ":" in tok:
                c, v = tok.split(":")
                return int(c), int(re.sub(r"\D", "", v))
            return cap_padrao, int(re.sub(r"\D", "", tok))

        if ":" in ini.replace(".", ":") or cap_atual is None:
            if ":" in ini.replace(".", ":"):
                c1, v1 = cv(ini, None)
            else:  # capítulo(s) inteiro(s): "8" ou "8-9"
                c1 = int(ini)
                c2 = int(fim) if fim and ":" not in fim.replace(".", ":") else c1
                if fim and ":" in fim.replace(".", ":"):
                    c2, v2 = cv(fim, None)
                    for c in range(c1, c2 + 1):
                        for v in versos_do_cap(c):
                            if c < c2 or v <= v2:
                                pares.append((c, v))
                else:
                    for c in range(c1, c2 + 1):
                        pares += [(c, v) for v in versos_do_cap(c)]
                cap_atual = c2
                continue
        else:
            c1, v1 = cap_atual, int(re.sub(r"\D", "", ini))
        if fim:
            c2, v2 = cv(fim, c1)
        else:
            c2, v2 = c1, v1
        for c in range(c1, c2 + 1):
            for v in versos_do_cap(c):
                if (c > c1 or v >= v1) and (c < c2 or v <= v2):
                    pares.append((c, v))
        cap_atual = c2
    if not pares:
        raise ValueError(f"Nenhum versículo encontrado para '{ref}'.")
    return livro, pares


def credito(meta: dict) -> str:
    return (
        f"{meta['nome']} ({meta['sigla']}), {meta['copyright']}, {meta['site']} — "
        f"versão do repositório de {meta['data_commit']}. Licença {meta['licenca']} "
        f"({meta['licenca_url']}). Reprodução permitida desde que mencionados fonte e autores."
    )


def rotulo(livro, pares) -> str:
    (c1, v1), (c2, v2) = pares[0], pares[-1]
    caps = livro["caps"]
    inteiro_ini = v1 == min(int(v) for v in caps[str(c1)])
    inteiro_fim = v2 == max(int(v) for v in caps[str(c2)])
    nome = livro["nome"]
    if nome == "Salmos" and c1 == c2:
        nome = "Salmo"
    todos = [(int(c), int(v)) for c in caps for v in caps[c]]
    faixa = [p for p in todos if (c1, v1) <= p <= (c2, v2)]
    if len(faixa) != len(pares):  # seleção com saltos: lista os trechos
        trechos, ini, ant = [], pares[0], pares[0]
        for p in pares[1:] + [None]:
            if p is None or todos.index(p) != todos.index(ant) + 1:
                trechos.append(f"{ini[0]}:{ini[1]}" + ("" if ini == ant else
                               f"-{ant[1]}" if ini[0] == ant[0] else f"–{ant[0]}:{ant[1]}"))
                ini = p
            ant = p
        return f"{nome} " + ", ".join(trechos)
    if inteiro_ini and inteiro_fim:
        return f"{nome} {c1}" if c1 == c2 else f"{nome} {c1}–{c2}"
    if c1 == c2:
        return f"{nome} {c1}:{v1}" if v1 == v2 else f"{nome} {c1}:{v1}-{v2}"
    return f"{nome} {c1}:{v1}–{c2}:{v2}"


def main() -> None:
    ap = argparse.ArgumentParser(description="Consulta a Bíblia Livre empacotada com a Skill.")
    ap.add_argument("referencias", nargs="*", help='Ex.: "Romanos 8:1-17" ou "Jo 1:14; Ef 2:1-10"')
    ap.add_argument("--format", choices=["text", "html", "json"], default="text")
    ap.add_argument("--buscar", help="Busca por palavra ou expressão (sem distinguir acentos).")
    ap.add_argument("--limite", type=int, default=40, help="Máximo de resultados na busca.")
    ap.add_argument("--livros", action="store_true", help="Lista livros, siglas e nº de capítulos.")
    ap.add_argument("--sem-notas", action="store_true", help="Omite as notas de tradução.")
    a = ap.parse_args()
    biblia = carregar()
    meta = biblia["meta"]

    if a.livros:
        for b in biblia["livros"]:
            print(f"{b['id']:6} {b['nome']:22} {len(b['caps']):3} cap.")
        return

    if a.buscar:
        def _plano(s):
            s = unicodedata.normalize("NFD", s.lower())
            return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
        # casa a partir do início de palavra: "âncora" acha "âncoras", mas não "rancor aos"
        alvo = re.compile(r"(?<!\w)" + re.escape(_plano(a.buscar.strip())))
        achados = 0
        for b in biblia["livros"]:
            for c, vs in b["caps"].items():
                for v, t in vs.items():
                    if alvo.search(_plano(t)):
                        print(f"{b['nome']} {c}:{v} — {t}")
                        achados += 1
                        if achados >= a.limite:
                            print(f"… (limite de {a.limite} resultados; use --limite)")
                            return
        print(f"{achados} ocorrência(s) na {meta['sigla']}. Atenção: contagem em tradução, não no original.")
        return

    if not a.referencias:
        ap.error("informe ao menos uma referência, --buscar ou --livros")

    refs = [r for bloco in a.referencias for r in bloco.split(";") if r.strip()]
    saida = []
    for ref in refs:
        try:
            livro, pares = interpretar(ref, biblia)
        except ValueError as e:
            sys.exit(f"ERRO: {e}")
        versos = []
        for c, v in pares:
            texto = livro["caps"][str(c)][str(v)]
            if not texto.strip():
                sys.exit(f"ERRO: {livro['nome']} {c}:{v} está vazio no arquivo da Bíblia; "
                         "não cite sem conferir em outra tradução.")
            seg = livro["caps"][str(c)].get(str(v + 1), "")
            if re.search(r"[A-Za-zÀ-ú]$", texto) and (not seg or seg[:1].isupper() or seg[:1] == "“"):
                print(f"ALERTA: {livro['nome']} {c}:{v} termina sem pontuação no original da {meta['sigla']} "
                      f"(“…{texto[-30:]}”) e pode estar truncado. Confira em outra tradução antes de citar; "
                      "se faltar texto, diga isso no estudo.", file=sys.stderr)
            versos.append({
                "cap": c, "verso": v, "texto": texto,
                "notas": [] if a.sem_notas else livro["notas"].get(f"{c}.{v}", []),
            })
        titulo = livro["titulos"].get(str(pares[0][0])) if pares[0][1] == 1 else None
        saida.append({"referencia": rotulo(livro, pares), "livro": livro["id"],
                      "titulo_salmo": titulo, "versos": versos})

    if a.format == "json":
        print(json.dumps({"traducao": meta, "credito": credito(meta), "passagens": saida},
                         ensure_ascii=False, indent=1))
        return

    if a.format == "html":
        # várias referências: um só bloco, cada trecho com seu nome, crédito uma vez
        nomes = [p["referencia"] for p in saida]
        rotulo_bloco = ("Ler " + "; ".join(nomes)) if len(nomes) <= 3 else f"Ler as {len(nomes)} passagens citadas"
        multi = len(saida) > 1
        print('<details class="escritura">')
        print(f'  <summary>{html.escape(rotulo_bloco)} <span class="sigla">{meta["sigla"]}</span></summary>')
        if multi:
            print('  <div class="dentro">')
        for p in saida:
            varios_caps = len({x["cap"] for x in p["versos"]}) > 1
            pid = _norm(p["livro"])
            if multi:
                print(f'  <p class="trecho-ref">{html.escape(p["referencia"])}</p>')
            if p["titulo_salmo"]:
                print(f'  <p class="salmo-titulo">{html.escape(p["titulo_salmo"])}</p>')
            print('  <ol class="versos">')
            for x in p["versos"]:
                num = f'{x["cap"]}:{x["verso"]}' if varios_caps else str(x["verso"])
                nota = "".join(f' <span class="nota-trad">[{html.escape(n)}]</span>' for n in x["notas"])
                print(f'    <li id="v-{pid}-{x["cap"]}-{x["verso"]}"><span class="num">{num}</span> '
                      f'{html.escape(x["texto"])}{nota}</li>')
            print("  </ol>")
        if multi:
            print("  </div>")
        print(f'  <p class="credito">{html.escape(credito(meta))}</p>')
        print("</details>")
        return

    for p in saida:
        varios_caps = len({x["cap"] for x in p["versos"]}) > 1
        if True:
            print(f"== {p['referencia']} ({meta['sigla']}) ==")
            if p["titulo_salmo"]:
                print(p["titulo_salmo"])
            for x in p["versos"]:
                num = f'{x["cap"]}:{x["verso"]}' if varios_caps else str(x["verso"])
                print(f"{num} {x['texto']}")
                for n in x["notas"]:
                    print(f"     [{n}]" if n.startswith("ref.:") else f"     [nota de tradução: {n}]")
            print()
    if a.format == "text":
        print("Crédito obrigatório: " + credito(meta))
        print("Aviso: " + meta["aviso"])


if __name__ == "__main__":
    main()
