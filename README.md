# make-fun-news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Takoyaki061/make-fun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Takoyaki061/make-fun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Four story bands summing up the world news of **Friday 4 December 2026**, drawn by `main.py` with standard-library-only Python: a hand-rolled 5x7 bitmap font and a zlib PNG encoder, so the grader's bare python:3.13 image can run it. No PIL, no network, no randomness — both runs write identical bytes.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Three compositions were built and compared (A newspaper front page, B dark globe bulletin, C four story bands). **C was picked**: its scale-4 headlines keep all four stories legible at 300px wide, where A's scale-2 column headlines shrink unreadably and B's tiny panel text overflows its panels. DeepSeek, acting as critic, ranked C first twice; the visual check agreed. Fixes from the review round: the lead body was shortened so it wraps to three lines inside its band, the ticker was shortened so it no longer runs off the edge, and B's panel tags were shortened to fit.

## The four stories

1. **Tankers under fire in the Gulf.** Iran keeps striking oil tankers in the Strait of Hormuz into December as Houthis hit Saudi energy sites; Brent crude holds near $93 as the war with Iran grinds on.
2. **Bitcoin sinks to a two-year low.** Bitcoin falls 9% overnight, then 2.5% to $52,358 on Friday, its lowest in two years, as Asian shares rise on a tech rally.
3. **India passes women's reservation.** Parliament passes the women's reservation and delimitation bills in both houses, clearing the way for reserved seats for women.
4. **Senate grills Nvidia chief.** Jensen Huang faces three hours of Senate questions over how advanced AI chips reached China despite US export controls.

Also today: the rupiah hits a record low, Monash IVF reports a data breach, and the UN seeks $2.8bn to fight hunger. Sources: Reuters, BBC, AP.

Bounty: https://make.fun/bounty/news-image-20261204

---

<sub>Entered on [make.fun](https://make.fun/?ref=hw8m84ng&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
