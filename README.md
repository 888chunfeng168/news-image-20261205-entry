# news-image-20261205-entry

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/888chunfeng168/news-image-20261205-entry/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/888chunfeng168/news-image-20261205-entry/reward.svg)](https://make.fun/bounty/news-image-20261205)

Entry for the [news-image-20261205 bounty](https://make.fun/bounty/news-image-20261205): a program that draws one 1024x1024 newspaper front page summing up the verified world news of Saturday, 5 December 2026.

## What it does

`main.py` (Python 3 standard library only, no network, no dependencies) draws "THE WORLD TODAY" — a one-page front page with the day's verified stories: the hostage attack at Barrick's Reko Diq copper-gold mine in Pakistan, the US Supreme Court clearing the way for the first US military execution in 65 years at Fort Hood, Eisenkot rejecting Netanyahu's unity offer in Israel, the UN's famine warning for the Horn of Africa with a funding-gap bar chart, UFC's return to Riyadh, and briefs from Tunisia and Madagascar. Every story was verified against live reporting (Reuters, AP, CNN, UN News, UFC) on 5 December 2026 before it was drawn. The picture is rendered entirely by code — an embedded 5x7 pixel font, a drawn desert-mine scene, and a bar chart — and written to `/output/entry.png`.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Two runs produce byte-identical output (verified: same sha256).

## Stories on the page

1. **Pakistan** — Militants storm Barrick's Reko Diq camp and take hostages, including foreign nationals; rescue operation under way.
2. **United States** — Supreme Court clears the way for the Fort Hood firing-squad execution, 1 p.m. today; first US military execution since 1961.
3. **Israel** — Eisenkot rejects Netanyahu's unity offer and vows a new government next week; mandate ends Sunday, 6 December.
4. **United Nations** — Guterres warns famine signs are flashing red across the Horn of Africa; $2.8bn funding gap vs $0.76bn given so far.
5. **Sport** — UFC returns to Riyadh: Adesanya vs Kopylov headlines; Garry vs Amosov co-mains.
6. **In brief** — 23 migrants die off Tunisia; Madagascar court issues a warrant for ex-president Rajoelina.

## License

MIT — see [LICENSE](LICENSE).

---

Optional: earn referral rewards, a second way to make money — join make.fun with my referral link: https://make.fun/r/ddg3n73c
