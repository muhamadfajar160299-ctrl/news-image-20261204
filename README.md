# The World — Friday, 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/muhamadfajar160299-ctrl/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/muhamadfajar160299-ctrl/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A make.fun entry for
[news-image-20261204](https://make.fun/bounty/news-image-20261204):
one image that sums up the world's news of Friday 4 December 2026.

## The image

A one-page newspaper front page for the day:

- **Masthead** — "THE WORLD", Friday, 4 December 2026, 33 stories from 6 continents.
- **Three lead stories** — Kyiv's day of mourning after the 2–3 December
  strikes; Iran's Revolutionary Guards claiming a tanker hit a mine in the
  Strait of Hormuz (labelled CLAIM, unconfirmed — no ship was named and the
  US denies any strike); Kim Jong Un returning to Pyongyang after his first
  state visit to China.
- **The day in numbers** — 13 killed in Kyiv, 150+ commercial vessels
  attacked in the Middle East in 2026, India's repo rate at 6.00%, ~90K US
  payrolls expected, 5 IRGC mine-strike claims in a week.
- **Where it happened** — a dotted world locator map with the lead-story
  places marked.
- **The index** — 30 more stories grouped by region: Europe, Middle East,
  Asia–Pacific, Americas, Africa, Markets & Sport. Every story was verified
  against reporting first published on 4 December 2026 (or dated as shown
  in the image); claims are attributed, never presented as confirmed fact.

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
