# Editor de Reels: ferramentas e ordem de uso

Estado em 09/12/2026 (Reel 1 v11 aprovado e postado). Os scripts têm caminhos fixos do scratchpad da sessão do Reel 1 (`/tmp/claude-0/s/.../scratchpad/vN`): num Reel novo, copie o script para o scratchpad do Reel e troque os caminhos e os tempos.

## Documentos
- `perfis/henrique/estilo-aprovado.md`: **o estilo aprovado** (ponto de partida de todo Reel).
- `aprendizados.md`: o caderno do que o Henrique pediu e o que deu certo ou errado.
- `como-gravar.md`: checklist de gravação para o Henrique.
- `montagem.md`: decisões do fluxo /fluxo-de-edicao (skills por etapa ainda a escrever).
- `perfis/henrique/estilo-b-caixa-vermelha.md`: estilo do Muse, **reprovado para legenda** (fica como referência).

## Ordem do processo (como foi feito no Reel 1)
1. **Cortes e câmera** (`v4/`): `cortar4.py`/`cortar5.py` (tomadas, HDR → SDR, rosto centralizado com UltraFace `facedet.py`, zoom perto/longe), `montar5.sh` (junta e acelera 1,1x), `final5.fg` (punch, whip e desfoque). Conferir o centro do rosto com `verif.py`.
2. **Som** (`v4/sfx4.py` + música Mixkit): voz limpa, música ~10 dB abaixo, whoosh e impacto, -14 LUFS.
3. **Texto** (`v8/`): `legenda8.json` (palavras com tempo, janelas de destaque e card) → `overlay8.js` (Playwright; `front` = legenda estilo A + blocos vermelhos, `back` = palavra gigante atrás) → `analisa8.py` (máscaras da pessoa nas janelas do texto atrás).
4. **Cor** (`v10/`): `mede2.py` (miolo do rosto e da camiseta por quadro) → `lut10b.py` (curva por tomada até a referência) → `fundo.py` (brilho do fundo por tomada) → `comp11.py` (aplica a cor, escurece o fundo das tomadas claras, compõe o texto atrás e o da frente e gera o master). Conferência: `mede2.py` no vídeo final + `analisa.py`.
5. **Entrega**: `v4/enc_hevc_post.sh` (HEVC 2 passadas, 790 kbps, ≤7,3 MB) + folha de quadros (1 por tomada) → aprovação → Drive (pasta "_partes de vídeo (robô, não mexer)") → link → fila.

Versões antigas (histórico, não usar como base): `estilo-b/` (caixa vermelha), `texto-atras/` (v7), `v9/` (histograma por trecho: reprovado).

## Modelos e fontes
- `modelos/selfie_multiclass_256x256.tflite` (MediaPipe: 0 fundo, 1 cabelo, 2 pele do corpo, 3 pele do rosto, 4 roupa, 5 outros). Fonte oficial: storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite
- `modelos/ultraface-rfb-320_raspberry_onnx_original.onnx` (rosto, onnxruntime).
- `fontes/fonts-embedded.css` (Archivo + Geist) e `fontes/anton-embedded.css` (Anton), embutidas para o Playwright.
- Instalação (pedir permissão ao Henrique): `pip install mediapipe==1.3.0 faster-whisper onnxruntime opencv-python-headless --break-system-packages`; `apt install libegl1 libgles2`.
