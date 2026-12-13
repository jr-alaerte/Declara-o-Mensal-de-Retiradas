# Sistema visual

Como o estudo deve parecer e quais peças o template oferece. Leia antes da etapa E. O exemplo completo de marcação é `examples/example-study.conteudo.html`.

## Sumário

1. Direção de arte
2. Paleta e tipografia
3. Componentes do template (marcação)
4. Ilustrações SVG: método
5. Ilustrações SVG: regras técnicas
6. Repertório de diagramas
7. Gráficos de dados
8. Erros frequentes

## 1. Direção de arte

A referência é um **atlas ilustrado**: papel claro, tinta escura, poucas cores terrosas, desenho plano e simbólico, muita margem. A inspiração no BibleProject é de **método** — explicar estrutura e ideias com formas simples — e não de traço: nada de copiar personagens, composições, ícones ou quadros deles ou de qualquer outro estúdio.

- **Cada imagem explica algo.** Se uma figura puder ser removida sem perda de compreensão, remova-a ou refaça-a.
- **Símbolo, não retrato.** Pessoas como silhuetas simples; sem rostos, sem tentativa de retratar Deus Pai. Cenas históricas são "representação artística" e a legenda diz isso.
- **Uma ideia por figura.** Duas ideias, duas figuras.
- **Não é painel.** Evite cartões de métricas, grades de ícones, gradientes chamativos, sombras pesadas, emojis.
- **Prancha, não cartão.** Figuras são pranchas de atlas (filete duplo, canto reto). Texto corrido, citações e camadas não ficam em caixas; só o que se clica tem forma de botão.
- **Letreiro de mapa.** Rótulos pequenos vão em itálico, com maiúscula só na primeira letra. Nada de CAIXA ALTA espaçada, de pontos medianos entre metadados ("A · B · C") nem de setas penduradas em links.
- **A ousadia fica num lugar só:** a imagem de abertura. Todo o resto é contido.
- **Cartografia do argumento.** O nome da direção: o texto bíblico é tratado como território, e o estudo, como o mapa de quem o atravessa. Por isso a abertura é um percurso com marcos numerados (alfinetes com anel de papel, como em carta náutica), as partes são paradas, as conexões são rotas e a legenda diz o que é dado e o que é interpretação. Na dúvida entre acrescentar um elemento e refinar um que já existe — alinhar, dar margem, tirar um rótulo —, refine.
- **Sem formas aleatórias.** Círculos e blobs decorativos sem sentido estão proibidos; cada forma representa algo do texto.

## 2. Paleta e tipografia

Variáveis já definidas no template:

| Papel | Variável | Hex | Uso |
|---|---|---|---|
| Marfim | `--marfim` | #F6F0E2 | Fundo da página |
| Papel | `--papel` | #FBF7EC | Fundo de quadros e cartões |
| Areia | `--areia`, `--areia-2` | #E6D9BD, #D6C49C | Terreno, superfícies, faixas |
| Linha | `--linha` | #CBBD9C | Fios, bordas |
| Terracota | `--terracota`, `--terracota-escura` | #B25538, #8F3F26 | Destaque principal, percurso, marcadores; como cor de texto sobre marfim use a escura |
| Dourado envelhecido | `--dourado`, `--dourado-escuro` | #B08A3E, #765818 | Luz, glória, realce secundário |
| Verde-petróleo | `--petroleo`, `--petroleo-escuro`, `--petroleo-claro` | #1F5C5B, #154443, #CFE0DC | Vida, Espírito, água; links |
| Grafite | `--grafite`, `--grafite-2`, `--grafite-3` | #2A2A2D, #55524C, #7A766C | Texto, sombra, elementos neutros |

- A cor de destaque do estudo vem do metadado `atlas:destaque` (`terracota`, `petroleo` ou `dourado`). Escolha pelo tom do texto.
- Dê **significado estável** às cores dentro de um estudo (por exemplo: petróleo = Espírito; grafite = morte; dourado = glória) e mantenha em todas as figuras.
- Não acrescente cores fora da paleta. Texto sempre em grafite sobre claro, ou papel sobre escuro.
- Tipografia: **uma família, Gentium Book Plus** (SIL International, criada para a edição de Escrituras; grego politônico completo), usada em títulos, corpo, legendas e texto dos SVG. Títulos grandes em peso regular; ênfase por tamanho e por itálico, não por negrito. A sem serifa do sistema (`--f-ui`) fica só nos controles: botões, abas e etiquetas.
- A fonte está em `assets/fontes.css` e é embutida pelo `build_study.py` como data URI (cerca de 125 KB). O arquivo final continua único e sem rede. Não carregue fontes externas. Hebraico e outros alfabetos usam a fonte do sistema.
- Montagem manual (sem o script) ou `--sem-fontes`: valem as serifadas do sistema, e o desenho continua íntegro.

## 3. Componentes do template (marcação)

O fragmento contém, nesta ordem: metadados, `header.hero`, `p.faixa-panorama`, e uma `section.bloco` por seção.

**Abertura**

```html
<header class="hero">
  <p class="passagem">Romanos 8:1-17, carta apostólica</p>
  <h1>Título curto e concreto</h1>
  <p class="sub">Uma frase que diz a pergunta ou a tese do estudo.</p>
  <figure class="fig"><div class="quadro"><svg ...>...</svg></div><figcaption>...</figcaption></figure>
  <div class="sintese"><h2>Em poucas linhas</h2><p>...</p></div>
  <!-- bloco gerado por bible_lookup.py --format html -->
</header>
<p class="faixa-panorama">Modo panorama: só o essencial de cada seção. Use o botão “Estudo completo” para voltar.</p>
```

**Seção** — `id` e `data-nav` são obrigatórios (geram o índice):

```html
<section class="bloco" id="contexto" data-nav="Contexto">
  <p class="eyebrow"><b>I</b> Contexto</p>
  <h2>Título que afirma algo</h2>
  <p class="gist">A ideia da seção em uma ou duas frases.</p>
  <div class="corpo"> ... </div>
</section>
```

Dentro de `.corpo`, marque com `class="essencial"` o que deve continuar visível no modo Panorama (em geral: a figura principal, os cabeçalhos dos movimentos, o balanço, a lista de fontes).

**Movimento do texto**

```html
<article class="movimento essencial" id="mov-1">
  <header>
    <span class="mov-num" aria-hidden="true">1</span>
    <p class="mov-versos">Versos 1 a 4</p>
    <h3>Título do movimento</h3>
    <p class="mov-ideia">A ideia em uma frase.</p>
  </header>
  ... figura, parágrafos, <details> ...
</article>
```

**Figura**: `<figure class="fig"><div class="quadro"><svg>…</svg></div><figcaption><b>Título.</b> Legenda.</figcaption></figure>`. Use `class="fig larga"` para figuras mais largas que a coluna de texto (fora do `hero`). `class="quadro rolavel"` só para figuras que precisam mesmo de largura (linhas do tempo longas): no celular viram rolagem horizontal, o que é pior que caber.

**Diagrama explorável** — as áreas `.alvo` do SVG e os itens do painel se ligam por `data-alvo` = `id`:

```html
<div class="explora" data-explora>
  <figure class="fig"><div class="quadro"><svg ...>
    <g class="alvo" data-alvo="p1"> <rect class="f-nada" .../> ...desenho...
      <circle class="f-terracota marca-alvo" .../><text class="sv-claro" ...>1</text></g>
  </svg></div><figcaption>...</figcaption></figure>
  <div class="explora-painel">
    <article class="explora-item" id="p1" data-rotulo="1. Rótulo curto">
      <p class="rotulo-item">Etiqueta opcional</p><h4>Título</h4><p>Explicação.</p>
    </article>
  </div>
</div>
```

O script cria os botões a partir de `data-rotulo`. Sem JavaScript, todos os itens aparecem em sequência. O `<rect class="f-nada">` transparente amplia a área de toque: o template dá `pointer-events:all` a todo `.f-nada` dentro de `.alvo`, então o retângulo responde ao toque mesmo sem preenchimento. Cubra com ele a cena inteira de cada parte; o `check_render` toca o centro da caixa do alvo. O anel que marca o alvo ativo é um elemento `class="anel"` dentro do `.alvo` (aparece quando o alvo está ativo).

**Camada expansível**: `<details><summary>Aprofundar: assunto</summary><div class="dentro">…</div></details>`.

**Termo com explicação**: `<span class="termo"><button type="button" aria-expanded="false"><span class="gr" lang="grc">κατάκριμα</span></button><span class="termo-nota" role="note">explicação curta</span></span>`.

**Linha do tempo**: `<ol class="linha-tempo"><li><time datetime="1539">1539</time><strong>Nome</strong><span>descrição</span></li>…</ol>`.

**Autor**

```html
<article class="autor" id="autor-calvino">
  <header><p class="autor-era">Tradição, datas</p><h3>Nome</h3>
    <p class="autor-obra"><cite>Obra</cite> (ano), local</p></header>
  <p>Paráfrase. <span class="tipo tipo-parafrase">paráfrase</span><a class="ref" href="#f3" aria-label="Fonte 3">3</a></p>
  <blockquote class="citacao" data-tipo="literal" data-fonte="f3" data-traducao="propria">
    <p>Citação traduzida.</p>
    <footer>Autor, <cite>Obra</cite>, local<a class="ref" href="#f3" aria-label="Fonte 3">3</a>
      <span class="tipo tipo-literal">citação literal, tradução nossa</span></footer>
    <details class="original"><summary>Texto consultado</summary><p lang="en">Original text.</p></details>
  </blockquote>
</article>
```

Etiquetas: `tipo-literal` ("citação literal"), `tipo-parafrase` ("paráfrase"), `tipo-secundaria` ("via fonte secundária"), `tipo-sintese` ("síntese do estudo"), `tipo-fornecido` ("material fornecido") e `tipo-pesquisa` ("pesquisa do estudo": o que o estudo conferiu e acrescentou a um material fornecido). Camadas de aprofundamento usam `<details class="aprofundar">` com `<summary>Aprofundar: assunto</summary>` e o conteúdo em `<div class="dentro">`.

**Conexões**: use um diagrama explorável e, em cada item, `<p class="rotulo-item con-citacao|con-alusao|con-paralelo">Tipo, com qual verso</p>`. Os quatro graus de `theological-research.md` §5 têm classe própria: `con-citacao` (citação explícita), `con-formula` (mesma palavra ou fórmula), `con-alusao` (alusão plausível), `con-paralelo` (paralelo interpretativo). Legenda de linhas: `<ul class="legenda">` com pequenos SVG `aria-hidden`; diferencie as rotas pelo estilo do traço (contínuo, tracejado, pontilhado), não só pela cor.

**Divergências**

```html
<div class="leituras">
  <article class="leitura"><h4>Leitura A</h4><p class="quem">Quem, quando<a class="ref" href="#f3">3</a></p><p>...</p></article>
  <article class="leitura">...</article>
</div>
<p class="balanco essencial"><b>Balanço</b>Texto. <span class="tipo tipo-sintese">síntese do estudo</span></p>
```

As leituras não têm cor por posição: todas usam a barra grafite, porque as cores do estudo têm significado estável. Com três ou mais leituras, o template as empilha uma por linha.

**Aplicação**: parágrafos curtos e `<ol class="perguntas"><li>…</li></ol>`.

**Fontes**

```html
<ol class="fontes essencial">
  <li id="f1" data-classe="biblia"><span class="fonte-classe">Texto bíblico</span> ... <a href="https://...">link</a>
    <span class="fonte-uso">Usada para: ...</span></li>
</ol>
<details class="metodo"><summary>Como este estudo foi verificado</summary><div class="dentro">...</div></details>
```

`data-classe`, pelo papel da fonte no estudo:

- `biblia`: a tradução usada no bloco bíblico.
- `primaria`: a obra do autor lida diretamente (comentário, sermão, confissão, catecismo).
- `secundaria`: quem relata ou explica outro autor; notas de tradutores e manuais de tradução, quando usadas pelo que dizem sobre o texto.
- `academica`: artigo ou monografia com aparato crítico, lido diretamente.
- `fornecida`: o documento do usuário.
- `dados`: texto original, léxico, contagem, ficha de catálogo ou de editora, datas de vida conferidas.
- `nao-consultada`: obra citada por uma fonte secundária e não lida; fica na lista para o leitor localizá-la, e o validador não exige registro dela.

Acesso parcial (amostra da editora, busca interna de livro): diga no `.fonte-classe` ou no `.fonte-uso` ("trechos exibidos com permissão da editora, sem paginação"). Fonte sem link: acrescente `data-sem-link`.

**Outros**: `<p class="aviso">` para limitações que o leitor precisa ver; `<table>` simples (`class="n"` em células numéricas); `<span class="gr" lang="grc">` para grego; `<span class="hb" lang="he" dir="rtl">` para hebraico (no SVG, `class="sv-hb"`). O hebraico usa a fonte do sistema do leitor: mostre poucas palavras, sempre com transliteração ao lado. Em figura, `.revela` é legado e não anima mais nada; pode ser omitida. Título de salmo no bloco bíblico: `.salmo-titulo` (o `bible_lookup.py` gera); nome de cada trecho num bloco com várias passagens: `.trecho-ref`.

## 4. Ilustrações SVG: método

1. **Escreva a frase que a figura deve fazer o leitor entender.** Sem frase, sem figura.
2. **Escolha a metáfora espacial** que o próprio texto sugere: percurso (de… a…), contraste (dois caminhos), sequência (passos, degraus), centro e periferia (mapa de conexões), antes e depois, camadas, quiasmo (espelho).
3. **Rascunhe em três planos**: fundo (céu, terreno), cena (objetos simbólicos), marcas (números, rótulos, percurso).
4. **Construa com formas simples**: retângulos, círculos, polígonos, curvas de Bézier largas. Preenchimentos chapados; opacidade para luz; traço tracejado para caminho.
5. **Ponha o texto fora do SVG.** No desenho ficam numerais e rótulos de uma ou duas palavras; a explicação vai para a legenda, os botões e os painéis.
6. **Renderize e olhe**, no celular e no desktop, antes de aceitar.

Imagem de abertura: resume o percurso do estudo inteiro e traz marcos numerados que são links para as partes: `<a class="marco" style="--i:0" href="#mov-1">` (`--i` = 0, 1, 2… é a ordem em que os marcos surgem ao abrir a página — o único movimento automático do estudo).

## 5. Ilustrações SVG: regras técnicas

- `viewBox` sempre; sem `width`/`height` fixos. Larguras usuais: **720** para diagramas, **960** para a abertura, **480** para gráficos pequenos. Proporção entre 12:5 (720×300) e 3:2; o exemplo usa 960×440, 720×300 e 480×252.
- **Acessibilidade**: `role="img"`, `<title id>` e `<desc id>` ligados por `aria-labelledby`. A `<desc>` descreve a cena para quem não a vê. Os `id` precisam ser únicos no documento inteiro (use sufixos como `-tit` e `-desc`).
- **Tamanho de letra**: no celular o SVG encolhe para cerca de 340 px. O tamanho efetivo é `font-size × 340 ÷ largura do viewBox` e precisa ficar **acima de 9 px**. Na prática: `font-size ≥ largura do viewBox ÷ 33` — **22** em 720, **30** em 960, **15** em 480. O validador (A08) usa exatamente esse limite; o `check_render` mede o tamanho efetivo no celular (9 px). Alvos de toque: pelo menos 24 px efetivos no celular, ou seja, raio ≥ largura do viewBox ÷ 28 num alvo circular (≈ 34 em 960, 26 em 720), ou um `rect.f-nada` que cubra a cena.
- Defina `font-size` no próprio elemento `<text>` (ou no `<g>`). As classes `sv-*` não fixam tamanho.
- **Cores por classe**, para herdar a paleta: preenchimento `f-papel f-marfim f-areia f-areia2 f-linha f-terracota f-terracota-e f-dourado f-dourado-e f-petroleo f-petroleo-e f-petroleo-c f-grafite f-grafite2 f-grafite3 f-nada`; traço `l-grafite l-grafite2 l-linha l-terracota l-petroleo l-dourado l-papel l-areia2`; estilo `tracejado pontilhado`; texto `sv-claro` (claro sobre escuro), `sv-rot` (rótulo), `sv-cx` (rótulo de região, em itálico), `sv-tit`, `sv-nota`, `sv-gr`.
- Texto claro só sobre preenchimento escuro (grafite, petróleo, terracota). Não use dourado como cor de texto.
- Deixe margem de 16 unidades nas bordas; texto encostado na borda corta em telas pequenas.
- Nada de `<image>`, `<foreignObject>`, fontes embutidas, filtros pesados ou scripts dentro do SVG.
- Animação: só a sequência dos marcos da abertura (classe `marco`). Não anime figuras ao rolar a página. O significado não pode depender de movimento.

## 6. Repertório de diagramas

| Ideia a explicar | Forma |
|---|---|
| Argumento em passos (carta) | Sequência horizontal de cenas numeradas, explorável |
| Narrativa | Linha do enredo: cenário, conflito, virada, desfecho |
| Paralelismo ou quiasmo (poesia) | Linhas espelhadas A-B-C-B′-A′ com o centro destacado |
| Contraste (carne/Espírito, dois caminhos) | Bifurcação ou dois painéis lado a lado |
| Já e ainda não | Dois tempos unidos por uma ligação ("o mesmo…") |
| Estrutura de um livro | Faixa horizontal segmentada por blocos, proporcional ao tamanho |
| Tema pelo cânon | Trilha com estações: Lei, Profetas, Escritos, Evangelhos, Cartas, Apocalipse |
| Conexões entre textos | Centro com satélites; estilo de linha por tipo de conexão |
| Tensão teológica | Dois trilhos paralelos que não se fundem; textos ancorados em cada um |
| Geografia | Mapa esquemático (não cartográfico), com a ressalva "esquema, fora de escala" |
| História da interpretação | Linha do tempo de autores |

Mapas e cronologias só com dados que você verificou; do contrário, esquema declarado como aproximado ou nenhuma figura.

## 7. Gráficos de dados

Só quando há um número verdadeiro a mostrar (por exemplo, frequência de uma palavra por capítulo), contado por você em fonte aberta ou citado de quem contou.

- Uma única medida, um único eixo. Barras finas com base no zero.
- **Forma de ênfase**: a barra que importa na cor de destaque; as demais em `f-grafite3`. Rótulo direto só no que importa.
- Grade e eixos discretos (`l-linha`); texto em grafite, nunca na cor da série.
- Cada barra: `<g class="barra" tabindex="0" role="img" aria-label="Capítulo 8: 21 ocorrências" data-dica="Capítulo 8: 21 ocorrências">` — o template mostra a dica ao passar o mouse, focar ou tocar.
- Sempre ofereça os números em tabela, dentro de um `<details>`.
- A legenda diz a fonte e o método da contagem, e o que o número **não** prova.

## 8. Erros frequentes

- Letra de 12–13 px num SVG de 720: ilegível no celular. Use a regra do item 5.
- `id` de `<desc>` igual ao `id` de um item explorável (`d1-d`): o validador reprova.
- Figura bonita que não explica nada; figura que repete o parágrafo vizinho.
- Cores trocando de significado entre figuras.
- Facho de luz dourado translúcido sobre verde-petróleo: vira mancha oliva. Sobre fundos escuros, use formas opacas.
- Linhas de um mapa de conexões cruzando-se: reposicione os nós.
- Estudo que começa com três telas de texto antes da primeira imagem.
- Rótulos em caixa alta, cartões arredondados para tudo, um destaque de cor numa palavra do título: são marcas de página genérica.
