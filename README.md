# The World — Friday, 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/muhamadfajar160299-ctrl/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/muhamadfajar160299-ctrl/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A make.fun entry for
[news-image-20261204](https://make.fun/bounty/news-image-20261204):
one image that sums up the world's news of Friday 4 December 2026.

## The image

A one-page newspaper front page for the day:

- **Masthead** — "THE WORLD", Friday, 4 December 2026, 30 stories from 6 continents.
- **Six lead stories, each illustrated** — Kyiv's day of mourning after
  the 2–3 December strikes (CONFIRMED); the Papua unrest toll rising to
  62 (REPORTED); Iran's Revolutionary Guards claiming three tankers hit
  mines in the Strait of Hormuz (CLAIM, unconfirmed — no ship was named
  and Reuters could not verify it); 23 dead as a migrant boat sinks off
  Tunisia (CONFIRMED); India's surprise 50bp rate cut to 6.00%
  (OFFICIAL); Sydney sweltering at 41.7°C (CONFIRMED). Every lead card
  carries its verification badge and a why-it-matters line.
- **The day in numbers** — 62 killed in Papua, 23 drowned off Tunisia,
  India's repo rate at 6.00%, −6,000 US payrolls against 90,000
  expected, 41.7°C in Sydney.
- **Where it happened** — a world locator map with filled continents
  and the six lead-story places marked, plus a HOW SURE legend explaining
  the badges.
- **The index** — 24 more stories grouped by region: Europe, Middle
  East, Asia–Pacific, Americas, Africa, Markets & Sport. Every story was
  verified against reporting first published on 4 December 2026 (or
  dated as shown in the image); claims are attributed, never presented
  as confirmed fact. A DATE CHECK footer lists what was left out because
  it was not 4 December.

## How it is built

`generate.py` renders `entry.png` (1024×1024, PIL, no network, no clock —
fully deterministic). `main.ts` copies the shipped `entry.png` to the
output file, byte for byte.

```sh
python3 generate.py        # re-render entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # write out/entry.png
```

## License

MIT — see [LICENSE](LICENSE).
