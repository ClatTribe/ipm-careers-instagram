#!/usr/bin/env bash
# Everything for one day on Instagram, in order:
#   bash tools/day.sh post  2026-11-02 [--no-upload]   feed post at 7:30 PM IST, then its "New post" Story right after
#   bash tools/day.sh story 2026-11-02 [--no-upload]   morning Stories: countdown 8:00 AM (until 14 Nov), then the answer Story if planned
#   bash tools/day.sh reel  2026-11-02 [--no-upload]   Reel at 6:30 PM IST on Instagram and YouTube Shorts (Mon, Wed, Fri; video already in media/reels/)
# Exit codes: 0 done, 3 nothing planned today, 1 failure (read the log).
set -uo pipefail
export NODE_USE_ENV_PROXY=1 NODE_NO_WARNINGS=1
cd "$(dirname "$0")/.."
mkdir -p out
MODE="${1:?usage: tools/day.sh post|story|reel YYYY-MM-DD [--no-upload]}"; DATE="${2:?date}"; UPLOAD=1; [ "${3:-}" = "--no-upload" ] && UPLOAD=0
log() { echo "[$MODE $DATE] $*"; }
sheet() { python3 - "$@" <<'PY'
import sys
from PIL import Image
out, files = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert("RGB") for f in files]
ims = [im.resize((360, int(360 * im.height / im.width))) for im in ims]
h = max(i.height for i in ims); S = Image.new("RGB", (len(ims) * 368 + 8, h + 16), "#999")
for k, im in enumerate(ims): S.paste(im, (8 + k * 368, 8))
S.save(out)
PY
}
if [ "$MODE" = "post" ]; then
  F="posts/$DATE.json"
  [ -f "$F" ] || { log "NO_POST: $F does not exist"; exit 3; }
  node tools/check.mjs "$F" || { log "FAIL: safety check"; exit 1; }
  RM=$(node -e "const c=require('./$F').content||{}; if(c.type==='route-map') console.log(c.data)")
  IMG=$(node -e "const c=require('./$F').content||{}; if(c.type==='image') console.log(c.image)")
  IMGS=$(node -e "const c=require('./$F').content||{}; if(c.type==='images') console.log(c.images.join(' '))")
  if [ -n "$IMGS" ]; then mkdir -p "out/white/$DATE" && rm -f out/white/$DATE/slide-*.png && i=1 && for f in $IMGS; do cp "$f" "out/white/$DATE/slide-$i.png"; i=$((i+1)); done && echo "RENDERED out/white/$DATE ($((i-1)) ready-made slides)" | tee "out/$DATE-render.log"   # ready-made carousel slides
  elif [ -n "$IMG" ]; then mkdir -p "out/white/$DATE" && rm -f out/white/$DATE/slide-*.png && cp "$IMG" "out/white/$DATE/slide-1.png" && echo "RENDERED out/white/$DATE (1 ready-made image)" | tee "out/$DATE-render.log"   # single ready-made image
  elif [ -n "$RM" ]; then node tools/render-route-map.mjs "$RM" "out/white/$DATE" | tee "out/$DATE-render.log"   # route-map carousels
  else node tools/render.mjs --theme=white "$F" | tee "out/$DATE-render.log"; fi
  grep -q WARN "out/$DATE-render.log" && { log "FAIL: text too tall on a slide (see log)"; exit 1; }
  sheet "out/$DATE-post-sheet.png" $(ls out/white/$DATE/slide-*.png | sort -t- -k2 -n) && log "review sheet: out/$DATE-post-sheet.png" || log "WARN: no review sheet (Pillow problem); look at out/white/$DATE/slide-*.png directly"
  node tools/make-stories.mjs "$DATE" >/dev/null
  node tools/render-story.mjs "stories/auto/$DATE-newpost.json"
  [ "$UPLOAD" = "0" ] && { log "rendered only (--no-upload)"; exit 0; }
  node tools/upload-instagram.mjs post "$F" --publish-at "${DATE}T19:30:00+05:30" | tee "out/$DATE-post.log"; [ "${PIPESTATUS[0]}" = "0" ] || exit 1
  node tools/share-links.mjs "$DATE" | tee "out/$DATE-share.txt" || log "WARN: could not make the download links"
  # the owner's evening email (caption + slide links for the YouTube re-upload); never blocks posting
  { echo "IPM Careers daily post"; echo; grep -o "https://www.instagram.com/[^ ]*" "out/$DATE-post.log" | head -1 | sed 's/^/Instagram: /'; echo; cat "out/$DATE-share.txt"; } > "out/$DATE-email.txt"
  node tools/send-email.mjs "IPM Careers daily post: $DATE" "out/$DATE-email.txt" || log "WARN: email not sent"
  node tools/upload-instagram.mjs story "stories/auto/$DATE-newpost.json" --publish-at "${DATE}T19:31:00+05:30" || { log "PARTIAL: post live, Story failed"; exit 1; }
  log "DONE"
elif [ "$MODE" = "reel" ]; then
  F="reels/$DATE.json"
  [ -f "$F" ] || { log "NO_REEL: $F does not exist"; exit 3; }
  node tools/check.mjs "$F" || { log "FAIL: safety check"; exit 1; }
  V=$(node -e "console.log(require('./$F').video)")
  [ -f "$V" ] || { log "FAIL: video $V missing"; exit 1; }
  ffmpeg -hide_banner -loglevel error -y -i "$V" -vf "fps=1/3,scale=240:-1,tile=8x1" -frames:v 1 "out/$DATE-reel-sheet.png" 2>/dev/null && log "review sheet: out/$DATE-reel-sheet.png"
  # optional YouTube cut (e.g. the version with the answer reveal); Instagram always uses $V
  YV=$(node -e "console.log(require('./$F').youtube?.video ?? '')")
  if [ -n "$YV" ]; then
    [ -f "$YV" ] || { log "FAIL: YouTube video $YV missing"; exit 1; }
    ffmpeg -hide_banner -loglevel error -y -i "$YV" -vf "fps=1/3,scale=240:-1,tile=12x1" -frames:v 1 "out/$DATE-reel-yt-sheet.png" 2>/dev/null && log "YouTube cut: $YV (review sheet: out/$DATE-reel-yt-sheet.png)"
  fi
  [ "$UPLOAD" = "0" ] && { node tools/upload-youtube.mjs "$F" --dry-run --publish-at "${DATE}T18:30:00+05:30"; log "checked only (--no-upload)"; exit 0; }
  # YouTube first: it is uploaded now and scheduled by YouTube itself to go public at 18:30.
  # A YouTube problem never blocks Instagram; it is reported at the end. Never upload twice in one run.
  YT=ok
  if [ -z "${IPM_YOUTUBE_REFRESH_TOKEN:-}" ]; then YT=skipped; log "YOUTUBE_SKIPPED: YouTube keys are not set"
  elif [ -f "out/$DATE-youtube.txt" ]; then log "YouTube already uploaded in this run: $(cat "out/$DATE-youtube.txt")"
  else node tools/upload-youtube.mjs "$F" --publish-at "${DATE}T18:30:00+05:30" | tee "out/$DATE-youtube.log"; [ "${PIPESTATUS[0]}" = "0" ] && grep DONE "out/$DATE-youtube.log" > "out/$DATE-youtube.txt" || YT=failed
  fi
  # Instagram automation paused (account warning, 20 Nov): YouTube only; the owner posts on Instagram by hand
  [ -f data/instagram-paused ] && { log "INSTAGRAM_PAUSED: YouTube $YT; Instagram is posted by hand (see data/instagram-paused)"; exit 0; }
  node tools/upload-instagram.mjs reel "$F" --publish-at "${DATE}T18:30:00+05:30" || exit 1
  node tools/share-reel.mjs "$DATE" | tee "out/$DATE-reel-share.txt" || log "WARN: could not make the download link"
  # exit 0 even if YouTube failed: Instagram is live, and a retry would post it twice
  [ "$YT" = "failed" ] && { log "PARTIAL: Instagram live, YouTube failed (see out/$DATE-youtube.log). Do not re-run."; exit 0; }
  log "DONE"
elif [ "$MODE" = "story" ]; then
  # morning Stories: countdown at 08:00 (until 14 Nov) and, when stories/<date>-answer.json exists, an answer Story right after
  out=$(node tools/make-stories.mjs "$DATE")
  CD="stories/auto/$DATE-countdown.json"; ANS="stories/$DATE-answer.json"
  [ -f "$CD" ] || [ -f "$ANS" ] || { log "NO_STORY: nothing planned this morning"; exit 3; }
  for f in "$CD" "$ANS"; do [ -f "$f" ] && { node tools/check.mjs "$f" || exit 1; node tools/render-story.mjs "$f"; }; done
  [ "$UPLOAD" = "0" ] && { log "rendered only (--no-upload)"; exit 0; }
  [ -f "$CD" ] && { node tools/upload-instagram.mjs story "$CD" --publish-at "${DATE}T08:00:00+05:30" || exit 1; }
  [ -f "$ANS" ] && { node tools/upload-instagram.mjs story "$ANS" --publish-at "${DATE}T08:01:00+05:30" || exit 1; }
  log "DONE"
fi
