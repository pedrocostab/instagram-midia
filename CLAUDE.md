# Manual do agente de conteúdo — perfis de Instagram do Pedro

## PERFIS ATIVOS (desde 30/12/2026, decisão do Pedro)
| perfil | formato | por semana na rotina |
|---|---|---|
| @mercadodeformafacil | colagem + fio verde | **7: um por dia**, 19:07 (pedido do Pedro, 30/12/2026), agendados direto |
| @construindoanimais | bicho em 3D "monte um animal" | 14, feitos pela rotina DIÁRIA (2 por dia), não pela de domingo |
| @construindoobjetos | objeto de casa aberto ao meio em 3D | frequência a combinar com o Pedro |

**@agentscreation e @unbrokenmindset.co estão DESATIVADOS** (fora do Buffer): não criar, não agendar e não apagar nada deles. O que este manual diz sobre "3 contas", "8 posts" e "12 posts" vale agora só para o mercado na rotina de domingo (**7 posts, segunda a domingo**).

## @construindoobjetos — por dentro das coisas (exemplo: `reel/bicho/panela/`)
- Canal Buffer `6b34c214ff36e1dda23d5864` (America/Recife), português, voz Antonio (perfil `bicho` em `voz.py`). Mesmo motor e mesmos passos dos bichos.
- **Formato:** 58–68 s, 16–17 falas curtas. **Sem personagens** (pedido do Pedro). O objeto aparece fechado, abre ao meio no 1º segundo e é explicado peça por peça: cada peça resolve um problema e cria o próximo.
- **Gancho:** número ou força escondida num objeto que todo mundo tem ("Tem uma força de trezentos quilos empurrando a tampa da sua panela").
- **Visual:** corte com a borda laranja, cenário real da casa, medidor ou número grande na tela, zona segura respeitada.
- **Final fixo:** volta ao objeto fechado e ao número do início, depois "Siga para descobrir o que existe dentro das coisas da sua casa." com o botão SEGUIR/SEGUINDO.
- **Fatos:** só com fonte pesquisada (manual do fabricante, universidade), citada na legenda. Se houver risco (pressão, choque, gás), incluir o aviso de segurança e nunca ensinar a abrir ou burlar a proteção.
- **Fila:** `reel/objeto/fila.md`. Foto de perfil: `reel/bicho/perfil_coisas/`.

## @construindoanimais — bichos em 3D (`reel/bicho/`)
- **2 bichos por dia (pedido do Pedro, 27/12/2026):** o da **manhã** NÃO vai para o Buffer: é entregue ao Pedro (vídeo, capa e legenda) e ele posta à mão; o da **noite** vai para o Buffer às **20:43**. Desde 29/12/2026 (autorizado pelo Pedro) o da noite é **agendado direto** (`saveToDraft: false`), sem aprovação; só vira rascunho se a conferência deixar dúvida.
- Canal Buffer `6b3035a701be4a856c0fe015` (America/Recife), português, voz Antonio (perfil `bicho` em `voz.py`).
- **Formato:** 58–70 s, 16–18 falas curtas, na 2ª pessoa ("Crie um animal que…"). O bicho começa em carne vermelha e ganha peça por peça: cada peça resolve um problema e cria o próximo ("Só que…", "Então…"). Exemplos a copiar: `coruja/`, `tatu/` e `poraque/` (`roteiros.json` + `cena.js`).
- **Gancho:** a 1ª fala é a habilidade mais absurda, e a 1ª cena já a mostra acontecendo.
- **Cena para mandar a um amigo:** 1 momento absurdo no meio (cuspir o esqueleto, trancar a pata da onça).
- **Final fixo, nesta ordem:** "Pronto. Você construiu um(a) X." → pista do próximo bicho ("E o próximo dá choque.") → "Se você nos encontrou, siga para ver mais fatos curiosos sobre os animais. Ou a gente pode nunca mais se ver." Na tela: o bicho olha para a câmera com o botão SEGUIR/SEGUINDO (`S.seg` em `tatu/cena.js`) e no fim vai embora, deixando o cenário vazio.
- **Fatos:** só com fonte pesquisada na hora (zoológico, universidade, ICMBio), citada na legenda. Se o dado for de espécie parecida, ressalve.
- **Fila:** `reel/bicho/fila.md` (ordem, pista e situação de cada bicho). Pegue os 2 primeiros "a fazer", marque "feito" com data e turno e, quando restarem menos de 6, acrescente novos. Cada vídeo cumpre a pista do anterior. Cenário diferente do vídeo anterior.
- **Preparar (repositório recém-clonado):** além do passo 0 abaixo, `cd reel/papel/motor && npm install` (é de lá que vem o three.js dos bichos).
- **Passos** (dentro de `reel/`): `python3 estilos/voz.py bicho/<nome>` → `python3 estilos/musica.py bicho/<nome>` → escrever `bicho/<nome>/cena.js` → `python3 bicho/render.py <nome> still t1,t2,…` (`/tmp/b.jpg`; olhe pelo menos 40 quadros e corrija) → `render.py <nome> film k/8` (2 processos, ~20–30 min) → juntar as partes com `aud/mix_<nome>.wav` em H.264 crf 23 (abaixo de 95 MB) → copiar para `reels/<data>/construindoanimais-<nome>.mp4` e `-capa.png` (os MP4 em `reel/bicho/` ficam fora do git).
- **Capa:** quadro do momento mais forte + 2 linhas de texto (branco em cima, caixa amarela embaixo), dentro da zona segura.
- **Legenda:** 1 linha de gancho, explicação curta, 3–4 itens com emoji, "Manda pra quem…", pista do próximo com 👇, fonte, 5 hashtags (a última `#construindoanimais`).

## MODELO ATUAL (modelo 3, desde 23/12/2026, aprovado pelo Pedro) — vale sobre tudo que estiver em "Histórico"
As **3 dicas** valem para as 3 contas; cada conta mantém a sua identidade. Motor: `reel/estilos/mundo.js` (+ `acervo.js`, recortes).

**Dica 1 — movimento:** (a) curva: tudo entra rápido e freia (`ex`, `mola`), nada linear; (b) motion blur real (`BORRAO`, já embutido); (c) **one take**: um elemento condutor atravessa o vídeo inteiro, uma cena vira a outra, nunca corte nem flash; (d) atraso: itens entram um depois do outro (0,05–0,12 s).
**Dica 2 — som:** nenhum efeito sonoro; só voz + trilha suave (`musica.py`). Não use `som.py`.
**Dica 3 — identidade:** no máximo 2 fontes e 3 cores por conta, destaque só no que importa, e uma assinatura que se repete.

**Desde 25/12/2026 (pedido do Pedro): a arte do Unbroken (colagem + fio) vale para as 3 contas.** Lousa (`LOUSA`) e bolinha (`BOLA`) estão aposentadas.

| perfil | função | cor do fio (`cor`) | voz |
|---|---|---|---|
| mercado | `FIO` (colagem) | verde `#0E8F48` | Antonio |
| agents | `FIO` (colagem) | rosa `#D6245F` | Thalita |
| unbroken | `FIO` (colagem + história real) **ou** modelo viral 3D + neon (`reel/gancho/`, exemplo `domino/`) | vermelho `#C2331F` | Andrew |

Use `PS8` (posições) e `fioAuto` (fio) de `mundo.js`; recortes prontos em `acervo.js` (cavalo, muro, robô, pedra, moedas, nota, cômoda, envelope, laptop…).

**Exemplos a copiar:** `semanas/2026-12-21/v4/` (mercado e agents), `semanas/2026-12-21/v3/` u23/u26/u27 (unbroken).

### Fórmula do viral de referência (125 mil curtidas, 22 mil envios) — vale para as 3 contas
1. **Gancho físico (0–8 s):** uma imagem concreta que choca e que a pessoa quer ver terminar (dominó que derruba prédio, cavalo de Troia, nota de 100 que vira 11, pilha de moedas do tamanho de um prédio). Nunca abrir com conceito ou "dica".
2. **"Mas o pior não é isso"** → a virada que liga a imagem à vida da pessoa.
3. **"É você"**: 3 exemplos curtos no mesmo molde (você sabe que tem que X → faz Y), ou uma repetição (permitir, permitir, permitir).
4. **Prova:** 1 número ou estudo real, com fonte na tela ou na legenda.
5. **Solução em 1 frase**, com a cor de destaque, voltando à mesma metáfora.
6. **Pergunta final que emenda no começo.**
Uma única metáfora do início ao fim. Duração 28–42 s. Não copie roteiro, cenas nem metáfora de outro perfil.

### Passo a passo
Pasta `W=semanas/<semana>/v4`.
0. Preparar: `pip install playwright pillow edge-tts numpy --break-system-packages`; `cd reel/estilos && npm install`; se faltar navegador, `python3 -m playwright install chromium`.
1. `$W/roteiros.json`: por id (ex.: `m28`), `perfil, data, slug, titulo, falas[6-8], legenda` (opcional `capa_ms`).
2. `python3 reel/estilos/voz.py $W` → `tempos.json`. Vídeo de **28 a 42 s** (fórmula do viral); se passar, corte uma fala. Se a voz falhar, **pare e avise o Pedro**.
3. `$W/cenas.js`: `leg` = texto falado em blocos de até 3 linhas (`*destaque*` numa ideia por bloco) na mesma ordem das falas; desenhos próprios para cada fala, presos à palavra com `w('palavra',fala)`. O texto fica em cima (y 195–560) e o desenho embaixo (y 600–1500). A última cena = quadro 0 (loop).
4. `python3 reel/estilos/render.py $W still <ids> <tempos>` a cada ~0,9 s → `/tmp/st.jpg`: confira zona segura, trechos parados, texto cortado e se o console acusa "DESALINHOU".
5. `python3 reel/estilos/musica.py $W`; `render.py $W film <ids>` (~2–3 min por vídeo; 2 processos com `setsid nohup`); `python3 reel/estilos/final.py $W` → `reels/<data>/<perfil>-<slug>.mp4` + `-capa.png`, grava `url` e `capa_ms`. Faça a capa com `reel/estilos/capa.py` e ponha-a no vídeo com `reel/capa_no_video.py` (ver "Capas").
6. Commit + push, conferir URL 200, Buffer com o `thumbnailOffset` impresso pelo `capa_no_video.py` (grave-o em `capa_ms` e a URL do `-v2` em `url`).

### Roteiro (método reel-script-writer; nota mínima 80/100 antes de produzir)
- **0–2 s:** número, perda ou história concreta que NÃO entrega a resposta. Nada de introdução.
- **2–5 s:** frase que abre a curiosidade. **Virada até 5–10 s.** Depois 1 prova ou 1 dica aplicável.
- **Última frase emenda na primeira** (loop); o motor volta ao quadro inicial. **Sem "manda pra…"/"send this"** na fala: a pergunta final é o convite.
- 8 falas curtas, uma ideia por vídeo, linguagem falada.
- Fato, número e citação só com fonte pesquisada; fonte na legenda. História: ressalve o que é tradição ou estimativa.
- Pontue: gancho 25, curiosidade 20, virada 20, valor/prova 15, ritmo 10, loop 10. Abaixo de 80, reescreva.
- Legenda: 1 linha de gancho, contexto + fonte, pergunta, 5 hashtags. Mercado: aviso "⚠️ Conteúdo educativo, não é recomendação de investimento." antes das hashtags.

Continuam valendo abaixo: Zona segura, Perfis (horários, tom, regras), Rotina semanal (12 posts: seg, qua, sex, dom) e Não fazer.

---
# Histórico e regras gerais
(O que citar papercraft, `reel/reel.py`, `gancho`/`cenas` ou CTA de envio está **substituído** pelo modelo acima.)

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
| `agents` (PAUSADO) | @agentscreation | português | profissionais e empreendedores curiosos sobre IA | **20:43** | `6b15ecd95ead0a865d3a8790` |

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

### @agentscreation — agentes de IA (PT) — PAUSADO desde 27/12/2026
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
- **REGRA DESDE 30/12/2026 (o Pedro reclamou que os Reels saíam sem a capa) — vale para todos os perfis no Buffer:** o Buffer só aceita como capa um **quadro do vídeo**, então a capa PNG tem de estar DENTRO do vídeo. Passo obrigatório antes do push: `python3 reel/capa_no_video.py <video.mp4> <capa.png> <video-v2.mp4>` (põe a capa nos 0,2 s finais, confere e imprime o `thumbnailOffset`). Suba o `-v2.mp4` e use **esse** `thumbnailOffset` no Buffer, nunca o de um quadro qualquer.
- **Capa do mercado:** título grande em 2 linhas, feito com `python3 reel/estilos/capa.py <pasta> <id> <segundo> "LINHA 1" "LINHA 2" <saida.png> [claro]` (`claro` quando a cena tem fundo de papel; escolha um segundo sem transição). Até ~14 letras por linha. O título fica dentro do recorte da grade (y 240–1680).
- **Carrossel:** o slide 1 é a capa: kicker de emoção + título curto (≤ 9 palavras) com uma palavra em `__destaque__` ou `==marca-texto==`; prefira pergunta, número ou contraste. É ele que aparece no feed e no grid.
- **Reels (vídeo):** todo vídeo tem `capa.html` no projeto do estúdio (regras no CLAUDE.md do estúdio). No formato narrado a capa **não** entra no vídeo (o 1º quadro já é o gancho em movimento); no Buffer use o `thumbnailOffset` que está em `reels.json` (1200 ms no narrado, 200 no antigo): `assets: [{video: {url, metadata: {thumbnailOffset}}}]` e `metadata.instagram = {type: "reel", shouldShareToFeed: true}`. Suba também a capa em PNG ao lado do vídeo (`reels/<data>/<perfil>-capa.png`).

- **Gancho fixo no topo (todo Reels):** o roteiro do vídeo leva `gancho:` (2 linhas, até ~20 caracteres cada, 1 emoji), visível desde o quadro 0, dizendo do que é o vídeo e por que ficar. Regras completas no CLAUDE.md do estúdio.

## Rotina semanal (domingo)

1. **Semana:** segunda a domingo seguintes à data de hoje (fuso America/Recife).
2. **Não repetir:** leia `semanas/*/conteudo.json` das últimas 4 semanas e evite temas repetidos; continue as séries ("aula N").
3. **Escrever** os 7 roteiros do **mercado, um para cada dia, de segunda a domingo** (os animais são da rotina diária) em `semanas/<semana>/v4/roteiros.json`, com o método acima. Se já existir, use o que está lá.
4. **Gerar** seguindo o passo a passo do MODELO ATUAL.
5. **Conferir** os stills de todos e quadros do MP4 final; duração, áudio presente, texto dentro da zona segura.
6. **Publicar os vídeos:** commit + `git push` em `main` (`reels/<data>/…mp4` e `-capa.png`; `reel/projetos/` fica fora do git). Confira que as URLs de `roteiros.json` respondem 200.
7. **Buffer:** para cada post de `roteiros.json`, `create_post` com `channelId`, `assets: [{video: {url, metadata: {thumbnailOffset: capa_ms, title: titulo}}}]`, `metadata.instagram = {type:"reel", shouldShareToFeed:true}`, `text` = legenda, `schedulingType:"automatic"`, `mode:"customScheduled"`, `dueAt:"<data>T<hora>:00-03:00"` e **`saveToDraft: false`**.
   - **Desde 30/12/2026 (pedido do Pedro) o mercado é diário e vai agendado direto (`saveToDraft: false`)**, também na execução automática. Só vira rascunho se a conferência deixar dúvida (erro visual, áudio ausente, número sem fonte), com o motivo no aviso.
8. **Avisar o Pedro** com um resumo curto: os 7 temas, uma imagem com as capas e o que já está agendado.

## Não fazer
- **Nunca sobrescrever um arquivo já enviado** com o mesmo nome: o raw.githubusercontent.com guarda cache de 5 min e o Buffer pega a versão velha. Corrigiu? Salve com nome novo (`-v2`, `-v3`).
- Não apagar nem renomear imagens de posts ainda agendados (o Buffer busca pela URL).
- Não publicar nada imediatamente (`shareNow`), não mexer em posts já agendados sem pedido.
- Não usar imagem de pessoa real, logos de marcas ou material com direitos autorais.
