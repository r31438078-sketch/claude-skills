#!/usr/bin/env bash
# Check a rendered video before calling it done.
# Usage: qa.sh video.mp4 [out-dir]
# Prints stream specs, black or frozen stretches, silences, loudness and true
# peak, and writes contact-sheet.png (12 frames spread over the whole video)
# into out-dir (default: the video's folder) for you to look at.
set -u
v=${1:?usage: qa.sh video [out-dir]}
out=${2:-$(dirname "$v")}
command -v ffprobe >/dev/null || { echo "ffprobe not found: install ffmpeg" >&2; exit 3; }
[ -f "$v" ] || { echo "no such file: $v" >&2; exit 2; }
mkdir -p "$out"
echo "== specs"
ffprobe -v error -show_entries \
  format=duration,bit_rate:stream=codec_type,codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,channels \
  -of compact=p=0 "$v"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v")
audio=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$v" | head -1)
echo "== black or frozen video (nothing listed means none found)"
ffmpeg -hide_banner -nostats -i "$v" -an -vf "blackdetect=d=0.5:pix_th=0.10,freezedetect=n=-60dB:d=2" -f null - 2>&1 |
  grep -oE 'black_start:[0-9.]+ black_end:[0-9.]+|freeze_(start|end): [0-9.]+' || true
if [ -n "$audio" ]; then
  echo "== silences of 1 s or more"
  ffmpeg -hide_banner -nostats -i "$v" -vn -af silencedetect=noise=-50dB:d=1 -f null - 2>&1 |
    grep -oE 'silence_(start|end): [0-9.]+' || true
  echo "== loudness (online video: about -14 LUFS integrated, true peak no higher than -1 dBTP)"
  ffmpeg -hide_banner -nostats -i "$v" -vn -af ebur128=peak=true -f null - 2>&1 |
    sed -n '/Summary:/,$p' | grep -E '^ +(I|LRA|Peak):' || true
else
  echo "== no audio stream"
fi
echo "== contact sheet"
rate=$(awk -v d="$dur" 'BEGIN { if (d < 0.1) d = 0.1; printf "%.6f", 12 / d }')
ffmpeg -hide_banner -loglevel error -y -i "$v" -vf "fps=$rate,scale=480:-2,tile=4x3" -frames:v 1 "$out/contact-sheet.png" &&
  echo "$out/contact-sheet.png"
