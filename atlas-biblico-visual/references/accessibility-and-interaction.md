# Acessibilidade e interação

O que o template já faz, o que depende da sua marcação e como testar. Leia junto com `visual-design-system.md`, na etapa E, e de novo na etapa F.

## 1. Princípio: melhoria progressiva

Todo o conteúdo está no HTML. O JavaScript do template só acrescenta navegação e conforto. Com o script desligado: as seções aparecem inteiras, os itens dos diagramas exploráveis ficam empilhados e visíveis, os `<details>` abrem e fecham sozinhos (são nativos) e as referências continuam sendo links para a lista de fontes.

Consequência prática: **não escreva JavaScript no fragmento** e não esconda conteúdo por CSS próprio. Use os componentes existentes.

## 2. O que o template oferece

| Recurso | Como funciona | O que você precisa fazer |
|---|---|---|
| Índice de seções | Gerado a partir de `section[data-nav][id]`; trilho lateral em telas largas, botão "Seções" no celular; marca a seção atual | Dar `id` e `data-nav` a cada seção |
| Barra de progresso | Acompanha a rolagem | Nada |
| Panorama × estudo completo | Botão alterna a classe `panorama`, que esconde o que não é `essencial` | Marcar com `essencial` o que deve ficar |
| Abrir todos os aprofundamentos | Botão no índice abre ou fecha todos os `<details>` | Nada |
| Diagramas exploráveis | Áreas `.alvo` no SVG e botões (abas) mostram um item por vez; setas, Home e End percorrem as abas | `data-alvo` = `id` do item; `data-rotulo` em cada item |
| Termos | Botão que mostra ou oculta uma nota curta | Marcação `.termo` |
| Referências de fonte | Clique em `a.ref` abre um cartão com a fonte; Esc fecha; sem script, o link leva à lista | `href="#fN"` existente |
| Versículos clicáveis | Link para `#v-rm-8-4` abre o texto bíblico recolhido e destaca o verso | Usar os `id` que `bible_lookup.py` gera |
| Dicas em gráficos | Elementos com `data-dica` mostram o valor ao passar o mouse, focar ou tocar | `tabindex="0"` e `aria-label` em cada marca |
| Impressão | Botão "Imprimir"; a folha de estilos (A4, margens de 16–19 mm, páginas numeradas) abre todas as camadas, remove a navegação, põe as notas de termos entre parênteses, prende títulos ao que anunciam e mostra os endereços das fontes. `scripts/export_pdf.mjs` gera o mesmo PDF sem abrir o navegador | Nada |
| Movimento | Um único movimento automático: os marcos da imagem de abertura surgem em sequência. Com `prefers-reduced-motion`, nem isso nem a rolagem suave | Classe `marco` nos marcos da abertura |

## 3. Teclado

- Tudo o que se clica é `<a>`, `<button>` ou `<summary>` — alcançável por Tab e ativável por Enter ou espaço. Não use `<div onclick>`.
- Ordem de foco = ordem de leitura. Não use `tabindex` positivo.
- O foco é visível (contorno do template). Não o remova.
- Um link "Pular para o conteúdo" aparece no primeiro Tab.
- Nos diagramas exploráveis as abas seguem o padrão: Tab entra no grupo, setas mudam de aba.

## 4. Toque

- Alvos de toque com pelo menos 44 × 44 px: os botões do template já têm; dentro do SVG, amplie a área com um `<rect class="f-nada">` transparente cobrindo a cena.
- Áreas do SVG são um atalho; os botões abaixo da figura são o controle principal e precisam bastar sozinhos.
- Nada depende de passar o mouse: toda dica também aparece com foco ou toque, e a informação está também na tabela ou no texto.
- Sem gestos especiais (arrastar, pinçar) e sem rolagem horizontal da página. Um quadro `.rolavel` rola dentro de si, mas prefira figuras que caibam.

## 5. Leitores de tela e semântica

- Um único `<h1>`; seções com `<h2>`; movimentos e autores com `<h3>`; itens de diagramas com `<h4>`. Não pule níveis para obter um tamanho de letra.
- `lang="pt-BR"` no documento (já está no template). Marque trechos em outra língua: `lang="en"`, `lang="grc"`, `lang="he" dir="rtl"`.
- SVG informativo: `role="img"` + `<title>` + `<desc>`. SVG decorativo (traço de legenda): `aria-hidden="true"`.
- A `<desc>` descreve o que se vê **e** o que isso significa, em duas ou três frases.
- Referências numeradas têm `aria-label="Fonte 3"`.
- Etiquetas de tipo (paráfrase, citação literal) são texto, não só cor.
- Tabelas com `<thead>` e `<th>`.

## 6. Cor e contraste

- Texto sobre fundo claro em grafite; texto claro só sobre grafite, petróleo ou terracota. As combinações do template atendem ao contraste de leitura.
- Nenhuma informação só por cor: tipos de conexão diferem também pelo estilo da linha (contínua, tracejada, pontilhada) e pelo rótulo escrito; a barra em destaque de um gráfico tem também rótulo direto.
- Dourado e areia não servem como cor de texto.

## 7. Autonomia do arquivo

- Nenhuma requisição de rede: sem `<script src>`, `<link>`, `<img src="http…">`, `@import`, fontes remotas, `fetch`. O validador reprova. A fonte tipográfica vai embutida no próprio arquivo.
- Nada de `localStorage` ou cookies: o estudo não guarda dados do leitor.
- Links externos (fontes) abrem normalmente; o estudo funciona sem eles.
- Peso: abaixo de 700 KB (o exemplo tem cerca de 240 KB, dos quais 125 KB são a fonte embutida). O que mais pesa é SVG com caminhos excessivos — simplifique o desenho.

## 8. Como testar

Automático:

```bash
python scripts/validate_study.py estudo.html --evidencias estudo.evidencias.json
node scripts/check_render.mjs estudo.html --out capturas/
```

`check_render.mjs` abre o arquivo em dois perfis — celular (375 × 812, toque) e desktop (1366 × 900) — e verifica: transbordo horizontal; texto de SVG cortado, sobreposto ou menor que 9 px efetivos; tamanho dos alvos de toque; erros de console; requisições externas; troca de abas por clique, toque e setas; abertura de `<details>` pelo teclado; cartão de referência dentro da tela e fechando com Esc; modo Panorama; menu "Seções" no celular; foco por Tab; e legibilidade completa com JavaScript desligado. Grava capturas e um relatório JSON.

Saídas: 0 = aprovado; 1 = erros; 2 = "PENDENTE" (Playwright indisponível — a inspeção não foi feita e isso deve ser dito na entrega).

Manual (olhando as capturas):

- A primeira tela do celular mostra título, tese e começo da imagem?
- Cada figura se entende sem ler o parágrafo ao lado? As letras estão legíveis no celular?
- Algum texto encosta na borda, sobrepõe outro ou foi cortado?
- O modo Panorama conta a história inteira em poucas telas?
- O estudo impresso (ou em PDF) traz todas as camadas abertas e as fontes?

O que não é coberto automaticamente e deve ser declarado como não testado, se for o caso: leitores de tela reais (VoiceOver, TalkBack, NVDA), navegadores além do Chromium e impressão em papel.
