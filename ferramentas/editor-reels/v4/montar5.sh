#!/bin/bash
# Reel 1 v5: mesma montagem da v4 (texto e áudio iguais), imagem nítida e master em alta qualidade.
set -e
cd /tmp/claude-0/s/335895220426/scratchpad/v5
: > vlist.txt; for n in H 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18; do echo "file '$PWD/$n.mp4'" >> vlist.txt; done
ffmpeg -nostdin -v error -y -f concat -safe 0 -i vlist.txt -c copy corte.mp4
ffmpeg -nostdin -v error -y -i corte.mp4 -vf "setpts=PTS/1.1,fps=30" -an -c:v libx264 -preset fast -crf 12 rapido.mp4
ffprobe -v error -show_entries stream=nb_frames,duration -of csv=p=0 rapido.mp4
ffmpeg -nostdin -v error -y -i rapido.mp4 -framerate 30 -i ../v4/ovf/o%04d.png -i ../v4/mix_final.wav -filter_complex_script final5.fg -map "[v]" -map "[a]" -t 62.366667 \
  -c:v libx264 -preset slow -crf 17 -maxrate 9M -bufsize 18M -profile:v high -g 60 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart reel1_v5_master.mp4
ffprobe -v error -show_entries format=duration,size,bit_rate -of csv=p=0 reel1_v5_master.mp4
