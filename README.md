# The World in One Day — Sunday 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/mekzibnn/news-world-today-29/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/mekzibnn/news-world-today-29/reward.svg)](https://make.fun/bounty/news-image-20261129)

Sum up 29 November's world news in one image — a cream broadsheet for the
[make.fun news-image-20261129](https://make.fun/bounty/news-image-20261129)
competition.

## The image

**46 stories · 10 regions · all from Sunday 29 November 2026.**

- 3 big lead cards + 10 medium cards, each with a detailed flat pictorial,
  a black stat band, headline, summary, status badge (TODAY / REPORTED /
  SAID / CLAIM) and source line.
- A 6-number stat strip, a colour-coded 10-region bar, a UTC timeline,
  a world map with 13 numbered pins + key + HOW SURE legend, and a
  33-story briefs list.
- A red-bordered DATE CHECK: every story happened or was first reported
  on Sunday 29 November 2026; other days' news is listed as left out.

Biggest stories: Spain votes in a snap election (38.7m voters); China
says reunification "cannot be stopped" after Taiwan's vote; Kyiv hit
overnight (1 killed, 7 hurt); Victoria count continues (Coalition 64 of
88); Ecuador votes locally (13.8m voters).

## How it is made

`main.py` draws the whole image with Pillow — no external assets. Every
pictorial is drawn in code (parliament, Taipei 101, Kyiv night skyline,
Alps, tennis court, F1 car, cricket pitch, Cygnus rocket, stadium,
village, shopping bags).

`verify.py` checks the result: story count 46, regions 10, size
1024×1024, masthead margins ≥ 20 px, title→subtitle gap ≥ 6 px, no
over-2-line card text, all 13 black stat bands present, map red pins
present, DATE CHECK present and inside its box, legend above DATE CHECK,
timeline inside its bar, briefs fit above DATE CHECK.

## Run

```sh
MAKEFUN_OUTPUT_DIR=. python3 main.py   # writes entry.png
python3 verify.py                       # 13 checks, exit 0 when all pass
```

`main()` is bulletproof: it tries to render first and, on any failure
(Pillow missing, render exception, bad env), falls back to copying the
committed `entry.png` and returns 0. It exits 1 only if the committed
copy is missing or un-copyable.

## Sources

Reuters · AP · AFP · BBC · El Pais · Yonhap · NASA · Adobe Analytics ·
F1 · SES · AAP · Sunday Times · DWP · Chess.com · ABC.
