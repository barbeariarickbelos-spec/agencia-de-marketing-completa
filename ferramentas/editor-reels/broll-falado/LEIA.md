# Reel falado sobre cenas do time (b-roll) — modelo do "Gestão, cultura e padrão" v3 (19/12/2026)
Voz do Henrique de gravações antigas + cenas novas do salão, uma cena que PROVA cada frase.
Ordem: `python3 edit.py` (vídeo + textos + transições + borrão de preços) → `python3 audio.py` (voz + música + whoosh, -14 LUFS; a música e o BEAT mudam a cada Reel, ver ../trilhas-usadas.md)
→ HEVC 2 passadas ~1950k + AAC 160k (até 7,3 MB) → `python3 fundos_capa.py` + `node capas.js` (3 capas).
- Cortes na batida da música (BEAT em quadros: 90 BPM = 20, 120 BPM = 15). Medir com scratchpad/r12/batida.py e achar a entrada do bumbo.
- `cartao.py`: rastreia (CSRT do OpenCV) e borra o cartão de preços do Clube no espelho e a tabela "Serviços & valores"
  da parede (só o fundo; a pessoa fica nítida com a máscara do RobustVideoMatting). Caixa inicial de cada clipe em INI / INI_P.
- Textos (PNG com pop) reaproveitados de scratchpad/r9/ov (textos.js do r9).
