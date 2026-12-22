#!/usr/bin/env bash
# The frames of a video for /idleflow:unslopify: one at each scene cut and one at the middle of each
# scene, so a rendered video is audited as a set of pages, each with its scene and its time.
#
#   slop-frames.sh <video> <output folder>
#
# Scene cuts come from ffmpeg's scene detection (SLOP_SCENE_THRESHOLD, 0.3 by default: the share of
# the picture that changes between two frames). Writes <output folder>/scene-<n>-<cut|mid>.png and
# <output folder>/frames.tsv, one line per frame, tab-separated: <scene> <cut|mid> <time in seconds>
# <scene start> <scene end> <file>. Prints the path of frames.tsv.
# Exit 0 with frames, 2 on a usage error or a file that is not a video, 3 when ffmpeg or ffprobe
# is not installed.
set -euo pipefail
export LC_ALL=C

video="${1:-}"; out="${2:-}"
if [ -z "$video" ] || [ -z "$out" ]; then echo "usage: slop-frames.sh <video> <output folder>" >&2; exit 2; fi
[ -f "$video" ] || { echo "slop-frames: no file $video" >&2; exit 2; }
threshold="${SLOP_SCENE_THRESHOLD:-0.3}"
# it goes into a filter expression, so it is a number and nothing else
[[ "$threshold" =~ ^(0(\.[0-9]+)?|1(\.0+)?)$ ]] || { echo "slop-frames: SLOP_SCENE_THRESHOLD is a number from 0 to 1, not '$threshold'" >&2; exit 2; }
for t in ffmpeg ffprobe; do
  command -v "$t" >/dev/null 2>&1 || { echo "slop-frames: $t is not installed; a video is audited from its frames, which it extracts" >&2; exit 3; }
done

# The file is read only from disk, and only as a media container: a playlist or a concat list would
# make ffmpeg open the other files or addresses it names.
SAFE=(-protocol_whitelist file)
fmt="$(ffprobe -v error "${SAFE[@]}" -show_entries format=format_name -of csv=p=0 -- "$video" 2>/dev/null | tr -d '\r"' | head -n 1 || true)"
ok=""
# an empty list would stop bash 3.2 under set -u, so a file ffprobe cannot name ends here
[ -n "$fmt" ] || { echo "slop-frames: $video is not a video container the audit reads (unknown)" >&2; exit 2; }
IFS=',' read -r -a names <<< "$fmt"
for n in "${names[@]}"; do
  case "$n" in mov|mp4|m4a|3gp|3g2|mj2|matroska|webm|mpegts|avi|gif|mpeg|mpegvideo|flv|ogg) ok=1;; esac
done
[ -n "$ok" ] || { echo "slop-frames: $video is not a video container the audit reads (${fmt:-unknown})" >&2; exit 2; }

# the length as decoded: the last frame's time, counted from the first frame as ffmpeg's filters count
# it, plus one frame. Each packet's own time is read (ffprobe, no decoding), since a progress clock reads the end of
# the last frame on some ffmpeg versions and its start on others; a container's duration differs by format.
span="$(ffprobe -v error "${SAFE[@]}" -select_streams v:0 -show_entries packet=pts_time,dts_time -of csv=p=0 -- "$video" 2>/dev/null \
  | tr -d '\r' | awk -F, '{ v = $1; if (v !~ /^-?[0-9.]+$/) v = $2; if (v ~ /^-?[0-9.]+$/) { v += 0; if (n++ == 0 || v < lo) lo = v; if (n == 1 || v > hi) hi = v } } END { if (n) printf "%.6f", hi - lo }' || true)"
rate="$(ffprobe -v error "${SAFE[@]}" -select_streams v:0 -show_entries stream=avg_frame_rate -of csv=p=0 -- "$video" 2>/dev/null | tr -d '\r' | head -n 1 || true)"
dur="$(awk -v s="$span" -v r="$rate" 'BEGIN { if (s !~ /^[0-9.]+$/) exit; f = 0; n = split(r, q, "/"); if (n == 2 && q[2] + 0 > 0 && q[1] + 0 > 0) f = q[2] / q[1]; printf "%.3f", s + f }')"
case "$dur" in ""|*[!0-9.]*) echo "slop-frames: $video has no video stream with a duration" >&2; exit 2;; esac
mkdir -p "$out"

# the times at which a new scene starts, after the first one at 0
cuts="$(ffmpeg -hide_banner -nostdin "${SAFE[@]}" -i "$video" -an -filter:v "select='gt(scene,$threshold)',showinfo" -f null - 2>&1 \
  | tr -d '\r' | sed -n 's/.*pts_time:\([0-9.]*\).*/\1/p' || true)"

# one line per frame to take: scene, kind, time, scene start, scene end
plan="$(printf '0\n%s\n' "$cuts" | awk -v dur="$dur" '
  NF && $1 + 0 < dur + 0 { t[++n] = $1 + 0 }
  END {
    for (i = 1; i <= n; i++) {
      s = t[i]; e = (i < n) ? t[i + 1] : dur + 0
      # a scene too short to show is dropped, unless it is the only one
      if (e - s < 0.05 && n > 1) continue
      k++
      c = s + ((e - s) > 0.2 ? 0.1 : 0)
      printf "%d\tcut\t%.2f\t%.2f\t%.2f\n", k, c, s, e
      printf "%d\tmid\t%.2f\t%.2f\t%.2f\n", k, (s + e) / 2, s, e
    }
  }')"
[ -n "$plan" ] || { echo "slop-frames: no frame could be taken from $video" >&2; exit 2; }

: > "$out/frames.tsv"
# Every frame in one decoding pass: the select filter keeps the first frame at or after each time the
# plan asks for, and showinfo prints the time of each kept frame. Seeking is never used, so the frame
# is the one at its time in any container, including one with no index.
expr="$(cut -f3 <<< "$plan" | sort -un | awk 'NF { printf "%s(gte(t,%s)*(isnan(prev_t)+lt(prev_t,%s)))", (n++ ? "+" : ""), $1, $1 }')"
tmp="$out/.frames"; mkdir -p "$tmp"; rm -f "$tmp"/f-*.png
grab() { ffmpeg -hide_banner -nostdin -loglevel info -y "${SAFE[@]}" -i "$video" -an -vf "select='$expr',showinfo" "$@" "$tmp/f-%04d.png" 2>&1; }
log="$(grab -fps_mode passthrough || true)"
# ffmpeg before 5.1 knows the option as -vsync
case "$log" in *"fps_mode"*"not found"*|*"Unrecognized option 'fps_mode'"*) log="$(grab -vsync passthrough || true)";; esac
kept="$(printf '%s\n' "$log" | tr -d '\r' | grep 'Parsed_showinfo' | sed -n 's/.* n: *\([0-9]*\) .*pts_time:\([0-9.]*\).*/\1 \2/p' || true)"
while IFS=$'\t' read -r scene kind at start end; do
  f="scene-$scene-$kind.png"
  # the first kept frame at or after this time; showinfo numbers kept frames from 0, files from 1
  k="$(awk -v t="$at" '$2 + 0 >= t - 0.0005 { print $1 + 1; exit }' <<< "$kept")"
  src="$tmp/$(printf 'f-%04d.png' "${k:-0}")"
  if [ -n "$k" ] && [ -s "$src" ]; then
    cp "$src" "$out/$f"
    printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$scene" "$kind" "$at" "$start" "$end" "$f" >> "$out/frames.tsv"
  else
    echo "slop-frames: no frame at ${at}s (scene $scene, $kind); it is left out" >&2
  fi
done <<< "$plan"
rm -f "$tmp"/f-*.png; rmdir "$tmp" 2>/dev/null || true
[ -s "$out/frames.tsv" ] || { echo "slop-frames: no frame could be taken from $video" >&2; exit 2; }
echo "$out/frames.tsv"
