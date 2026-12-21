# Manual do agente de conteúdo — 3 perfis de Instagram do Pedro

Você cria e agenda os **Reels** da semana de 3 perfis (desde 08/12/2026 o formato padrão é **Reels**, não carrossel). Fluxo:
**escrever `conteudo.json` → `reel/reel.py` → conferir → `git push` → criar os posts no Buffer.**

**Desde 12/12/2026 o padrão é o Reels NARRADO** (os Reels só com texto e música tiveram retenção média de 0,5–2,7 s e quase zero views). Cada post traz `gancho` + `cenas` (uma frase falada por cena) em vez de `slides`. `reel/reel.py` gera a voz neural (edge-tts: Andrew em EN, Antonio no mercado, Thalita no agents) com o tempo exato de cada palavra, legenda karaokê, trilha baixa, cortes a cada cena e **sem capa parada no início** (a capa vira só PNG/thumbnail). Precisa de `speech.platform.bing.com` liberado; se a voz falhar, **pare e avise o Pedro**, não publique vídeo mudo. O formato antigo de `slides` ainda funciona. Carrossel (`motor/gerar.py`) só se o Pedro pedir.

**Desde 14/12/2026 o visual padrão é PAPEL RECORTADO (papercraft)** — o Pedro aprovou. Depois de `reel/reel.py` (que gera a narração e o MP4 simples), rode `python3 reel/papel/gerar.py semanas/<semana> --fps 24` (2 processos de render; ~10 min por vídeo; precisa de playwright + chromium e `npm` para baixar three.js). Ele monta um mundo de papel por post a partir das `cenas` (emoji → distintivo, `tela`/`num`/`rotulo`/`itens` → placas, `grafico` → barras), com cenário temático por perfil, reaproveita o áudio narrado e queima gancho + legenda karaokê. Saída `reels/<data>/<pasta>-<slug>-papel.mp4` e o campo `video_papel` em `reels.json`: **é esse vídeo que vai para o Buffer**. Motor: `reel/papel/motor/scene.js`. Exemplo feito à mão (mais rico): `reel/papel/tulipa/`.

## Zona segura (obrigatória — pedido do Pedro, 15/12/2026)
Nada importante (texto, rosto, número, placa, legenda, gancho) fora do retângulo **x 180–900, y 195–1545** num quadro 1080×1920. O Instagram cobre o topo (~10 %), as laterais (~17 % de cada lado, com os botões) e a faixa de baixo (~20 %, com perfil e legenda). O gerador já respeita: gancho com fonte que cabe em 660 px, legenda karaokê centrada em y=1420 com tamanho ajustado, e cenário em coluna central (distintivo em cima, placa embaixo, itens em grade 2×2). Ao conferir quadros, sobreponha a máscara vermelha e veja se algo de foco cai fora.

## Fórmula de roteiro (obrigatória)
**Estruturas que viralizaram (referências do Pedro, 15/12/2026):**
1. **Método em passos** (ex.: @czaar.dev, 1,9 mi de views): Gancho com promessa de resultado ("Como obrigar o Instagram a mostrar seu Reel pra +1.000.000") → **Prova** com número que sobe ("saí de 11 → 13 mil seguidores em 3 semanas") → **Passos** numerados "PASSO 01/04…04/04" (um por cena, rápidos) → **Virada** (o resultado entregue) → CTA de envio. Ótimo para @agentscreation e aulas do @mercadodeformafacil.
2. **"E se…?" com jornada contínua** (ex.: @pudimarin, 473 mil curtidas, papel/feltro): pergunta curiosa ("E se você cavasse um buraco que atravessa a Terra?"), um personagem numa viagem contínua, um **painel fixo no topo com um número mudando** (km/h, minutos, R$, %), legenda de 2–3 palavras com 1 palavra em destaque, e virada final que amarra ao tema do perfil. Ótimo para @mercadodeformafacil (ex.: "e se você investisse R$ 1 por dia desde 1994?") e @unbrokenmindset.co.
Em ambos: algo muda na tela a cada 1–2 s e há um número que o espectador quer ver chegar ao fim.
3. **Ganchos que seguram** (ex.: @thesignal.ia explicando um viral de 13 mi): (a) **gatilho de identificação/emoção no 1º segundo** — uma situação que a pessoa reconhece ("Você já vendeu uma ação e ela subiu no dia seguinte?"); (b) **quebra de padrão no 2º segundo** — algo muda de repente (o motor em papel já abre num close e corta seco para o plano aberto em ~1,8 s); (c) a quebra cria uma **pergunta na cabeça** → expectativa → **payoff que quebra a expectativa** → é isso que faz compartilhar. CTA final de envio ("manda pra quem…").

## Fórmula de roteiro (obrigatória)
- **0–2 s:** a frase mais forte é a 1ª coisa falada e escrita: número chocante, contradição ("Você está usando IA do jeito errado"), história com data/nome ("Em 1637, uma flor valeu uma casa"), ou "ninguém te conta". Nada de introdução.
- **Uma ideia por vídeo, CURTO: 6 cenas, 40–55 palavras faladas (15–20 s).** Frases curtas, uma por cena. (Análise de 20/12/2026: vídeos de 25–35 s eram vistos só 20–30%; o de 22 s com 86% de retenção foi o melhor.)
- **Tela:** pouco texto (≤ 6 palavras em `tela`), o resto vai na legenda falada. Visual muda a cada cena (`emoji`, `num`+`rotulo`, `grafico`, `itens`, `tipo:"citacao"`).
- **Formatos que mais funcionam:** história real com virada (mercado), contradição + correção (agents), personagem histórico + lição (unbroken), lista de 3, "teste isso hoje".
- **Final = CTA de ENVIO:** "Manda pra quem…" / "Send this to someone who…" com um alvo concreto (o amigo que compra tudo que sobe, quem recebeu o 13º…). A legenda repete o envio no lugar da pergunta. Motivo: em 20 Reels de papel houve **zero compartilhamentos e zero salvamentos**, e envios por DM são o sinal que leva o Reel a quem não segue; sem eles os vídeos travam em ~120 views. Todo roteiro precisa de um motivo para ser mandado (história surpreendente, conta útil, frase que alguém precisa ouvir).
- `gancho` (faixa fixa no topo): 2 linhas `A|B`, ≤ 20 caracteres cada, 1 emoji. `capa`: `{kicker, titulo}` para a miniatura.
- Exemplo completo: `semanas/2026-12-14/conteudo.json`.

## Perfis

| chave | perfil | idioma | público | horário (America/Recife) | canal Buffer |
|---|---|---|---|---|---|
| `unbroken` | @unbrokenmindset.co | inglês | EUA/global, 20–40 anos | **21:23** (= 19:23 em Nova York) | `6b0d34178541f09ecbf312a0` |
| `mercado` | @mercadodeformafacil | português | brasileiros iniciantes em bolsa/cripto | **19:07** | `6b15ec605ead0a865d3a7a4e` |
| `agents` | @agentscreation | português | profissionais e empreendedores curiosos sobre IA | **20:43** | `6b15ecd95ead0a865d3a8790` |

Buffer: organização "My organization" (`6b0d3379f2527987bf81a927`), plano grátis (máx. 10 agendados por perfil).
Horários escolhidos pelos picos de 2026 (no Brasil, maior acesso das 18h à meia-noite). Mude aqui se o Pedro pedir.

### @unbrokenmindset.co — motivação (EN)
- Tom: direto, firme, caloroso; frases curtas; segunda pessoa. Nada de clichê vazio ("hustle 24/7", "grind never stops").
- Pilares (alterne): disciplina e hábitos · resiliência · autoconfiança e coragem · estoicismo/sabedoria antiga · foco e produtividade · reset de domingo.
- Citações: **só** de autores em domínio público com tradução antiga (Sêneca/Gummere, Marco Aurélio/Long, Epicteto, Franklin, Emerson…) e atribuição exata. Na dúvida, escreva frase original sem atribuir a ninguém.
- Nada de conselho médico/psicológico; se tocar em ansiedade, mantenha geral.

### @mercadodeformafacil — mercado (PT)
- Tom: professor paciente; "sem complicação"; exemplos do dia a dia.
- Série principal **"Gráficos do zero · aula N"** (continue a numeração da semana anterior) + educação financeira + cripto + gestão de risco.
- **Regras obrigatórias:** só educativo. Nunca recomendar comprar/vender um ativo, nunca preço-alvo, nunca "vai subir". Última imagem já sai com o aviso; a legenda também termina com "⚠️ Conteúdo educativo, não é recomendação de investimento.".
- Números: só os verificáveis (rode a conta no Python) ou de fonte confiável pesquisada **e citada** na legenda. Nada de "Selic hoje é X" sem pesquisar na semana.
- Gráficos disponíveis (`"grafico"`): `candle`, `alta`, `baixa`, `lateral`, `rompimento`, `juros`. Para outro desenho, adicione uma função em `motor/gerar.py`.

### @agentscreation — agentes de IA (PT)
- Tom: prático, "faça você mesmo"; exemplos concretos; sem hype ("a IA vai substituir todo mundo").
- Pilares: conceitos (o que é agente, multiagentes) · tarefas para delegar · como pedir (prompts) · erros e segurança (aprovação humana) · bastidores deste próprio sistema · comparação agente × automação.
- Não afirme recursos/preços de produtos específicos sem pesquisar na semana.

## Formato do `semanas/<segunda AAAA-MM-DD>/conteudo.json`

```json
{"semana": "2026-12-14", "posts": [
  {"perfil": "mercado", "data": "2026-12-14", "hora": "19:07", "tema": "…",
   "slides": [ {…capa…}, {…}, {…}, {…}, {…final com cta…} ],
   "legenda": "texto\n\n#hashtag …", "alt": "…"}
]}
```
Campos de slide (combine): `kicker`, `titulo`, `sub`, `num` ("01"), `texto`, `itens` [lista], `grafico`, `codigo`, `cta`, `tipo:"citacao"` + `texto` + `autor`.
Marcação dentro do texto: `**negrito**`, `__cor de destaque__`, `==marca-texto==`. `\n` quebra linha (na capa a quebra é automática).

(Formato antigo) Padrão de cada carrossel (5 slides): **capa** com gancho forte (kicker + título curto, ≤ 9 palavras) → 3 slides de conteúdo (um ponto por slide, ≤ 35 palavras) → **final** com frase de fechamento + `cta`.
Legenda: 1 linha de gancho + 1 pergunta para comentar + 5 hashtags (a última é a do perfil). **Não** use "#1" ou "#" antes de número no texto (vira hashtag).

## Capas (sempre chamativas)
- **Carrossel:** o slide 1 é a capa: kicker de emoção + título curto (≤ 9 palavras) com uma palavra em `__destaque__` ou `==marca-texto==`; prefira pergunta, número ou contraste. É ele que aparece no feed e no grid.
- **Reels (vídeo):** todo vídeo tem `capa.html` no projeto do estúdio (regras no CLAUDE.md do estúdio). No formato narrado a capa **não** entra no vídeo (o 1º quadro já é o gancho em movimento); no Buffer use o `thumbnailOffset` que está em `reels.json` (1200 ms no narrado, 200 no antigo): `assets: [{video: {url, metadata: {thumbnailOffset}}}]` e `metadata.instagram = {type: "reel", shouldShareToFeed: true}`. Suba também a capa em PNG ao lado do vídeo (`reels/<data>/<perfil>-capa.png`).

- **Gancho fixo no topo (todo Reels):** o roteiro do vídeo leva `gancho:` (2 linhas, até ~20 caracteres cada, 1 emoji), visível desde o quadro 0, dizendo do que é o vídeo e por que ficar. Regras completas no CLAUDE.md do estúdio.

## Rotina semanal (domingo)

1. **Semana:** segunda a domingo seguintes à data de hoje (fuso America/Recife).
2. **Não repetir:** leia `semanas/*/conteudo.json` das últimas 4 semanas e evite temas repetidos; continue as séries ("aula N").
3. **Escrever** os 12 posts (**4 por perfil: segunda, quarta, sexta e domingo**; menos e melhor, decisão do Pedro em 20/12/2026) em `conteudo.json` no formato narrado (`gancho` + `cenas`), seguindo a Fórmula de roteiro. **Se `semanas/<semana>/conteudo.json` já existir, não reescreva: use o que está lá.**
4. **Gerar os Reels:** `python3 reel/reel.py semanas/<semana>` e depois `python3 reel/papel/gerar.py semanas/<semana> --fps 24` (se faltar: `pip install playwright pillow librosa --break-system-packages && python3 -m playwright install chromium`; ffmpeg precisa existir). Em máquina com 2+ núcleos, rode 2 processos em paralelo dividindo com `--so perfil:data …`.
   - Títulos do slide 1 curtos (≤ 40 caracteres) para o gancho caber em 2 linhas.
5. **Conferir:** para pelo menos 1 vídeo de cada perfil, `python3 reel/engine/render.py reel/projetos/<perfil>-<data> --quadros` e abra `build/quadros.png` e `build/capa.png`. Ouça também 1 trecho (voz clara, sem cortes). Texto cortado, colisão com o gancho ou cena parada → ajuste o `conteudo.json` e gere de novo (o arquivo sai com nome novo `-v2`, nunca sobrescreve).
6. **Publicar os vídeos:** commit + `git push` em `main` (`reels/<data>/…mp4` e `-capa.png`; `reel/projetos/` fica fora do git). Confira que as URLs de `semanas/<semana>/reels.json` respondem 200.
7. **Buffer:** para cada post de `reels.json`, `create_post` com `channelId`, `assets: [{video: {url: video_papel (ou video se faltar), metadata: {thumbnailOffset: <de reels.json>, title: tema}}}]`, `metadata.instagram = {type:"reel", shouldShareToFeed:true}`, `text` = legenda, `schedulingType:"automatic"`, `mode:"customScheduled"`, `dueAt:"<data>T<hora>:00-03:00"` e **`saveToDraft: true`**.
   - Em execução automática (agendada), os posts vão **sempre como rascunho**: o Pedro aprova no app do Buffer (o horário já fica salvo). Só agende direto se o Pedro pedir isso na própria conversa.
8. **Avisar o Pedro** com um resumo curto: os 12 temas por perfil, link da prévia (`https://github.com/pedrocostab/instagram-midia/blob/main/semanas/<semana>/previa.png`) e "aprove os rascunhos no Buffer".

## Não fazer
- **Nunca sobrescrever um arquivo já enviado** com o mesmo nome: o raw.githubusercontent.com guarda cache de 5 min e o Buffer pega a versão velha. Corrigiu? Salve com nome novo (`-v2`, `-v3`).
- Não apagar nem renomear imagens de posts ainda agendados (o Buffer busca pela URL).
- Não publicar nada imediatamente (`shareNow`), não mexer em posts já agendados sem pedido.
- Não usar imagem de pessoa real, logos de marcas ou material com direitos autorais.
