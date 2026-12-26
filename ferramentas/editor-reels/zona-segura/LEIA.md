# Zona segura do Instagram (Reels e Stories)

Medida em 10/12/2026 no print do Henrique (iPhone, Reel "Minha história" publicado): a palavra gigante
"FATURAMENTO" (y 30 a 150) ficou embaixo do relógio e do "Reels / Amigos" do app. E o rótulo
"DE 2 PARA 6 BARBEIROS" encostou nos botões da direita. **Regra do Henrique: nos próximos, todo texto
tem que ficar inteiro na área que o usuário vê.**

Coordenadas no vídeo 1080x1920:

| Área coberta pelo app (Reels) | Onde |
|---|---|
| Topo (relógio, "Reels / Amigos") | y 0 a 250 |
| Embaixo (reposts, nome, legenda do post) | y 1480 a 1920 |
| Botões (curtir, comentar, repost, enviar, salvar) | x 900 a 1080, de y 1060 para baixo |
| Laterais cortadas no iPhone (~44 px) | x 0 a 60 e 1020 a 1080 |

**Texto (Reels):** x 90 a 900 (até 990 só acima de y 1060), y 260 a 1450.
- Legenda: faixa y 1190 a 1450, caixa x 180 a 900 (centralizada, no máximo ~720 px de largura).
- Bloco da frente (número em vermelho + rótulo preto): até 720 px de largura, centro em x 540.
- Palavra gigante atrás: topo das letras em y 270 ou mais, faixa y 270 a 480. Só funciona se a cabeça
  dele estiver abaixo de ~y 430 nesse momento (plano mais aberto, ou gravado com espaço acima da cabeça).
  Se a cabeça estiver alta, **não usar palavra atrás**: a palavra vira o rótulo preto embaixo do número
  (ex.: 3X + FATURAMENTO).

**Stories:** topo y 0 a 250 (barra e nome), embaixo y 1660 a 1920 (caixa de mensagem), laterais 60 px.

**Capa (grade do perfil):** recorte 3:4, faixa y 240 a 1680.

## Conferir antes de entregar
`python3 zona.py VIDEO.mp4 0.5 1.4 3.0 ... saida.jpg` gera a folha de quadros com a área do app
marcada em vermelho. Nenhuma letra pode cair no vermelho. Camadas prontas: `zona_reels.png` e `zona_story.png`.
