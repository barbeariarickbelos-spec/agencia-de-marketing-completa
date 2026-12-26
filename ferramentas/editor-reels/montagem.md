# Montagem do fluxo de edição (skill /fluxo-de-edicao)

Fase atual: 2 (entrevista, decisões já sabidas pré-preenchidas) · Atualizado em 09/12/2026

Skill instalada em `agencia/.claude/skills/fluxo-de-edicao` (cópia em `~/.claude/skills/fluxo-de-edicao`). Origem: pacote "fluxo-de-edicao-main" (Lucas Leite, licença MIT) enviado pelo Henrique em 09/12/2026.

## Ambiente (fase 1)
- Sistema: Linux na nuvem (sessão do Claude Code), 4 CPUs, 15 GB de RAM, **sem GPU**.
- Python 3.13 · FFmpeg 6.1 · Node.js 22 · npm 10 · Git 2.43 · Chromium + Playwright · faster-whisper 1.2.1 · onnxruntime + UltraFace (rosto).
- Falta (instalar só se o fluxo usar): OpenCV (análise de referências), HyperFrames (via npx, se for o motor das animações).
- **Premiere não roda aqui** (programa pago de Windows/Mac; a sessão é Linux na nuvem) e não é necessário: caminho "vídeo pronto".
- Brutos do Henrique: iPhone, HEVC, 1920x1080 (vertical por rotação), **30 fps exatos**, **HDR HLG** (converter cor; pedir HDR desligado).

## Decisões (confirmadas pelo Henrique em 09/12/2026)
- Revisão: **vídeo pronto** (caminho C). O Henrique assiste no celular e pede ajuste pelo chat, citando o segundo.
- Tipo e formato: Reels falado para a câmera, 9:16, 1080x1920, 30 fps, 30 a 90 s. Também Reels sem fala (clipe em loop + lista na legenda).
- Pastas: Drive `1-Brutos` → local `agencia/brutos/<reel>/`; trabalho do Claude em `scratchpad/<reel>/`; entrega em `agencia/editados/` + Drive `2-Editados`. Ferramentas: `agencia/ferramentas/editor-reels/`.
- Transcrição: faster-whisper local (CPU), modelo small, pt, tempo por palavra, mantendo hesitações. Conferir trechos com som e sem palavra.
- Notas faladas: "nota de edição ... fim da nota".
- Animação: sim, camada de texto feita em HTML no navegador (Playwright), quadro a quadro, transparente: legenda palavra por palavra + destaques gigantes. Motor HyperFrames só se o teste mostrar ganho. Densidade: forte no gancho (3 s), ênfases no corpo.
- Câmera: rosto sempre centralizado (UltraFace), aberto 1,1x / fechado ~1,36x (máx. por ser 1080p), aproximação lenta, punch nas ênfases, whip com desfoque nas viradas.
- Som: música Mixkit pra cima (~10 dB abaixo da voz) + whoosh/impacto sincronizados. Biblioteca de sons: montar (hoje é sintetizada em sfx.py).
- Entrega: 1 arquivo HEVC até 7,3 MB (script `v4/enc_hevc_post.sh`) + capa = gancho.
- Revisões: o Henrique revê o vídeo inteiro no fim; o plano (cortes + destaques) pode ser aprovado pelo chat antes de renderizar.
- Nomes: prefixo `reels-`; skill mestra `/editar`.

## Perfil
- `henrique`: a criar em `ferramentas/editor-reels/perfis/henrique/` (identidade: preto, vermelho, off-white, Archivo + Geist; regras da seção 5 do CLAUDE.md). Falta: 5 a 10 Reels de referência que o Henrique gosta (fase 3).

## Fluxo proposto (fase 4, adaptado para Reels; aguardando aprovação)
1. reels-preparar: baixa os brutos, inventário, cor HDR, transcrição por palavra, notas faladas.
2. reels-cortes: escolhe as tomadas, corta erros e pausas, monta o gancho de 3 s.
3. reels-texto: plano e render da camada de texto (legenda palavra por palavra + destaques).
4. reels-camera: zoom perto/longe, rosto centralizado, punch e transições.
5. reels-som: música + efeitos sonoros alinhados.
6. reels-entrega: render final, arquivo único HEVC ≤7,3 MB, capa, envio para aprovação e fila do robô.
+ skill mestra `/editar` + regras comuns + caderno de aprendizados.

## Skills escritas
- [ ] regras comuns
- [ ] /editar
- [ ] etapas

## Próximo passo
Henrique confirmar os [?] e mandar as referências. Teste (fase 6): o Reel 4 "Seu melhor barbeiro vai embora", gravado em 09/12.

## Atualização 09/12/2026
- Henrique confirmou: vídeo pronto, notas faladas ("nota de edição ... fim da nota"), referências mandadas como já vem fazendo (pelo chat/Muse).
- Estilo B do Muse salvo em perfis/henrique/estilo-b-caixa-vermelha.md. Teste: Reel 4 em duas versões curtas (A atual x B caixa vermelha) para ele escolher.

## Atualização 09/12/2026 (noite): teste no Reel 1 concluído
- Testadas as versões v6 (estilo B), v7 (texto atrás), v8 (estilo A + destaques na frente e atrás), v9 (cor por histograma: reprovada), v10 (cor por tomada) e **v11 (aprovada e postada às 21h)**.
- Perfil criado: `perfis/henrique/estilo-aprovado.md`. Checklist de gravação: `como-gravar.md`. Ordem dos scripts: `LEIA-ME.md`.
- Próximo: escrever as skills por etapa (regras comuns, /editar, reels-preparar ... reels-entrega) a partir do `LEIA-ME.md` e do perfil, e usar no Reel 4 "Seu melhor barbeiro vai embora".
