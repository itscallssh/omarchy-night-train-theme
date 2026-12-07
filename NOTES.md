# Night Train build notes (2026-12-07)
Same brief as Keeper (single solid border Lamp Brass #f0c27b, very high quality, warm cinematic, no Persian motifs).
- src/t1..t8 generate_image (1376x768). sr.py (EDSR, ~7 min each, 2 per bg job) -> sr-*.png; prep.py -> base5k-/base4k-*.png; stills.py -> theme/backgrounds/*.jpg
- tm.py scenes (imports tbase.py = Keeper km.py helpers). test.py name t p -> /tmp/kt-*.jpg. vid.py name loop|intro a b -> /tmp/tseg; join.sh name kind plate.
- gen.py writes colors.toml, base24, mapped btop/zellij/vencord, contrast table. card.py palette card + contact sheet.
- Intros: t1, t3, t5. Keep each mp4 < 30 MB (GitHub blob API).

## Built 2026-12-07
All 8 stills (5120x2880), 8 loops (12 s, 3840x2160, all < 28 MB; dining and snow re-encoded crf19 maxrate 17M), 3 intros (1-platform, 3-viaduct, 5-snow-halt). Palette shifted to bg #10132a, accent #f3c97a to stay clear of Konbini (#121B26/#F0B87E). preview.png = compartment still placeholder. night-train-reel.mp4 (39 s, 14.7 MB) sent to user. NOT pushed, no repo yet (needs user's approval). Viaduct intro is subtle (mostly a brightness lift).
- 2026-12-07 16:23: published https://github.com/itscallssh/omarchy-night-train-theme main 5d37735
