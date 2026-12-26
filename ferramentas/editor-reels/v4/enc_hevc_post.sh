#!/bin/bash
# Reserva HEVC do Reel 1 v5: $1 = nome, $2 = kbps de vídeo
set -e
IN=../reel1_v5_master.mp4
N=$1; VB=$2
P="keyint=60:min-keyint=60:open-gop=0:no-scenecut=1"
ffmpeg -y -hide_banner -loglevel error -i $IN -c:v libx265 -preset medium -b:v ${VB}k -x265-params "$P:pass=1:stats=$N.log" -pix_fmt yuv420p -an -f mp4 /dev/null
ffmpeg -y -hide_banner -loglevel error -i $IN -c:v libx265 -preset medium -b:v ${VB}k -x265-params "$P:pass=2:stats=$N.log" -pix_fmt yuv420p -tag:v hvc1 -c:a aac -b:a 128k -ar 48000 -movflags +faststart $N.mp4
ls -l $N.mp4
