#!/usr/bin/env bash
# Mix voice-over + music + SFX -> mix.wav (48 kHz stereo, -14 LUFS, -1.5 dBTP)
# usage: mix.sh <voiceover.mp3> <music.wav> <sfx.wav> <out.wav>
set -euo pipefail
ffmpeg -v error -y -i "$1" -i "$2" -i "$3" -filter_complex "
[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,adelay=400|400,highpass=f=70,
 acompressor=threshold=-22dB:ratio=2.2:attack=8:release=150:makeup=1.5,apad=whole_dur=42.62,asplit=2[vo][sc];
[1:a]volume=0.30[m];
[m][sc]sidechaincompress=threshold=0.025:ratio=6:attack=35:release=500[md];
[2:a]volume=0.42[fx];
[vo][md][fx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95,
 loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,atrim=0:42.62[out]" -map "[out]" -c:a pcm_s16le -ar 48000 "$4"
