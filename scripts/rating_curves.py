#!/usr/bin/env python3
"""Fetch contest rating history and render one SVG rating curve per platform.

Standard library only. A platform that fails to fetch is skipped and its
existing SVG is left untouched, so a temporary outage never blanks the README.
"""

import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CODEFORCES = "bitcrafter"
CODECHEF = "bitcrafter"
LEETCODE = "mahendra_siddh"

OUT = Path(__file__).resolve().parent.parent / "assets"
UA = {"User-Agent": "Mozilla/5.0 (rating-curves; +https://github.com)"}


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def codeforces():
    d = json.loads(get(f"https://codeforces.com/api/user.rating?handle={CODEFORCES}"))
    return [(x["ratingUpdateTimeSeconds"], x["newRating"]) for x in d["result"]]


def leetcode():
    q = {"query": 'query{userContestRankingHistory(username:"%s"){attended rating contest{startTime}}}' % LEETCODE}
    d = json.loads(get("https://leetcode.com/graphql", json.dumps(q).encode(),
                       {"Content-Type": "application/json", "Referer": "https://leetcode.com"}))
    return [(x["contest"]["startTime"], round(x["rating"]))
            for x in d["data"]["userContestRankingHistory"] if x["attended"]]


def codechef():
    html = get(f"https://www.codechef.com/users/{CODECHEF}")
    rows = json.loads(re.search(r"var all_rating = (\[.*?\]);", html, re.S).group(1))
    fmt = "%Y-%m-%d %H:%M:%S"
    return [(int(datetime.strptime(x["end_date"], fmt).replace(tzinfo=timezone.utc).timestamp()),
             int(x["rating"])) for x in rows]


# (lower bound, colour) for each rank band, lowest first.
CF_BANDS = [(0, "#cccccc"), (1200, "#77ff77"), (1400, "#77ddbb"), (1600, "#aaaaff"),
            (1900, "#ff88ff"), (2100, "#ffcc88"), (2300, "#ffbb55"), (2400, "#ff7777")]
CC_BANDS = [(0, "#c8c8c8"), (1400, "#8fd18f"), (1600, "#9db8f0"), (1800, "#c7a6d1"),
            (2000, "#ffe08a"), (2200, "#ffbf80"), (2500, "#ff9a9a")]

W, H = 820, 250
L, R, T, B = 52, 20, 48, 30


def render(name, handle, points, line, bands=None):
    ts = [p[0] for p in points]
    rs = [p[1] for p in points]
    lo = (min(rs) - 100) // 100 * 100
    hi = (max(rs) + 199) // 100 * 100
    t0, t1 = min(ts), max(ts)
    x = lambda t: L + (t - t0) / max(t1 - t0, 1) * (W - L - R)
    y = lambda r: T + (hi - r) / (hi - lo) * (H - T - B)

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">',
         f'<rect width="{W}" height="{H}" rx="8" fill="#ffffff" stroke="#e1e4e8"/>']

    for i, (b, colour) in enumerate(bands or []):
        top = bands[i + 1][0] if i + 1 < len(bands) else 10 ** 5
        a, z = max(b, lo), min(top, hi)
        if a < z:
            s.append(f'<rect x="{L}" y="{y(z):.1f}" width="{W - L - R}" height="{y(a) - y(z):.1f}" '
                     f'fill="{colour}" opacity="0.35"/>')

    step = 200 if hi - lo > 600 else 100
    for r in range(int(lo), int(hi) + 1, step):
        s.append(f'<line x1="{L}" x2="{W - R}" y1="{y(r):.1f}" y2="{y(r):.1f}" stroke="#000" opacity="0.08"/>')
        s.append(f'<text x="{L - 8}" y="{y(r) + 4:.1f}" font-size="11" fill="#57606a" text-anchor="end">{r}</text>')

    first = datetime.fromtimestamp(t0, timezone.utc).year
    last = datetime.fromtimestamp(t1, timezone.utc).year
    for yr in range(first + 1, last + 1):
        t = datetime(yr, 1, 1, tzinfo=timezone.utc).timestamp()
        s.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{T}" y2="{H - B}" stroke="#000" opacity="0.08"/>')
        s.append(f'<text x="{x(t):.1f}" y="{H - B + 18}" font-size="11" fill="#57606a" text-anchor="middle">{yr}</text>')

    path = " ".join(f"{x(t):.1f},{y(r):.1f}" for t, r in points)
    s.append(f'<polyline points="{path}" fill="none" stroke="{line}" stroke-width="2" stroke-linejoin="round"/>')
    for t, r in points:
        s.append(f'<circle cx="{x(t):.1f}" cy="{y(r):.1f}" r="2.3" fill="#fff" stroke="{line}" stroke-width="1.3"/>')

    mt, mr = max(points, key=lambda p: p[1])
    anchor = "end" if x(mt) > W / 2 else "start"
    dx = -8 if anchor == "end" else 8
    s.append(f'<circle cx="{x(mt):.1f}" cy="{y(mr):.1f}" r="4" fill="{line}"/>')
    s.append(f'<text x="{x(mt) + dx:.1f}" y="{y(mr) - 6:.1f}" font-size="12" font-weight="600" '
             f'fill="#24292f" text-anchor="{anchor}">max {mr}</text>')

    s.append(f'<text x="{L}" y="28" font-size="16" font-weight="600" fill="#24292f">{name}'
             f'<tspan dx="6" font-weight="400" fill="#57606a">· {handle}</tspan></text>')
    s.append(f'<text x="{W - R}" y="28" font-size="13" fill="#57606a" text-anchor="end">'
             f'current <tspan font-weight="600" fill="#24292f">{rs[-1]}</tspan> · '
             f'max <tspan font-weight="600" fill="#24292f">{mr}</tspan> · {len(points)} contests</text>')
    s.append("</svg>")
    return "\n".join(s)


def main():
    OUT.mkdir(exist_ok=True)
    jobs = [
        ("codeforces", "Codeforces", CODEFORCES, codeforces, "#1f6feb", CF_BANDS),
        ("leetcode", "LeetCode", LEETCODE, leetcode, "#f89f1b", None),
        ("codechef", "CodeChef", CODECHEF, codechef, "#5b4638", CC_BANDS),
    ]
    ok = 0
    for slug, name, handle, fetch, colour, bands in jobs:
        try:
            pts = sorted(fetch())
            if not pts:
                raise ValueError("no rated contests")
            (OUT / f"{slug}.svg").write_text(render(name, handle, pts, colour, bands))
            print(f"{name}: {len(pts)} contests, current {pts[-1][1]}")
            ok += 1
        except Exception as e:  # keep the previous SVG on any failure
            print(f"{name}: skipped ({e})", file=sys.stderr)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
