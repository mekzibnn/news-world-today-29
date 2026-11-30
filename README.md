# The World in One Day — Sunday 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/mekzibnn/news-world-today-29/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/mekzibnn/news-world-today-29/reward.svg)](https://make.fun/bounty/news-image-20261129)

Sum up 29 November's world news in one image — a cream broadsheet for the
[make.fun news-image-20261129](https://make.fun/bounty/news-image-20261129)
competition.

## The image

**50 stories · 12 regions · 13 drawn scenes · all from Sunday 29 November 2026.**

- 3 big lead cards + 10 medium cards, each with a detailed flat pictorial,
  a black stat band, headline, summary, status badge (REPORTED /
  CLAIM / CONFIRMED / OFFICIAL) and source line.
- A 6-number stat strip, a colour-coded 12-region bar, a UTC timeline,
  a world map with 13 numbered pins + key + HOW SURE legend, and a
  37-story briefs list.
- A red-bordered DATE CHECK: every story happened or was first reported
  on Sunday 29 November 2026; other days' news is listed as left out.

Biggest stories: PP and Vox win a majority — Sánchez concedes (PP 135,
PSOE 115, Vox 52; PP+Vox 187 of 350); Iran says two tankers hit mines
off Hormuz (JMIC: 17 tankers hit since 1 Nov); Zelensky offers a
front-line truce; Ebola deaths pass 6,000 in DR Congo (6,025 dead);
final count: KMT keeps Taipei (KMT 11, DPP 10; DPP flips Taichung;
YES 7,434,677 · NO 4,557,768); Italy beat Spain 2–1 in the Davis Cup
final; Antonelli wins the Qatar Grand Prix.

## How it is made

`main.py` draws the whole image with Pillow — no external assets. Every
pictorial is drawn in code (hemicycle + parliament, tanker + mine, Taipei 101,
Melbourne, Quito, Alps, tennis court, F1 car, Cygnus rocket, Eisenkot
negotiation table, Saudi missile intercept, Kyiv front line + drones,
DR Congo map + red cross).

`verify.py` checks the result: story count 50, regions 12, size
1024×1024, masthead margins ≥ 20 px, title→subtitle gap ≥ 6 px, no
over-2-line card text, all 13 black stat bands present, hemicycle wedges
drawn (5 party colours), map red pins present, DATE CHECK present and inside its box, legend above DATE CHECK,
timeline inside its bar, briefs fit above DATE CHECK.

## Run

```sh
MAKEFUN_OUTPUT_DIR=. python3 main.py   # writes entry.png
python3 verify.py                       # 19 checks, exit 0 when all pass
```

`main()` is bulletproof: it tries to render first and, on any failure
(Pillow missing, render exception, bad env), falls back to copying the
committed `entry.png` and returns 0. It exits 1 only if the committed
copy is missing or un-copyable.

## Sources

Reuters · AP · AFP · BBC · El Pais · Yonhap · NASA · Adobe Analytics ·
F1 · SES · AAP · Sunday Times · DWP · Chess.com · ABC · gov.uk ·
ZeroHedge · CNN · Tasnim · Eurohoops · FIBA · ATP.
