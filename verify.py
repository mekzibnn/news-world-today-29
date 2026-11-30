#!/usr/bin/env python3
"""verify.py — checks for news-image-20261129 v9.
Prints PASS/FAIL per check; exit 0 only when all pass.
Checks: story count 50, regions 12, size 1024x1024, masthead margins >=20,
title->subtitle gap >=6px, no over-2-line text in cards, all 13 black stat
bands present and inside their pictorials, hemicycle wedges drawn,
map red pins present, DATE CHECK present, legend above DATE CHECK.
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

    # 2. story count = 50 (13 pictured + 37 briefs)
    total = len(M.PICTURED) + len(M.BRIEFS)
    check("story count 50", total == 50 and len(M.PICTURED) == 13
          and len(M.BRIEFS) == 37,
          "pictured=%d briefs=%d total=%d" % (len(M.PICTURED),
                                              len(M.BRIEFS), total))

    # 3. regions = 12, counts sum to 50
    regs = set([s["region"] for s in M.PICTURED] +
               [b["region"] for b in M.BRIEFS])
    ssum = sum(M.REGION_COUNTS.values())
    check("regions 12", len(regs) == 12 and ssum == 50,
          "regions=%d sum=%d" % (len(regs), ssum))
    # region counts must match the actual data (pictured + briefs)
    from collections import Counter as _C
    actual = _C([s["region"] for s in M.PICTURED] +
                [b["region"] for b in M.BRIEFS])
    mism = ["%s data=%d bar=%d" % (r, actual.get(r, 0), M.REGION_COUNTS[r])
            for r in M.REGION_ORDER if actual.get(r, 0) != M.REGION_COUNTS[r]]
    check("region counts match data", not mism,
          "; ".join(mism) if mism else "all 12 counts match")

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

    # 6b. big-card text block fits in the card: kicker 12 + headline*20 +
    # summary*13 + why*12 + source 9 must be <= 84px (text starts at y=286,
    # the medium row starts at y=370). A 2-line headline + 3-line summary
    # passes check 6 but overflows: the 3rd summary line, the why line and
    # the source get drawn UNDER the medium-row pictorials (v4 Hormuz
    # defect: 112px, why + source invisible). A card with an unlabelled
    # "bar" (seat graphic / YES-NO bar) adds 8px (6px bar + 2px gap); a
    # labelled bar adds 14px (12px bar + 2px gap); its fractions must sum
    # to 1.0 and each label must fit its segment. A card with a
    # "hemicycle" (v9 Spain: wedge parliament chart in the pictorial, the
    # stacked bar is gone) adds 0px to the text block; its seat counts
    # must sum to HEMICYCLE_TOTAL (350) and the majority (176) must be
    # stated (stat strip: '187 / PP+Vox seats; 176 needed'). NOTE: a
    # 2-line summary costs 26px, so with a bar + 1-line why a big card
    # can only afford a 1-line summary (12+20+26+12+9+8 = 87 > 84) — v7
    # Spain/Taiwan keep 1-line summaries and put the extra context in the
    # why line instead.
    fit_bad = []
    for st in M.PICTURED[:3]:
        twd = (M.CW - 20) / 3.0 - 4
        hl = len(M.wrap(st["headline"], M.F.serif(17), twd))
        sl = len(M.wrap(st["summary"], M.F.sans(11), twd))
        wl = len(M.wrap("WHY IT MATTERS: " + st["why"], M.F.sans_b(10),
                        twd))
        total = 12 + hl * 20 + sl * 13 + wl * 12 + 9
        if st.get("bar"):
            labelled = bool(st.get("bar_labels"))
            total += 14 if labelled else 8
            fsum = sum(f for _, f in st["bar"])
            if abs(fsum - 1.0) > 0.01:
                fit_bad.append("%d bar fractions sum=%.3f"
                               % (st["num"], fsum))
            if labelled:
                if len(st["bar_labels"]) != len(st["bar"]):
                    fit_bad.append("%d bar_labels != bar segments"
                                   % st["num"])
                else:
                    for (col, frac), lab in zip(st["bar"],
                                                st["bar_labels"]):
                        if M.tw(M.F.sans_b(9), lab) > twd * frac - 4:
                            fit_bad.append(
                                "%d bar label %r too wide for segment"
                                % (st["num"], lab))
        if st.get("hemicycle"):
            hsum = sum(s for _, s in st["hemicycle"])
            if hsum != M.HEMICYCLE_TOTAL:
                fit_bad.append("%d hemicycle seats sum=%d (want %d)"
                               % (st["num"], hsum, M.HEMICYCLE_TOTAL))
            if M.HEMICYCLE_MAJORITY != 176:
                fit_bad.append("hemicycle majority=%s (want 176)"
                               % M.HEMICYCLE_MAJORITY)
            if not any("176 needed" in cap for _, cap in M.STAT_STRIP):
                fit_bad.append("majority 176 not stated in stat strip")
        if total > 84:
            fit_bad.append("%d total=%dpx (hl=%d sl=%d wl=%d bar=%s)"
                           % (st["num"], total, hl, sl, wl,
                              bool(st.get("bar"))))
    check("big-card text fits in card (<=84px)", not fit_bad,
          "; ".join(fit_bad) if fit_bad else "all 3 big cards <=84px")

    # 6d. hemicycle wedges actually drawn in the Spain pictorial: each of
    # the 5 party colours must appear inside the hemicycle box (x 138-242,
    # y 206-260 — clear of the building on the left and the flag on the
    # right, so no other element can fake a wedge colour).
    hemi_bad = []
    for col, seats in M.HEMICYCLE_SEATS:
        cnt = 0
        for yy in range(206, 261):
            for xx in range(138, 243):
                p = px[xx, yy]
                if abs(p[0] - col[0]) < 25 and abs(p[1] - col[1]) < 25 \
                        and abs(p[2] - col[2]) < 25:
                    cnt += 1
        if cnt < 50:
            hemi_bad.append("colour %s seats=%d px=%d" % (col, seats, cnt))
    check("hemicycle wedges drawn (5 party colours)", not hemi_bad,
          "; ".join(hemi_bad) if hemi_bad else "all 5 colours present")

    # 6c. stat-strip captions fit on one line: the render draws only
    # cap_lines[0], so a caption wider than the cell silently loses its
    # tail (v4: "turnout, Spain — highest since 1982" lost "1982";
    # "drones Russia says it downed Sun" lost "Sun" — both present since
    # v3, missed by the earlier audits).
    cap_bad = []
    for val, cap in M.STAT_STRIP:
        if len(M.wrap(cap, M.F.sans(10), M.CW / 6 - 12)) > 1:
            cap_bad.append("%s: %r" % (val, cap))
    check("stat-strip captions fit one line", not cap_bad,
          "; ".join(cap_bad) if cap_bad else "all 6 captions 1 line")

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
    # (the previous day's Kunar label); pin 2 must be Hormuz (the lead
    # card); v5: pin 3 = Taipei (new lead card), pin 12 = Kyiv (moved
    # from 13), pin 13 = Beijing (China demoted to medium card 13).
    # v8: pin 12 = Kyiv (Zelensky truce, was Kyiv strike), pin 13 =
    # Kinshasa (Ebola, was Beijing). Checks the PIN_KEY data, the
    # rendered key-line strings, and that the wrong label is gone entirely.
    src = open(os.path.join(HERE, "main.py")).read()
    pin1 = dict(M.PIN_KEY).get(1)
    pin2 = dict(M.PIN_KEY).get(2)
    pin3 = dict(M.PIN_KEY).get(3)
    pin9 = dict(M.PIN_KEY).get(9)
    pin11 = dict(M.PIN_KEY).get(11)
    pin12 = dict(M.PIN_KEY).get(12)
    pin13 = dict(M.PIN_KEY).get(13)
    check("map key pin 1 = Madrid, no Asadabad", pin1 == "Madrid"
          and "1 Madrid" in src and "Asadabad" not in src,
          "PIN_KEY[1]=%s, '1 Madrid' in src=%s, 'Asadabad' in src=%s"
          % (pin1, "1 Madrid" in src, "Asadabad" in src))
    check("map key pin 3 = Taipei, pin 9 = Tel Aviv, pin 11 = Riyadh, "
          "pin 12 = Kyiv, pin 13 = Kinshasa",
          pin2 == "Hormuz" and pin3 == "Taipei" and pin12 == "Kyiv"
          and pin13 == "Kinshasa" and pin9 == "Tel Aviv"
          and pin11 == "Riyadh" and "2 Hormuz" in src
          and "3 Taipei" in src and "12 Kyiv" in src
          and "13 Kinshasa" in src and "13 Beijing" not in src
          and "9 Tel Aviv" in src
          and "11 Riyadh" in src,
          "PIN_KEY[2]=%s PIN_KEY[3]=%s PIN_KEY[9]=%s PIN_KEY[11]=%s "
          "PIN_KEY[12]=%s PIN_KEY[13]=%s"
          % (pin2, pin3, pin9, pin11, pin12, pin13))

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

    # 11. briefs fit: simulate the brief layout (columns 13/12/12);
    # last line must end < 886
    col_w = (M.CW - 306 - 10) / 3.0
    bf = M.F.sans(9)
    worst_end = 0
    col_bounds = [(0, 13), (13, 25), (25, 37)]
    for col in range(3):
        by = 674 + 22
        for b in M.BRIEFS[col_bounds[col][0]:col_bounds[col][1]]:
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
