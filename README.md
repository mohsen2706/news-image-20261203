# One Day in the News — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/mohsen2706/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/mohsen2706/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Built for the [news-image-20261203 bounty on make.fun](https://make.fun/bounty/news-image-20261203).

A make.fun entry for the `news-image-20261203` competition: a program that
writes one image summing up the world's news of Thursday 3 December 2026 to
`/output/entry.png`.

## The image

A 1024×1024 newspaper-style front page, drawn with Pillow by
`generate_image.py` (run offline while building the entry — the program that
runs in the grader has no network, so the picture is baked into the repo and
`main.py` copies it to the output).

The header names the day in full — **THURSDAY, 3 DECEMBER 2026** — and five
story cards cover the day's most consequential news across regions and
fields, each with a flat pictogram, a short headline and a one-line summary:

1. **UKRAINE — Missile hits Kyiv shopping centre.** A Russian missile hits
   the Obolon mall, killing at least 4 and wounding 26.
2. **MIDDLE EAST — Tanker hits mine in Strait of Hormuz.** An oil tanker
   explodes and catches fire after hitting a sea mine while leaving the
   strait.
3. **UNITED STATES — Nvidia chief grilled by US Senate.** Jensen Huang
   tells senators he believes Nvidia AI chips are being smuggled, and
   apologises for his affairs.
4. **MARKETS — Bitcoin falls to a two-year low.** Bitcoin drops about 14%
   in a day to near $52,000 after a US warning to move to post-quantum
   encryption.
5. **NEPAL — 3,915 flood missing declared dead.** Nepal declares dead the
   3,915 people missing since August's floods.

Sources: Reuters, AP, AFP, CNBC — reports published 3 December 2026. Every
story was checked against at least two independent reports; nothing in the
image is speculation presented as fact.

## Files

- `main.py` — the entry program (Python 3.13, standard library only). Copies
  `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (`/output` by default) and
  reports on stderr any gate limit the picture is past.
- `entry.png` — the front page itself (1024×1024, ~124 KB, within the
  1 MiB / 1024×1024 gate).
- `generate_image.py` — the offline generator that drew `entry.png` with
  Pillow. Re-running it reproduces the image byte for byte.
- `LICENSE` — MIT.

## Run it locally

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# regenerates the picture from scratch:
python3 generate_image.py entry.png
```

## Gate limits (checked by `main.py` on every run)

PNG or JPEG, at most 1,048,576 bytes, at most 1024×1024 pixels, whole file.
