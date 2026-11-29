#!/usr/bin/env python3
"""verify.py — checks for news-image-20261129 v3.
Prints PASS/FAIL per check; exit 0 only when all pass.
Checks: story count 45, regions 10, size 1024x1024, masthead margins >=20,
title->subtitle gap >=6px, no over-2-line text in cards, all 13 black stat
bands present and inside their pictorials, map red pins present, DATE CHECK
present, legend above DATE CHECK.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    from PIL import Image
except Exception:
    print("FAIL pillow: Pillow not available")
    sys.exit(1)

import main as M

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, ok, detail))
    print(("PASS" if ok else "FAIL") + " " + name +
          ((" | " + detail) if detail else ""))


def main():
    entry = os.path.join(HERE, "entry.png")
    if not os.path.exists(entry):
        print("FAIL entry.png missing")
        return 1
    img = Image.open(entry).convert("RGB")
    px = img.load()

    # 1. size
    check("size 1024x1024", img.size == (1024, 1024), str(img.size))

    # 2. story count = 45 (13 pictured + 32 briefs)
    total = len(M.PICTURED) + len(M.BRIEFS)
    check("story count 45", total == 45 and len(M.PICTURED) == 13
          and len(M.BRIEFS) == 32,
          "pictured=%d briefs=%d total=%d" % (len(M.PICTURED),
                                              len(M.BRIEFS), total))

    # 3. regions = 10, counts sum to 45
    regs = set([s["region"] for s in M.PICTURED] +
               [b["region"] for b in M.BRIEFS])
    ssum = sum(M.REGION_COUNTS.values())
    check("regions 10", len(regs) == 10 and ssum == 45,
          "regions=%d sum=%d" % (len(regs), ssum))

    # 4. masthead margins (left >=20, right >=20) — scan row y=14 in navy bar
    navy = M.NAVY
    def is_navy(p):
        return abs(p[0] - navy[0]) < 12 and abs(p[1] - navy[1]) < 12 \
            and abs(p[2] - navy[2]) < 12
    first = None
    last = None
    for x in range(1024):
        if not is_navy(px[x, 14]):
            if first is None:
                first = x
            last = x
    left_m = first if first is not None else 0
    right_m = 1024 - last - 1 if last is not None else 0
    check("masthead margins >=20", left_m >= 20 and right_m >= 20,
          "left=%d right=%d" % (left_m, right_m))

    # 5. title -> subtitle gap >= 6px
    # title is NAVY serif at y~32-84; subline is RED serif-italic at y~90.
    def is_title_ink(p):
        return abs(p[0] - navy[0]) < 15 and abs(p[1] - navy[1]) < 15 \
            and abs(p[2] - navy[2]) < 15
    def is_red(p):
        return p[0] > 150 and p[1] < 80 and p[2] < 80
    title_bot = None
    for y in range(30, 90):
        if any(is_title_ink(px[x, y]) for x in range(100, 924)):
            title_bot = y
    sub_top = None
    for y in range(85, 112):
        if any(is_red(px[x, y]) for x in range(100, 924)):
            sub_top = y
            break
    gap = (sub_top - title_bot) if (title_bot is not None
                                    and sub_top is not None) else -1
    check("title->subtitle gap >=6px", gap >= 6,
          "title_bottom=%s subtitle_top=%s gap=%s" % (title_bot, sub_top, gap))

    # 6. no over-2-line text in cards (re-wrap with the same fonts/widths)
    bad = []
    for st in M.PICTURED:
        big = M.PICTURED.index(st) < 3
        w = (M.CW - 20) / 3.0 if big else (M.CW - 40) / 5.0
        twd = w - 4
        hf = M.F.serif(17 if big else 13)
        hlines = M.wrap(st["headline"], hf, twd)
        if len(hlines) > 2:
            bad.append("%d headline %d lines" % (st["num"], len(hlines)))
        sf = M.F.sans(11 if big else 10)
        slines = M.wrap(st["summary"], sf, twd)
        if len(slines) > (3 if big else 2):
            bad.append("%d summary %d lines" % (st["num"], len(slines)))
        if big:
            wf = M.F.sans_b(10)
            wlines = M.wrap("WHY IT MATTERS: " + st["why"], wf, twd)
            if len(wlines) > 1:
                bad.append("%d why %d lines (drawn: 1)" % (st["num"],
                                                           len(wlines)))
    check("no over-2-line card text", not bad,
          "; ".join(bad) if bad else "all cards fit")

    # 7. all 13 black stat bands present and inside their pictorials
    def is_band(p):
        return p[0] < 40 and p[1] < 40 and p[2] < 40
    band_bad = []
    for i, st in enumerate(M.PICTURED):
        big = i < 3
        if big:
            x0 = M.MX + i * ((M.CW - 20) / 3.0 + 10)
            y0, ph, w = 200, 62, (M.CW - 20) / 3.0
        else:
            j = i - 3
            row, col = j // 5, j % 5
            x0 = M.MX + col * ((M.CW - 40) / 5.0 + 10)
            y0 = 370 + row * 152
            ph, w = 48, (M.CW - 40) / 5.0
        by0 = int(y0 + ph)
        # band height = font 11+8 (big) or 10+8 (medium)
        bh = (11 + 8) if big else (10 + 8)
        # fraction of black pixels in the band rectangle (excluding text)
        cnt = 0
        tot = 0
        for y in range(by0, by0 + bh):
            for x in range(int(x0), int(x0 + w)):
                tot += 1
                if is_band(px[x, y]):
                    cnt += 1
        frac = cnt / max(1, tot)
        if frac < 0.6:
            band_bad.append("%d frac=%.2f" % (st["num"], frac))
    check("13 black stat bands present", not band_bad,
          "; ".join(band_bad) if band_bad else "all 13 bands black>=60%")

    # 8. map red pins present (map area x 24-330, y 696-828)
    red = M.RED
    def is_pin_red(p):
        return abs(p[0] - red[0]) < 25 and abs(p[1] - red[1]) < 25 \
            and abs(p[2] - red[2]) < 25
    pin_px = 0
    for y in range(696, 828):
        for x in range(24, 330):
            if is_pin_red(px[x, y]):
                pin_px += 1
    check("map red pins present", pin_px > 1000,
          "red pixels in map=%d" % pin_px)

    # 8b. map key labels: pin 1 must be Madrid (Spain), never Asadabad
    # (the previous day's Kunar label). Checks the PIN_KEY data, the
    # rendered key-line string, and that the wrong label is gone entirely.
    src = open(os.path.join(HERE, "main.py")).read()
    pin1 = dict(M.PIN_KEY).get(1)
    check("map key pin 1 = Madrid, no Asadabad", pin1 == "Madrid"
          and "1 Madrid" in src and "Asadabad" not in src,
          "PIN_KEY[1]=%s, '1 Madrid' in src=%s, 'Asadabad' in src=%s"
          % (pin1, "1 Madrid" in src, "Asadabad" in src))

    # 9. DATE CHECK present (red border at y=888, label text below)
    border_px = 0
    for x in range(M.MX, M.MX + M.CW):
        if is_red(px[x, 888]) or is_red(px[x, 889]):
            border_px += 1
    check("DATE CHECK present", border_px > 800,
          "red border pixels=%d" % border_px)

    # 9b. DATE CHECK text fits inside the box (no ink below y=962)
    dc_ink_below = 0
    for y in range(963, 976):
        for x in range(M.MX, M.MX + M.CW):
            p = px[x, y]
            if p[0] < 100 and p[1] < 100 and p[2] < 100:
                dc_ink_below += 1
    check("DATE CHECK text inside box", dc_ink_below < 50,
          "dark pixels y963-975=%d" % dc_ink_below)

    # 10. legend above DATE CHECK (legend ink in map column, y 860-886)
    legend_px = 0
    for y in range(860, 886):
        for x in range(24, 330):
            p = px[x, y]
            if p[0] < 120 and p[1] < 120 and p[2] < 120:
                legend_px += 1
    check("legend above DATE CHECK", legend_px > 50,
          "legend dark pixels y860-885=%d (DATE CHECK top=888)" % legend_px)

    # 12. timeline fits inside its bar (last entry right edge < 1000)
    tf2 = M.F.sans_b(10)
    tf3 = M.F.sans(9)
    tx = M.MX + 118
    for i, (t, label) in enumerate(M.TIMELINE):
        tx += M.tw(tf2, t) + 5 + M.tw(tf3, label) + 14
    check("timeline fits in bar", tx - 14 < 1000,
          "last entry right edge x=%d (bar ends 1000)" % (tx - 14))

    # 11. briefs fit: simulate the brief layout; last line must end < 886
    col_w = (M.CW - 306 - 10) / 3.0
    bf = M.F.sans(9)
    worst_end = 0
    for col in range(3):
        by = 674 + 22
        for b in M.BRIEFS[col * 11:(col + 1) * 11]:
            head = "%d. %s — " % (b["num"], b["place"])
            lines = M.wrap(head + b["text"], bf, col_w - 6)[:2]
            by += 11 * len(lines)
            src_w = M.tw(M.F.sans_i(8), b["source"])
            last_w = M.tw(bf, lines[-1]) if lines else 0
            if b["source"] and last_w + src_w + 4 > col_w - 6:
                by += 10
        worst_end = max(worst_end, by)
    check("briefs fit above DATE CHECK", worst_end < 886,
          "last brief line ends y=%d (DATE CHECK top=888)" % worst_end)

    fails = [c for c in CHECKS if not c[1]]
    print("--- %d PASS, %d FAIL" % (len(CHECKS) - len(fails), len(fails)))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
