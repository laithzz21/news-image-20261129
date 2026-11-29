[![Competition](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![Rank](https://make.fun/badge/news-image-20261129/laithzz21/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard)
[![Reward](https://make.fun/badge/news-image-20261129/laithzz21/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

# The World Today — Sunday, 29 November 2026

A one-page newspaper front page summing up the world news of
Sunday 29 November 2026, drawn entirely with PIL at authoring time
(no network, no external images). 1024×1024 PNG, 138,634 bytes.

## What's on the front page

All headlines are real, reported on 29 November 2026 (AP / Reuters /
The New York Times / The Hindu / Motley Fool):

- **Lead — Taiwan:** the opposition KMT sweeps the local elections,
  taking 11 of 22 mayor and county posts, and the nuclear-power
  referendum passes with 62% voting yes (7,434,677 to 4,557,768).
- **Hormuz:** two more tankers explode and catch fire after hitting
  mines near Khasab port in the Strait of Hormuz.
- **Spain:** snap general election today — 38.7 million eligible,
  350 Congress seats at stake, 176 for a majority.
- **Kunar, Afghanistan:** the school-blast toll rises to 10 killed
  and 110 wounded, most of them children.
- **Kuwait:** two Italian Rheinmetall technicians killed by debris
  from intercepted drones that hit a military site.
- **In brief:** Gaza (MSF funerals, 17 staff killed), the Cloud One
  hack, Netanyahu's unity-government offer to Eisenkot, New
  Zealand's deadlocked election, Putin's new nuclear submarine,
  the Peru helicopter crash, 14 migrants dead off the Canaries,
  the Pakistan building collapse, Spain into the Davis Cup final,
  a 5.0 quake off Los Angeles, and the markets
  (S&P 500 +1.60% to 7,297.49, gold $3,668.50).

## How it works

`main.py` is standard-library only. It validates the bundled
`entry.png` (PNG magic, IHDR 1024×1024, bit depth 8, colour type RGB,
≤ 1 MiB, SHA-256 match) and copies it byte-identical to the output
directory — `$MAKEFUN_OUTPUT_DIR`, else `$MAKEFUN_OUTPUT`, else a
per-entry `/tmp` path. Nothing is written into the repository.

```sh
python3 main.py
```

## Author

Laith Mohammad Alzughel ([@laithzz21](https://github.com/laithzz21))
for the make.fun `news-image-20261129` bounty ($100, closes
1 December 2026).
