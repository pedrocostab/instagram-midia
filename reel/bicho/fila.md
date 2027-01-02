# Fila do @construindoanimais

A pista é a frase dita no FIM do vídeo ANTERIOR. Confirme a habilidade em fonte confiável antes de escrever; se não se confirmar, troque o bicho e a pista.

| # | bicho | pista que o anuncia | cenário | situação |
|---|---|---|---|---|
| | Polvo | | mar | feito 26/12 |
| | Coruja | | floresta à noite | feito 26/12 |
| | Tatu-bola | "E o próximo vira uma bola." | caatinga | feito 26/12 |
| 1 | Poraquê | (anunciado no tatu) "E o próximo dá choque." | rio amazônico | feito 27/12 (manhã, avulso) |
| 2 | Camaleão | "E o próximo atira a língua." | galhos na mata | feito 27/12 (noite, à mão) |
| 3 | Dromedário | "E o próximo atravessa o deserto sem beber." | dunas | feito 28/12 (manhã, à mão) |
| 4 | Baiacu | "E o próximo incha feito balão." | recife | feito 28/12 (noite, Buffer 20:43) |
| 5 | Girafa | "E o próximo precisa de um coração gigante." | savana | feito 29/12 (manhã, à mão) |
| 6 | Besouro-bombardeiro | "E o próximo dispara um jato fervendo." | chão da mata, escala macro | feito 29/12 (noite, Buffer 20:43) |
| 7 | Pica-pau | "E o próximo bate a cabeça o dia inteiro." | tronco | feito 30/12 (manhã, à mão) |
| 8 | Morcego | "E o próximo enxerga com o ouvido." | caverna | feito 30/12 (noite, Buffer 20:43) |
| 9 | Axolote | "E o próximo faz crescer outra perna." | lago | feito 31/12 (manhã, à mão) |
| 10 | Cascavel | "E o próximo enxerga calor." | cerrado à noite | feito 31/12 (noite, Buffer 20:43) |
| 11 | Tamanduá-bandeira | "E o próximo não tem nenhum dente." | cerrado de dia | feito 01/01 (manhã, à mão) |
| 12 | Vaga-lume | "E o próximo acende sozinho." | campo ao anoitecer | feito 01/01 (noite, Buffer 20:43) |
| 13 | Beija-flor | "E o próximo voa de ré." | jardim | feito 02/01 (manhã, à mão) |
| 14 | Ornitorrinco | "E o próximo bota ovo e dá leite." | riacho | feito 02/01 (noite, Buffer 20:43) |
| 15 | Polvo-mímico | "E o próximo se disfarça de outros bichos." | areia do mar | a fazer |
| 16 | Camarão-mantis | "E o próximo dá um soco que ferve a água." | toca no recife | a fazer |
| 17 | Bicho-preguiça | "E o próximo tem um jardim no pelo." | copa da mata, manhã | a fazer |
| 18 | Peixe-arqueiro | "E o próximo derruba o jantar com um cuspe." | mangue | a fazer |
| 19 | Pinguim-imperador | "E o próximo choca o ovo em cima do pé." | gelo | a fazer |
| 20 | Formiga-cortadeira | "E o próximo planta a própria comida." | formigueiro por dentro | a fazer |
| 21 | Peixe-pescador abissal | "E o próximo pesca com a própria cabeça." | mar profundo | a fazer |
| 22 | Elefante | "E o próximo tem um nariz que levanta um tronco." | savana com chuva | a fazer |
| 23 | Jacaré | "E o próximo fecha a boca com a força de um carro." | pantanal | a fazer |

Notas técnicas (28/12): `palco.js` tem renderizador, HUD, botão SEGUIR e círculo da pista prontos (exemplos: `dromedario/`, `baiacu/`); `capa.py` gera a capa sem a legenda. No Buffer, o vídeo entra primeiro por `upload_asset` (com a URL pública) e o `create_post` usa o `id` devolvido.

Notas técnicas (31/12): em `Grade`, a volta das colunas define o lado de fora da malha: se o corpo parecer um tubo cortado ao meio, inverta o sinal do cosseno. Exemplos novos: `axolote/` (pata que é cortada e cresce, células, fundo de lago) e `cascavel/` (corpo enrolado por pontos de controle, visão de calor em `term`, cerrado à noite). O próximo vídeo é o **tamanduá-bandeira**, anunciado na cascavel.

Notas técnicas (01/01/2027): `kit.js` reúne atalhos de malha, ícones 2D (`circ`, `txt`, `raios`, `xis`), `junta`, a formiga e o `cerradoDia`. Exemplos novos: `tamandua/` (pelo de verdade com milhares de fios, corpo que fica de pé, onça, formigueiro) e `vagalume/` (luz na barriga, campo à noite, larva, caracol, aranha, poste). O próximo vídeo é o **beija-flor**, anunciado no vaga-lume.

Notas técnicas (02/01/2027): exemplos novos: `beijaflor/` (penas instanciadas que seguem a superfície, asa com borrão e fase da batida, flor, balança, chuva de pizza, galho à noite, ninho) e `ornitorrinco/` (pelo fixo por malha, bico com sensores, pé com membrana que abre e fecha, margem do rio, fundo do rio, sala do cientista e toca; brilho em `f`). Em curvas (`getPointAt`), nunca passe fração negativa: trava o render. O próximo vídeo é o **polvo-mímico**, anunciado no ornitorrinco.
