# Estilo aprovado do Henrique (Reels falados)

Versão de referência: **Reel 1 "Minha história" v11**, aprovada em 09/12/2026 e postada às 21h.
Arquivo: `agencia/editados/2026-12-09_reel_minha-historia_TESTE-v11.mp4` (Drive 1CegS8lqf96upxZe1jkSY6cBH0nIjs8ox).
Todo Reel novo começa daqui. Se algo mudar, atualize este arquivo e o caderno `aprendizados.md`.

## 1. Estrutura
- **Gancho de ~3 s antes da história.** É o resultado dito por ele em plano fechado, com o destaque gigante (ex.: FATURAMENTO atrás, 3X na frente, "DE 2 PARA 6 BARBEIROS" embaixo), impacto e whoosh na passagem.
- Fala acelerada 1,1x. Cortar silêncios, gaguejadas e repetições.
- A capa conta a mesma coisa que o gancho (CAPA = GANCHO).

## 2. Legenda (estilo A, confirmado em 09/12)
- De 1 a 3 palavras por vez, em Archivo 800, ~98 px, caixa alta, off-white `#F7F1EC` com contorno preto grosso e sombra.
- **A palavra que está sendo falada fica vermelha** (`#ED2936`). Cada bloco entra com "pop" (escala + sobe).
- Faixa do peito: y 1190 a 1450 em 1080x1920. **Nunca em cima do rosto.**
- **Sem tarja ou caixa vermelha na legenda.** O estilo B do Muse foi reprovado para legenda.
- Uma camada de texto por vez: quando entra um destaque, a legenda some.

## 3. Destaques gigantes (só nas palavras que importam)
- Usar só no que é prova ou virada. No Reel 1 foram: **FATURAMENTO 3X**, **BARBEIROS 2 → 6**, **CULTURA**, **INTELIGÊNCIA ARTIFICIAL (IA)**. Card "HÁ 1 ANO E MEIO" com fundo desfocado.
- Formato que funcionou:
  - **número ou sigla NA FRENTE**, em bloco vermelho grande (~300 px), na altura do peito, com rótulo pequeno em bloco preto embaixo (ex.: "MAIOR", "INTELIGÊNCIA ARTIFICIAL");
  - **palavra gigante ATRÁS dele** (Anton, branca, ~190 a 260 px), no alto da tela, com o corpo dele recortado na frente (MediaPipe). **Desde 10/12: topo das letras em y 270 ou mais** (no Reel 1 ficou em y 30 e o app cobriu). Se a cabeça estiver alta demais nesse momento, abrir o plano ou trocar a palavra atrás pelo rótulo preto embaixo do número.
  - Barras vermelhas finas nas laterais durante o destaque.
- Palavra atrás: **uma linha só.** A segunda linha some atrás da cabeça (aconteceu com "ARTIFICIAL"). Número grande atrás da cabeça também some (v7): número vai sempre na frente.
- Só a palavra atrás, sem bloco na frente, funciona quando a palavra é curta e larga (CULTURA).

## 4. Câmera e transições (aprovadas)
- Rosto sempre centralizado (UltraFace), com o centro do rosto por volta de y 600.
- Plano aberto 1,1x e fechado ~1,36x (máximo em gravação 1080p), aproximação lenta e punch nas ênfases.
- Whip com desfoque e whoosh nas viradas da história; nos outros cortes, troca seca de plano.

## 5. Cor (o que deu mais trabalho; ver `aprendizados.md`)
- O Henrique quer **o mesmo filtro do começo ao fim**: a mesma pele, a mesma camiseta preta e o mesmo contraste.
- Referência de cor: o trecho "QUE SABE O" (~22,5 s) do Reel 1. Pele do rosto ~RGB 171/123/102 (luma ~135); camiseta ~RGB 9/17/23 (preto com leve tom frio); contraste forte e pretos fundos.
- Método (scripts em `v10/`):
  1. `mede2.py`: mede, em cada quadro, o miolo da pele do rosto e da camiseta (máscara MediaPipe erodida, que não muda com o zoom).
  2. `lut10b.py`: uma curva suave por **tomada original** (preto → camiseta → pele → branco) até a referência. Onde a luz muda de verdade dentro da tomada (ele levanta), o ajuste é feito quadro a quadro.
  3. `fundo.py` + `comp11.py`: nas tomadas que precisaram clarear muito, escurecer o fundo ~20% e a pessoa ~5% (máscara suavizada, sem halo). Ele prefere "ir alternando o filtro" com ajuste leve, não igualar 100%.
  4. Conferir medindo o vídeo final: rosto de todas as tomadas na mesma faixa (v10/v11: 132 a 134).

## 6. Som
- Música Mixkit pra cima desde o 1º segundo, ~10 dB abaixo da voz. Whoosh e impacto sincronizados com os destaques. Mix final em -14 LUFS.
- **Aprovado com elogio (11/12/2026, Reel "Assinatura escraviza?")**: o Henrique gostou da edição, da trilha de fundo e das legendas. Referência de padrão: cortes rápidos de bastidor, blocos curtos em caixa vermelha Anton centralizados (um por vez), trilha Mixkit abaixando quando ele fala, whoosh/impacto em cada bloco. Projeto em `editados/2026-12-11_reel_assinatura-escraviza.mp4`.

## 6b. Zona segura do Instagram (regra do Henrique, 10/12/2026)
- Todo texto inteiro na área que o usuário vê: **x 90 a 900, y 260 a 1450** (detalhes e medidas em `ferramentas/editor-reels/zona-segura/LEIA.md`).
- O topo (y 0 a 250) é do relógio e do "Reels / Amigos"; embaixo (y 1480+) ficam nome e legenda do post; à direita (x 900+, de y 1060 para baixo) ficam os botões.
- **Texto centralizado no meio da tela (x 540)**, pedido do Henrique em 11/12/2026 (Reel "Assinatura escraviza?"): blocos e textos gigantes com no máximo 720 px de largura (x 180 a 900), assim ficam no centro e dentro da zona segura.
- Conferir com `zona-segura/zona.py` (folha de quadros com a área do app em vermelho) antes de mandar para o Henrique.

## 7. Entrega
- Um arquivo único HEVC até 7,3 MB (libx265 2 passadas, 790 kbps, GOP fechado de 60, `-tag:v hvc1`, AAC 128k, faststart).
- Mandar o vídeo + uma folha de quadros (1 por tomada) e pedir aprovação. Na fila, só depois do "aprovado".
