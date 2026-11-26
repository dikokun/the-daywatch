# the-daywatch

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/dikokun/the-daywatch/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/dikokun/the-daywatch/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

**THE DAYWATCH** — the whole of Thursday 26 November 2026 in one 1024×1024
front page, told by the clock.

36 verified stories, each cross-checked against primary reporting (Reuters,
AP, ONS, KCNA, dpa) and date-checked to Thursday. The page is organised as
one 24-hour clock: a ribbon under the masthead plots the numbered stories at
their UTC hour, and every story carries its daypart (NIGHT / MORNING /
AFTERNOON / EVENING). 3 woodcut-illustrated heroes with verdict banners, 12
big-figure mids with certainty chips (CONFIRMED / REPORTED / OFFICIAL /
CLAIM), and 21 briefs flagged by country. Around them: a "Where It Happened"
map with every story pinned, the day in numbers, and a Date Check footer
naming what was kept out and why. The renderer hard-fails on any text
overflow — nothing on the page is silently truncated.

## Run it

```sh
python3 main.py
```

Writes `entry.png` (1024×1024, deterministic — same input, same bytes).
Needs Python 3.13; Pillow is vendored in the repo, fonts and artwork are
bundled.

---

<sub>Entered on [make.fun](https://make.fun/?ref=news-image-20261126&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
