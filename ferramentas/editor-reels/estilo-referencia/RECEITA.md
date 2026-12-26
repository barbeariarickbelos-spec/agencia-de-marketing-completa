# Receita "edição da referência" (Reel que o Henrique mandou em 25/12/2026)

Referência: Reel de 42 s de um perfil de marketing (24/12/2026). Formato: meme "Eu: Claude, faz um vídeo aí pra mim / Claude: Ok, não fale mais nada", celular filmando a tela do notebook, que mostra um vídeo de 37 s feito com IA para um clube de academia (apresentadora falando para a câmera). CTA da legenda: "Comenta GUIA que te mando no direct".
Copiar só a FORMA. Nada do conteúdo, da marca nem das cores deles.

## O que deixa a edição "top"
1. **Palavra gigante ATRÁS da pessoa**: letra condensada enorme em vermelho, a cabeça tapa a parte de baixo das letras (profundidade). Funciona porque a pessoa tem espaço acima da cabeça.
2. **Legenda cinética em frase, não palavra solta**: 1 frase pequena (fonte pesada, ~60 px) + 1 palavra grande (~150 px, girada -3 a -5°), empilhadas no peito. Cada pedaço entra com "pop" (escala 0,55 → 1,08 → 1,0 em 7 quadros) na hora em que é falado. Quase nunca é a frase inteira na tela.
3. **Palavra-chave muda de cor** (lá: vermelho e azul-claro; aqui: vermelho e off-white).
4. **Texto em arco** (frase curva por cima da palavra grande) e caixa colorida com a palavra dentro ("VAGAS").
5. **Cartões com pop** (telas do app em grade, foto em moldura arredondada) entrando um por vez.
6. **Chicote (whip pan)** entre as cenas: a imagem sai acelerando para um lado com borrão e entra freando do outro, com whoosh.
7. **Logo no fim com glitch**: faixas deslocadas + separação de cor por ~0,5 s e depois o logo parado com brilho atrás.
8. Ritmo: troca de texto a cada 0,5 a 1,5 s, sempre colada na fala. Fundo escuro e com movimento.

## Como fazemos aqui (teste de 25/12: editados/TESTE_2026-12-25_edicao-referencia_barbeiro-bom.mp4)
Scripts nesta pasta, na ordem:
1. `mask.py`: recorte da pessoa (MediaPipe selfie multiclass) quadro a quadro + medida da cabeça.
2. `elementos.js`: cada texto vira um PNG transparente (Archivo 800/900, Anton condensado escalado 1,75x na vertical para a palavra gigante, arco em SVG textPath).
3. `audio_t.py`: voz + trilha com ducking + whoosh nos chicotes + impacto no logo, -14 LUFS.
4. `comp_t.py`: monta tudo: fundo 16% mais escuro → palavra gigante → pessoa recortada por cima → textos da frente → chicote → logo com glitch. Exporta HEVC.
- Cabeça alta no quadro (gravação sem espaço em cima): no gancho, o plano desce 300 px (topo preenchido com desfoque escuro) e "sobe a câmera" até 1,3 s. A palavra gigante sai junto com o movimento. Na gravação, deixar um palmo acima da cabeça resolve sem truque.
- Regras da casa mantidas: nada no rosto (textos da frente de y 1000 a 1450), largura até 720 px centrada em x 540, palavra atrás com topo em y 270+, uma frase por vez.

## O que NÃO copiar
- Fundo animado/3D atrás da pessoa (o Henrique não gostou do teste de 17/12).
- Cores azul-claro e o "look" de outra marca.
- Apresentadora gerada por IA: aqui é sempre o Henrique e o time real.
