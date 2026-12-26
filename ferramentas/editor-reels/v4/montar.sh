#!/bin/bash
# Junta o gancho + 18 trechos, acelera 1,1x, aplica punch/tremida, texto e áudio final.
set -e
cd /tmp/claude-0/s/335895220426/scratchpad/v4
: > vlist.txt; for n in H 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18; do echo "file '$PWD/$n.mp4'" >> vlist.txt; done
ffmpeg -nostdin -v error -y -f concat -safe 0 -i vlist.txt -c copy corte.mp4
ffmpeg -nostdin -v error -y -i corte.mp4 -vf "setpts=PTS/1.1,fps=30" -an -c:v libx264 -preset fast -crf 14 rapido.mp4
ffprobe -v error -show_entries stream=nb_frames,duration -of csv=p=0 rapido.mp4
ffmpeg -nostdin -v error -y -i rapido.mp4 -framerate 30 -i ovf/o%04d.png -i mix_final.wav -filter_complex_script final4.fg -map "[v]" -map "[a]" -t 62.366667 \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart reel1_v4_master.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 reel1_v4_master.mp4
