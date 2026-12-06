# Saturday 5 December 2026 — The World in One Day

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/nomnom11/makefun-news-image-20261205-v2/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/nomnom11/makefun-news-image-20261205-v2/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

make.fun bounty entry: **news-image-20261205** — "Sum up 5 December's world
news in one image". This is the v2 resubmit: a new entry built from the
actual results of Saturday 5 December 2026. Bounty page: https://make.fun/bounty/news-image-20261205

## The image

- Masthead: **SATURDAY 5 DECEMBER 2026**
- Lead: the Fort Hood execution **as it happened** — Nidal Hasan executed by
  firing squad, pronounced dead 1:17 PM CT (first U.S. military execution
  in 65 years, first by firing squad since 1945).
- Second strip: Russia strikes the Kaniv dam on the Dnipro — at least
  12 killed.
- Grid: **36 more stories** (13 SAT / 15 FRI / 8 THU), each panel labelled
  with the day its event happened or was first reported, so the date audit
  is visible in the image itself. Total: **38 audited, date-checked stories**.
- The RBI rate decision is labelled **FRI** (announced Friday 4 December),
  correcting the v1 panel that carried it as a Saturday story.

## Files

- `entry.png` — the rendered image (1024×1024, indexed palette PNG).
- `gen_image.py` — draws the image from scratch with Pillow primitives
  (no photos, no third-party artwork). Run it to regenerate `entry.png`.
- `main.py` — sandbox entrypoint: copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (stdlib only, no network, deterministic).

## Reproduce

```sh
python3 gen_image.py        # regenerates entry.png (byte-identical)
python3 -P -s main.py       # writes $MAKEFUN_OUTPUT_DIR/entry.png
```

## License

MIT — see `LICENSE`.
