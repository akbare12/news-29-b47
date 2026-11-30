# Sunday 29 November 2026 — The World in One Day

[![make.fun bounty](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/akbare12/news-29-b47/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/akbare12/news-29-b47/reward.svg)](https://make.fun/bounty/news-image-20261129)

A Python program that sums up Sunday 29 November 2026's world news in one
1024x1024 front page: 43 stories across 12 regions, 13 drawn scenes, a map of
where it happened, a UTC timeline and a date check. The angle is an **equal
grid with no hero**: all 13 cards are exactly the same size in a 4x4 grid,
the 16th cell is a KPI mini-box, and Spain leads from card 1 (top left) with
a small LEAD marker next to its OFFICIAL badge. The page is framed in dark
navy with a light interior,
so its global light-dark pattern stands apart from pale front pages.

## What it shows

- **Lead:** Spain's right wins 186 of 350 seats; Sánchez concedes — with the
  seat semicircle (PP 132 + UPN 2, Vox 52, Others 48, PSOE 116) and turnout
  over 79%, the highest since 1982.
- **Cards 2–13:** Hormuz tankers (CLAIM), Zelensky's ceasefire offer, the
  Shenzhou-23 landing, the Swiss arms referendum, the Gaza stabilisation
  force pilot, the Balochistan miners, the Sudan drone strikes, the Crete
  arrivals, the Bangladesh lockdown clashes, Italy's Davis Cup win, the
  Ecuador vote and the Cygnus XL launch — each with its own drawn scene,
  a status badge (OFFICIAL / CONFIRMED / REPORTED / CLAIM) and its sources.
- **Also:** 30 more stories in two columns, each with its source.
- **Map:** where it happened, pins numbered to match the 13 cards — placed
  below the ALSO list, so the page reads grid, then briefs, then map.
- **KPI cell:** 186 seats, 3 tankers, 1,246 drones claimed, 2,027 arrivals,
  54.3% Swiss yes, 6,000 Ebola deaths.
- **Date check:** what is not Sunday's news (Sat 28) and what had not happened
  yet (Mon 30: Duterte ICC trial opens).

## Run

```sh
python3 draw.py
```

This renders `entry.png` (1024x1024, under 1 MiB, deterministic: two runs
write identical bytes). The entrypoint copies it to the output directory:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` uses only the Python standard library, so it runs in the grader's
stdlib-only sandbox with no network.

## Checks

- `draw.py` run twice writes byte-identical `entry.png`.
- `main.py` was verified in a venv without Pillow, from a different working
  directory, against a read-only copy of the repository: both runs wrote the
  same bytes as the repository's `entry.png`.
- Every story is dated Sunday 29 November 2026 (UTC); one-sided claims are
  marked CLAIM, and the date check keeps out 28 November stories and the
  30 November Duterte trial.

## Files

- `draw.py` — draws the whole front page with Pillow at build time.
- `main.py` — stdlib-only entrypoint: copies `entry.png` to the output dir.
- `entry.png` — the rendered front page.
