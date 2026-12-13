# Atlas Bíblico Visual

Skill para o Claude que transforma uma passagem, um tema, uma pergunta ou um documento em um **estudo bíblico visual e interativo**: um único arquivo HTML, com ilustrações originais, camadas expansíveis, autores citados com fonte verificável e lista de fontes conferidas. Abre em qualquer navegador, sem internet e sem instalação.

- **Prioridade teológica:** tradição reformada, com apresentação honesta de outras leituras.
- **Regra central:** nada é atribuído a um autor sem que a fonte tenha sido lida na sessão. O que não pôde ser verificado é declarado ou omitido.
- **Texto bíblico:** Bíblia Livre (licença aberta), incluída na skill.

Veja o resultado em `examples/example-study.html` (Romanos 8:1-17).

## Como pedir

Depois de instalada, a skill é acionada por pedidos como:

- "Estude Romanos 8"
- "Explique Isaías 6:1-8"
- "O que Calvino e Sproul ensinaram sobre João 6?"
- "Crie um estudo visual sobre a nova aliança"
- "Como conciliar a soberania de Deus e a responsabilidade humana?"
- "Transforme este PDF em um estudo bíblico visual" (com o arquivo anexado)

No Claude Code também é possível chamar diretamente: `/atlas-biblico-visual Salmo 23`.

O Claude entrega o arquivo HTML e um resumo curto com o recorte adotado, as fontes consultadas e as limitações.

## Instalação

### Claude.ai (web e aplicativo de desktop)

1. Nas configurações, confirme que **Code execution and file creation** está ativado (a skill usa scripts em Python).
2. Abra **Customize → Skills**.
3. Clique em **+** (Add) e escolha a opção de envio (**Upload skill**).
4. Envie o arquivo `atlas-biblico-visual.zip` (a pasta `atlas-biblico-visual` é a raiz interna do ZIP — não recompacte de outra forma).
5. Ative a skill na lista.

Os nomes dos menus mudam com alguma frequência. Se não encontrar, consulte a página oficial: <https://support.claude.com/en/articles/12512180>.

### Claude Code

Skill pessoal (vale em todos os projetos):

```bash
mkdir -p ~/.claude/skills
unzip atlas-biblico-visual.zip -d ~/.claude/skills/
```

Skill de projeto (vale só no repositório e pode ser versionada com ele):

```bash
mkdir -p .claude/skills
unzip atlas-biblico-visual.zip -d .claude/skills/
```

Confira com `/skills` dentro do Claude Code. Documentação: <https://code.claude.com/docs/en/skills>.

### Sincronização pela conta

Skills ativadas na conta do claude.ai são carregadas automaticamente pelo Claude Code (versão 2.1.273 ou superior) quando se entra com a **mesma conta**. Elas ficam em `~/.claude/skills/synced/` e aparecem em `/skills` com a marca "claude.ai sync". Assim, basta enviar o ZIP pelo Claude.ai para a skill ficar disponível nos dois lugares.

Limites: a sincronização é de mão única (do claude.ai para o Claude Code) e não funciona em sessões autenticadas por chave de API ou por provedores de nuvem (Bedrock, Vertex) — nesses casos, instale pela pasta, como acima. Para desligá-la, use `"syncClaudeAiSkills": false` nas configurações do Claude Code. Esse comportamento foi conferido na documentação oficial em dezembro de 2026 e pode mudar.

## Requisitos

| Recurso | Necessário para | Sem ele |
|---|---|---|
| Python 3.8+ (só biblioteca padrão) | Texto bíblico, montagem e validação | O Claude monta o HTML à mão e declara que a validação não rodou |
| Busca e leitura na web | Pesquisa de autores | Estudo só com o texto bíblico e análise própria, com a limitação declarada |
| Node.js + Playwright (Chromium) | Inspeção visual automática | A inspeção fica declarada como pendente |

No Claude.ai, o ambiente de execução de código já traz Python; a inspeção com Playwright depende do que o ambiente oferecer.

## Estrutura

```
atlas-biblico-visual/
├── SKILL.md                         fluxo de trabalho (o que o Claude lê primeiro)
├── README.md                        este arquivo
├── references/
│   ├── theological-research.md      como pesquisar
│   ├── source-verification.md       regras de citação e registro de evidências
│   ├── study-composition.md         estrutura por tipo de entrada, redação
│   ├── visual-design-system.md      paleta, componentes, regras de SVG
│   └── accessibility-and-interaction.md
├── templates/study-template.html    esqueleto com CSS e JavaScript embutidos
├── scripts/
│   ├── bible_lookup.py              texto bíblico offline
│   ├── build_study.py               monta o HTML final
│   ├── validate_study.py            validação estrutural e de fontes
│   ├── check_render.mjs             inspeção em navegador (celular e desktop)
│   └── convert_blivre.py            manutenção: reconstrói o arquivo da Bíblia
├── assets/
│   ├── biblia-livre.json.gz         Bíblia Livre (66 livros)
│   ├── fontes.css                   Gentium Book Plus embutível (latino e grego)
│   └── OFL-GentiumBookPlus.txt      licença da fonte
├── examples/                        estudo de Romanos 8:1-17, fragmento e registro de evidências
└── tests/                           casos de teste, material fictício e relatório de validação
```

## Uso dos scripts fora do Claude

```bash
python scripts/bible_lookup.py "Romanos 8:1-17"            # texto
python scripts/bible_lookup.py "Sl 23" --format html       # bloco pronto para o template
python scripts/bible_lookup.py --buscar "adoção"           # busca por palavra
python scripts/build_study.py estudo.conteudo.html -o estudo.html
python scripts/validate_study.py estudo.html --evidencias estudo.evidencias.json
node scripts/check_render.mjs estudo.html --out capturas/   # página inteira + recortes por seção e figura
```

## Limitações conhecidas

- **A qualidade da pesquisa depende das fontes públicas disponíveis.** Livros modernos pagos não são consultados; a skill usa o que os autores publicaram abertamente e declara a diferença.
- **Bíblia Livre** é uma tradução em andamento, com linguagem formal ("vós"). A edição incluída segue o texto crítico no Novo Testamento. Outras traduções só aparecem em comparações pontuais. Alguns versos terminam sem pontuação no próprio original (At 2:38, 2Cr 28:9 e outros); o script emite ALERTA e a skill manda conferir em outra tradução.
- **Dados de línguas originais** (contagens, análise de verbos) dependem de a sessão conseguir baixar bases abertas; sem isso, o estudo não traz números.
- **Acessibilidade** foi testada por automação em Chromium (teclado, toque, sem JavaScript, movimento reduzido). Não houve teste com leitores de tela reais nem em Safari ou Firefox.
- **O validador confere coerência, não verdade.** Ele garante que toda citação tem fonte e trecho registrados; a fidelidade do trecho depende de o Claude ter lido a fonte, o que o fluxo exige e o registro documenta.

Detalhes e resultados dos testes: `tests/validation-report.md`.

## Créditos e licenças

- **Texto bíblico:** Bíblia Livre (BLIVRE), Copyright © Diego Santos, Mario Sérgio e Marco Teles — <http://sites.google.com/site/biblialivre/>, repositório <https://github.com/blivre/BibliaLivre> (versão de 12 jan. 2025). Licença Creative Commons Atribuição 3.0 Brasil. Convertida sem alteração de redação; o crédito acompanha todo texto reproduzido nos estudos.
- **Tipografia:** Gentium Book Plus, Copyright © 2003–2022 SIL International, SIL Open Font License 1.1 (`assets/OFL-GentiumBookPlus.txt`). Subconjuntos latino e grego embutidos em cada estudo.
- **Ilustrações do exemplo e do template:** originais, criadas para esta skill.
- **Fontes do estudo de exemplo:** listadas no próprio estudo.
