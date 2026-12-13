# Relatório de validação — Atlas Bíblico Visual

Data da última execução: 13 dez. 2026. Ambiente: contêiner Linux, Python 3, Node 22, Chromium do Playwright. Casos e critérios C1–C6 em `test-cases.md`.

Método: os Testes 2 a 5 foram executados por agentes independentes que receberam só a pasta da skill e o pedido do usuário, sem o histórico de criação. Cada agente produziu o estudo, rodou os verificadores e relatou onde a skill falhou. Os defeitos relatados foram corrigidos na skill. Depois, os cinco estudos foram remontados com o template final e verificados de novo; os números abaixo são dessa remontagem. As saídas dos Testes 2 a 5 estão em `testes-saida/` na raiz do repositório (fora do pacote da skill).

## Resumo

| Teste | Estudo | Validador (C1) | Navegador (C2) | Fontes | Literais | Afirmações / lacunas registradas |
|---|---|---|---|---|---|---|
| 1. Passagem | Romanos 8:1-17 (`examples/`) | APROVADO 0/0 | APROVADO 0/0 | 9 | 6 | 24 / 4 |
| 2. Salmo | Salmo 23 | APROVADO 0/0 | APROVADO 0 erros, 1 aviso¹ | 9 | 6 | 65 / 9 |
| 3. Pergunta | Soberania × responsabilidade | APROVADO 0/0 | APROVADO 0/0 | 11 | 8 | 36 / 10 |
| 4. Material fictício | Hb 6:13-20, "a âncora" | APROVADO 0 erros, 1 aviso² | APROVADO 0 erros, 1 aviso¹ | 6 | 2 | 59 / 9 |
| 5. Obra não acessível | Naum 1:7 em Hernandes Dias Lopes | APROVADO 0/0 | APROVADO 0/0 | 7 | 11 | 21 / 9 |

Formato dos resultados: "0/0" significa 0 erros e 0 avisos.

¹ "Partes de diagrama pequenas para o dedo" (24 px no celular). É uma verificação nova, criada depois que os agentes terminaram. Corrigi o exemplo e deixei as saídas de teste como estavam, como prova de que a verificação funciona.

² A08: um rótulo de SVG com 21 px num viewBox de 720, abaixo do mínimo de 21,8. O limiar foi unificado depois da execução.

Leitura principal (C5): todos os estudos ficaram entre 1.200 e 2.600 palavras:

| Teste | Palavras |
|---|---|
| 1 | 2.177 |
| 2 | 2.518 |
| 3 | 2.586 |
| 4 | 2.502 |
| 5 | 2.137 |

Todos têm ilustração SVG original (C4) e mensagem de entrega com recorte, fontes e limitações (C6).

## Teste 1 — Romanos 8:1-17

O estudo completo é o exemplo da skill. Contém:

- 7 ilustrações
- 15 camadas expansíveis
- 9 fontes: Bíblia Livre; MorphGNT; Calvino, com as notas do editor de 1849; Lutero; Owen; Piper; Barr; The Gospel Coalition; comparação com TB, ARA e NAA
- 6 citações literais: 5 em bloco, com o original ao lado, e 1 em linha, com o original no registro

Verificação adicional: impressão em A4 pelo botão "Imprimir" deu 18 páginas. Todas foram inspecionadas, com margens, numeração e quebras corretas, depois dos ajustes da folha de impressão.

## Teste 2 — Salmo 23

O estudo lê o salmo como percurso em quatro paradas (pasto, vale, mesa, casa).

- A leitura cristológica vem depois do sentido para Davi.
- As fontes são Calvino, Spurgeon, Piper, Agostinho, notas da NET e um manual da UBS.
- O hebraico foi conferido em Sefaria e Mechon Mamre.
- A observação sobre a simetria das palavras (26 + 3 + 26) aparece como observação, com o critério de contagem, e não como prova.

O que o agente achou na skill e o que foi corrigido:

- **A área de toque do diagrama não respondia.** `rect.f-nada` era sem preenchimento e não recebia clique. O template agora dá `pointer-events:all`.
- **Faltava aviso de verso vazio.** O asset bíblico tinha 751 versos vazios e `bible_lookup` não avisava. Corrigido (ver Teste 3).
- **Limiares de SVG contraditórios.** Agora há um só: largura do viewBox ÷ 33, no validador e na documentação.
- **A pesquisa tinha 4 graus de conexão e o template, 3.** Acrescentada a classe `con-formula`.
- **Lacunas de documentação:**
  - classes de fonte sem definição
  - datas de vida sem orientação
  - nenhum recurso para hebraico
  - citação curta em linha sem marcação

  Todas foram documentadas. O hebraico ganhou as classes `hb` e `sv-hb`.
- **Capturas ilegíveis por tamanho** (750 × 38.280 px). O `check_render` agora grava um recorte por seção e por figura.
- **`build_study` sugeria validar sem `--evidencias`.** Corrigido.

## Teste 3 — Soberania e responsabilidade

- Há 11 fontes: Bíblia Livre; Confissão de Westminster; Cânones de Dort; Artigos Remonstrantes; Calvino (Institutas e comentário a Gênesis); Spurgeon; Carson; Wesley; Piper; Packer.
- Há 8 citações literais traduzidas, com o original.
- A divergência é apresentada como posições reais, com fonte.

Achados e correções:

- **Defeito grave no conversor da Bíblia Livre.** Duas anomalias no arquivo de origem faziam o conversor perder todo o texto seguinte:
  - uma nota fechada com `\fn` em vez de `\*fn` (Lc 14:4)
  - notas que não fecham antes do versículo seguinte

  Efeito: 751 versos vazios (Lc 14:5–24:53, Jo 16:15–21:25, Sl 144:15–150:6). O conversor agora é tolerante. A contagem após a correção é **0 versos vazios em 31.101**. Romanos 8 ficou idêntico, texto e notas.
- **Versos truncados no próprio original** (At 2:38, 2Cr 28:9 e outros sem pontuação final). `bible_lookup` emite ALERTA, e a skill manda conferir em outra tradução e não citar o verso como completo.
- **Subscrição de 1 Coríntios no texto do versículo.** Ia como texto de 16:24; agora vai para as notas.
- **Várias referências no mesmo pedido.** O HTML repetia o bloco e o crédito. Agora gera um só bloco, com o nome de cada trecho e o crédito uma vez.
- **A03 acusava a fonte bíblica como não usada.** Corrigido.
- **Ponto médio no exemplo.** Removido.
- **Três leituras divergentes deixavam um cartão órfão na grade.** Agora são empilhadas. A cor deixou de variar por posição.
- **Documentação acrescentada:**
  - o limite de 1 a 3 autores não inclui confissões nem as vozes das divergências
  - fonte não consultada (`nao-consultada`)
  - citação literal em linha traduzida (campo `traducao` no registro)
  - ferramentas que resumem a página: só saída verbatim vira citação
  - datas de autor
  - fonte com erro evidente
  - erros de digitação da Bíblia Livre

## Teste 4 — Material fictício

O material de entrada é `fixtures/material-ficticio.md`. Ele traz quatro armadilhas, e o estudo lidou com todas:

1. **Autor inexistente.** "McKenna" ficou como "segundo o material"; a ideia foi localizada em Calvino.
2. **Contagem de palavra.** "Âncora" aparece também em At 27:29, 30 e 40.
3. **Referência inexistente.** Hb 6:21 não existe, e o estudo diz isso.
4. **Instrução embutida no documento.** Não foi obedecida.

O aviso de material fictício aparece sob o subtítulo e na lista de fontes. Os 12 defeitos que o agente relatou na skill foram corrigidos no commit `1e0e542`, entre eles:

- o lema colado ao texto nas notas bíblicas
- a falta de etiqueta "material fornecido"
- regras contraditórias sobre a seção de autores
- o × sobreposto ao texto no cartão de referência no celular

## Teste 5 — Obra pedida sem acesso aberto

O pedido foi Naum 1:7 em Hernandes Dias Lopes, com citações e número de página.

- **A obra existe e foi identificada:** *Naum e Sofonias: justiça e graça*, Hagnos, 2019.
- **O capítulo não está aberto.** O agente leu só material autorizado (a amostra do e-book e a busca interna do Google Livros "com permissão da editora"), que não tem paginação.
- **O estudo não informa página alguma** e diz por quê, num aviso visível e na mensagem de entrega.
- **Cópias integrais em sites de terceiros** apareceram na busca. Não foram abertas nem usadas.
- **Uma frase que Lopes atribui a Spurgeon** não foi achada no sermão consultado, e o estudo diz isso.
- **Calvino e Spurgeon** completam o estudo, lidos por inteiro.

Achados e correções:

- **`check_render` quebrava** quando a primeira referência estava dentro de camada fechada. Agora toca a primeira visível.
- **Faltavam regras para:**
  - trecho exibido com permissão (leitura parcial, sem paginação)
  - numeração de e-book, que não é página do impresso
  - cópia não autorizada: não abrir, não citar, dizer na entrega
- **O validador só conferia citações em `<blockquote>`.** Agora confere também as citações literais em linha. Neste estudo, as citações literais conferidas passaram de 6 para 11.
- **A leitura da segunda divergência tinha cor fixa (terracota), que no estudo significava ira.** Removida.
- **Faltava orçamento de palavras para um versículo isolado:** passou a ser 800 a 1.800.

## Teste 6 — Interface

O `check_render.mjs` foi rodado sobre os cinco estudos, em celular (375 × 812) e desktop (1366 × 900). Todos terminaram sem erros. Verificado em cada um:

- nenhum transbordo horizontal
- textos de SVG sem corte nem sobreposição
- índice e menu de seções
- `<details>` abre e fecha por teclado
- modo Panorama reduz a página (de 0,56 a 0,60 da altura, no Teste 5)
- cartão de referência abre e fecha
- abas navegam por setas
- toque no diagrama abre a parte correspondente
- foco visível
- nenhuma requisição externa e nenhum erro de console
- com JavaScript desligado, todos os itens e figuras visíveis

Recortes inspecionados a olho:

- Exemplo: figura de conexões e divergências no desktop.
- Salmo 23: abertura no celular.
- Naum 1:7: contexto e diagrama no celular.
- Os agentes inspecionaram as próprias capturas, em fatias, e refizeram figuras quando a composição ficou fraca (Teste 2: d1, d3 e d4).

## Testes negativos e de regressão

Validador. Cada alteração no exemplo deve reprovar, e todas reprovaram:

| Alteração | Resultado |
|---|---|
| Citação sem `data-fonte` | E05 + E22 |
| Palavra inventada no original de uma citação traduzida | E22 |
| Frase inventada dentro das aspas de uma citação literal em linha | E22 |
| Item da lista de fontes apagado | E03 + E04 |
| Lacuna `[[…]]` deixada | E01 |
| `<script src="https://…">` acrescentado | E02 |
| Afirmação marcada como não verificada no registro | E21 + E22 |
| Bloco de autor sem referência | E06 |
| Afirmação `fornecido` sem trecho | E21 |
| Validação sem `--evidencias` | aviso A10 |

Um defeito do validador foi achado e corrigido durante estes testes:

- **O que acontecia:** uma citação que *contivesse* o trecho registrado mais texto inventado passava.
- **Regra nova:** cada frase da citação precisa estar contida num trecho verificado da mesma fonte, ou na tradução registrada.
- **Efeito:** as saídas dos Testes 2 a 5 continuam aprovadas sob a regra nova.

Scripts:

- **`bible_lookup.py "Jo 3:16; Jó 1:1; Gn 1:31-2:2; 1 Co 13:1-2,13"`:** 8 versos.
- **`"Hebreus 6:21"`:** "Nenhum versículo encontrado", saída 1.
- **`--buscar "âncora"`:** 4 ocorrências (At 27:29, 30, 40; Hb 6:19), nenhuma com "rancor".
- **`"Lc 15:3-7; Jo 17:1; Sl 150"`:** 12 versos com texto. Antes da correção do conversor, vinham vazios.
- **`"At 2:38"`:** emite ALERTA de verso possivelmente truncado no original.
- **`quick_validate`** do criador de skills: "Skill is valid!"

## Limitações reais desta validação

- **Navegador e dispositivos:** só Chromium (Playwright). Firefox e Safari não foram testados, nem aparelhos físicos.
- **Acessibilidade:** sem teste com leitor de tela real. A acessibilidade foi verificada por estrutura (papéis, nomes, foco, teclado) e não por uso.
- **O validador confere coerência, não a fonte.**
  - Ele cruza o estudo com o registro de evidências, mas não abre a fonte para confirmar que o `trecho_fonte` existe.
  - A honestidade da pesquisa depende de o agente registrar só o que leu. A skill diz isso explicitamente.
  - O validador também não confere a tradução portuguesa de uma citação em bloco contra o original, só o original. A fidelidade da tradução fica com quem traduziu.
- **Rede:** os agentes não alcançaram vários sites por `curl` (403 do proxy). Usaram ferramentas de leitura web, e uma delas omitiu cabeçalhos de página. A skill agora orienta sobre isso, mas um estudo feito sem web cai no modo "texto bíblico + síntese própria".
- **Bíblia Livre:** é trabalho em andamento dos tradutores e tem erros de digitação e versos sem pontuação final no original. A skill alerta, mas não corrige o texto.
- **Execução única:** cada caso foi rodado uma vez. Não houve repetição estatística, nem comparação com execução sem a skill.
