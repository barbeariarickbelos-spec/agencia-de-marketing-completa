# Trilhas usadas (para NÃO repetir)
Regra do Henrique (19/12/2026: "Toda vez a mesma música, chat"): **música diferente a cada post**.
Não repetir a faixa dos últimos 3 posts; a mesma faixa no máximo 1 vez a cada 2 semanas. Antes de editar, olhar esta lista.
Todas do Mixkit (licença livre para redes sociais, uso comercial ok, sem crédito; não pode registrar nem vender).
Arquivos baixados: scratchpad/mixkit (ids antigos) e scratchpad/mixkit2. Download: https://assets.mixkit.co/music/<id>/<id>.mp3

| Data | Post | Faixa (Mixkit id) | BPM | Trecho |
|---|---|---|---|---|
| 07/12 | Reel apresentação | trilha original (sintetizada) | — | — |
| 09/12 | Reel 1 "Minha história" | Motivating Mornings, Ahjay Stelino (33) | 121 | 12,13 s |
| 09/12 | Story Rick Belos School | Happy Times (158) | 120 | — |
| 11/12 | Reel "Assinatura escraviza?" | Happy Times (158) | 120 | — |
| 15/12 | Reel "Seu melhor barbeiro vai embora" | Happy Times (158) | 120 | — |
| 19/12 | Reel "Gestão, cultura e padrão" v2 (apagado) | Happy Times (158) | 120 | — |
| 19/12 | Story "A máquina de renovar a autoestima" v2 | Happy Times (158) | 120 | 12,027 s |
| 19/12 | Reel "Gestão, cultura e padrão" v4 (não usada: fraca, sem grave) | **Basketball Training, Arulo (349)** | 90 | 31,995 s (bumbo entra; bateria até 64 s) |
| 20/12 | Reel "Gestão, cultura e padrão" v5 (fila 21h) | **Try Me, Arulo (235)** | 136 | 10,588 s: 2 compassos de suspense no gancho, DROP em 14,118 s no 1º corte; termina no break (37,9 a 38,8 s) |
| 20/12 | Story curto do Reel "Gestão" | Try Me, Arulo (235) (mesma do Reel, é a chamada dele) | 136 | 10,588 s, drop no 1º corte |
| 22/12 (agendado) | Reel A "Agenda lotada em dezembro. E o seu janeiro?" (ter 22/12) | **Lord Knows, Arulo (293)** | 130 (caixa a cada 1,846 s) | 7,41 s: drop em 11,10 s no 1º corte (3,69 s) |
| 23/12 (agendado) | Reel B "Barbeiro: 3 hábitos" (qua 23/12) | **Party, Arulo (303)** | 136 (meia batida 68) | drop em 13,98 s no 1º corte |
| 24/12 (agendado) | Reel C Natal do time (qui 24/12) | **Let's All Dance This Christmas, Michael Ramir C. (911)** | 120 | a partir de 2,54 s (funk/disco alegre, sem drop) |
| 27/12 (agendado) | Reel D "3 números que eu olho toda semana" (dom 27/12) | **21, Arulo (445)** | 135 | drop em 14,21 s no 1º corte |

## Como escolher (lição de 20/12)
- "Música da hora" = grave pesado (808) + batida marcada. Medir antes com scratchpad/r15/ana2.py: **punch acima de ~15 e grave acima de ~0,3**. A Basketball Training tinha punch 4,9 e grave 0,04: bonita, mas sem força.
- Procurar o **drop** (silêncio curto e depois a batida cheia) e fazer ele cair no 1º corte, logo depois do gancho. Os outros cortes caem em tempo par (bumbo ou palma). Grade: tempo = 60/BPM, compasso a partir do 0 da faixa.
- **BPM: conferir pela repetição do bumbo/caixa** (scratchpad/r15/kicks.py), não só pelo pente/autocorrelação: em 21/12 o pente deu 102 para a Party (é 136) e 71 para a Lord Knows (é 130).

## Banco de próximas (ainda não usadas; BPM medido)
- Lil Pump Type, Arulo (410): trap, punch 32, grave 0,44, drop em ~14 s (entrada -35 dB → -9 dB).
- Thunder, Arulo (318): trap sombrio, punch 30, drop em ~20 s.
- Carti Bih, Arulo (418): trap, drop em ~16 s.
(baixadas em scratchpad/mixkit3)
- Need for speed, Arulo (369): trap determinado, 140 BPM, forte a partir de 12 s.
- Like a Loop Machine, Michael Ramir C. (876): baixo insistente, 105 BPM, energia constante.
- Hooligans, Michael Ramir C. (998): rock determinado, 100 BPM.
- Outras já baixadas sem nome anotado: 173 (~120 BPM), 32 (~99), 738 Hip Hop 02 de Lily J (~96, R&B calmo), 31 (~136), 474 (~81), 1000 (~83).
