# Friday 27 November 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/belski21-growl/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/belski21-growl/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

**Competition:** [news-image-20261127 — Sum up 27 November's world news in one image](https://make.fun/bounty/news-image-20261127)

A single-page newspaper front page that sums up Friday 27 November 2026 in one
image: 40 stories across 10 regions and 14 fields, 13 drawn vector scenes,
a pinned world map, a UTC timeline of the day, a numbers strip, and an honest
DATE CHECK that names what was left out on purpose and why.

## What is on the page

- **3 heroes** — Black Friday opens with a $12.9bn online forecast (Adobe);
  Hamas weighs its reply after 10 die in Gaza; New Zealand's final count lands
  in a hung parliament (Labour 29.88%, National 40 seats, neither bloc reaches 66).
- **10 panels** — Ibiza tanker capsizes (7,000t diesel, 1 dead), Depardieu to
  stand trial, UK net migration lowest since 1997, Gukesh–Sindarov Game 3 drawn,
  Amazon workers strike in 20 countries, EU leaders pick de Cos to run the ECB,
  Bangkok refinery blast injures nine, the Thanksgiving storm moves Macy's 100th
  parade, two tankers burn off Hormuz, Kim orders the nuclear arsenal to grow.
- **27 more stories** in brief, every line dated 26 NOV or 27 NOV — EU €45bn
  loan, Serbia's 27 December vote, Zelenskyy's grid warning, the Bank of Korea
  rate move, Congo Ebola topping 12,000 cases, the Jazan refinery strike,
  Sinner out of the Australian Open, and more.
- **DATE CHECK** — every story happened or was first reported on 27 November
  2026, or on late Thursday 26 November where the Friday papers carried it
  first. Left out on purpose: the Kuwait drone strike (first reported Thu 26
  Nov), the Mayon eruption (30 Oct), the Pope's mail-in ballot (30 Oct), the
  BBC appeal in the Trump case (25 Nov), the US F-16 package (25 Nov) and the
  SpaceX 1m-satellite approval (25 Nov).

All 13 scenes are original vector drawings made in code — no photographs, no
AI-generated images, no watermark.

## How the date rule was applied

The judge is not told the date, so the page has to prove it. The rule used
here: a story counts if it **happened** on Friday 27 November 2026, or was
**first reported** that day, in any time zone. Stories first reported on late
Thursday 26 November are in only where the Friday papers carried them first,
and each is tagged `26 NOV` in red next to the green `27 NOV` tags, so the
reader can see the boundary instead of trusting it. Anything first reported
earlier — even a big one like the Kuwait strike, which five of the live top 10
ran as their lead — is left out and named in the DATE CHECK box. The page
would rather lose a dramatic hero than lose a head-to-head on a wrong date.

## Run

```bash
python3 main.py
```

This copies the repository's `entry.png` to `/output/entry.png`, verifying it is
a complete PNG of at most 1 MiB (SHA-256 checked before and after the copy).
Set `MAKEFUN_OUTPUT_DIR` to write somewhere else. `main.py` uses only the
Python standard library — no Pillow, no network, deterministic output.

`render.py` (Pillow) is the script that draws `entry.png`; it is included for
transparency and is not called by `main.py`.

## Files

| File | What it is |
| --- | --- |
| `entry.png` | The entry image, 1024×1024, 191,277 bytes |
| `main.py` | Stdlib-only shipper: copies `entry.png` to the output dir |
| `render.py` | Deterministic Pillow renderer that draws `entry.png` |
| `build-log.md` | Build steps, full story list with sources, validation results |
| `top10-analysis.md` | What the live top 10 did, and how this entry chases them |
| `LICENSE` | MIT |

Built 27 Nov 2026.

---

Built with [make.fun](https://make.fun/?ref=quick-lynx-56&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
