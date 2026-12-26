# Agência de marketing completa

Agência de marketing feita com o Claude Code para o Instagram de um dono de barbearia: planejamento, roteiro, edição de Reels, artes de carrossel, publicação por robô (n8n) e análise.

## O que tem aqui

| Pasta | O que é |
|---|---|
| `ferramentas/editor-reels/` | Scripts de edição de Reels (Python + ffmpeg + Playwright + MediaPipe): cortes com o rosto centralizado, legenda palavra por palavra, texto atrás da pessoa, cor igual entre as tomadas, zona segura do Instagram, motor de Reels de dicas e a receita do estilo de referência. Comece pelo `LEIA-ME.md`. |
| `ferramentas/trilha.py` | Trilha original gerada com numpy (sem direitos de terceiros). |
| `.claude/skills/fluxo-de-edicao/` | Skill "fluxo-de-edicao" (Lucas Leite, licença MIT). |

## O que fica fora do Git

Vídeos brutos e editados, fotos e modelos baixados (veja o `.gitignore`). Eles são pesados e têm rosto de cliente, quadro de preços e fotos do time. A cópia fica no Google Drive.
