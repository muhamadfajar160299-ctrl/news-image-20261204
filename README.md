# The World — Friday, 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/muhamadfajar160299-ctrl/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/muhamadfajar160299-ctrl/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A make.fun entry for
[news-image-20261204](https://make.fun/bounty/news-image-20261204):
one image that sums up the world's news of Friday 4 December 2026.

## The image

A one-page newspaper front page for the day:

- **Masthead** — "THE WORLD", Friday, 4 December 2026, 32 stories from 6 continents.
- **Thirteen illustrated stories** — three big leads, each with its own
  flat illustration, verification badge and why-it-matters line: Kyiv's
  day of mourning after the 2–3 December strikes (CONFIRMED); the Papua
  unrest toll rising to 62 (REPORTED); 23 dead as a migrant boat sinks
  off Tunisia (CONFIRMED). Ten more illustrated cards: Iran's
  Revolutionary Guards claiming three tankers hit mines in the Strait of
  Hormuz (CLAIM, unconfirmed — no ship was named); India's surprise
  50bp rate cut to 6.00% (OFFICIAL); Sydney sweltering at 41.7°C
  (CONFIRMED); Kim coming home by train (OFFICIAL); US payrolls falling
  6,000 (OFFICIAL); the AI rout with KOSPI down 5.0% (CONFIRMED); the
  Sarov blast killing 5 (REPORTED); Duterte taking the stand
  (CONFIRMED); Italy stopping for 24 hours (CONFIRMED); Yoon's term cut
  to 23 years (OFFICIAL).
- **The day in numbers** — 62 killed in Papua, 23 drowned off Tunisia,
  India's repo rate at 6.00%, −6,000 US payrolls against 90,000
  expected, KOSPI down 5.0% in the AI rout, 41.7°C in Sydney.
- **Timeline (UTC)** — the day's five timed moments, from the 01:04
  Saudi intercept to the 20:05 TSMC announcement.
- **Where it happened** — a world locator map with filled continents
  and the thirteen card places marked, plus a HOW SURE legend explaining
  the badges.
- **The index** — 19 more stories grouped by region: Europe, Middle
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
