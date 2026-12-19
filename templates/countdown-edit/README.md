# Countdown long-form edit (approved 19 Dec 2026, Ep 2 sample v3)

The approved house look for the "Countdown" YouTube episodes (Vivek, landscape 1920x1080, 25 fps).

## Sync
- Camera (Sony XAVC) + separate mic recording. Find the offset by cross-correlating the
  camera's scratch audio with the mic (300-3000 Hz envelope, 8 kHz). Ep 2: mic trimmed 30.075 s.
- Re-check after the edit at start / middle / end; keep it under 20 ms.

## Picture
- Per cut (edl.json: raw_in, raw_out, final_in), alternate two framings so jump cuts read as camera changes:
  - base: zoom 1.3, centre x 2080, centre y 480+1662/2
  - punch: zoom 1.72, centre y 572+1271/2
  - cuts longer than 5 s get a slow 5% push-in
- Grade (matches Ep 1, youtu.be/fxg2lKAMKmk): see grade.txt (applied after zoompan).

## Graphics
- g/ov.html, rendered to a transparent PNG sequence with ovr.mjs, then overlaid with ffmpeg.
- Fonts: Bebas Neue (big words), Oswald, Playfair Display italic (sub lines), Poppins (pills, lower thirds).
- White logo bottom right, 190 px. Never put text on the presenter's face. No em dashes.

## Sound
- Voice: highpass 80, afftdn nr=10 nf=-50, compressor -24 dB 3:1, 12/15 ms fades at every cut, loudnorm -14.
- Music: lofi bed from mix_sfx.py at env 0.2 (about -25 LUFS), lifted to 0.27 into a title card.
  Owner wants it CLEARLY audible.
- Ducking: sidechaincompress threshold 0.05 ratio 2 attack 25 release 400, then amix + loudnorm I=-14 TP=-1.
- Whoosh on card entries, pop on pills.

## Approval rule
Always send a short sample of the opening first; edit the full episode only after the owner says yes.
