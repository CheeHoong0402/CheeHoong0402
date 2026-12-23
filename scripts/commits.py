"""Draws recent GitHub contributions as raised paving blocks."""
import pathlib
import re
import sys
import urllib.request

USER = "CheeHoong0402"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "commits.svg"
WEEKS = 17
W, H, CELL, DEPTH, SLANT = 1280, 360, 60, 28, 20
RISE = [0, 22, 44, 66, 92]  # block height for GitHub's activity levels 0 to 4


def parse(html):
    # shortcut: reads GitHub's public calendar HTML, switch to the GraphQL API if the markup changes
    days = []
    for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        spot = re.search(r'contribution-day-component-(\d+)-(\d+)"', tag)
        level = re.search(r'data-level="([0-4])"', tag)
        if spot and level:
            days.append((int(spot[1]), int(spot[2]), int(level[1])))
    if len(days) < 350:
        sys.exit(f"Found only {len(days)} days, so the old picture was kept.")
    first = max(week for _, week, _ in days) + 1 - WEEKS
    days = [(day, week - first, level) for day, week, level in days if week >= first]
    return sorted(days)  # back row first, left to right, so nearer blocks overlap


def draw(days):
    left = (W - WEEKS * CELL - 7 * SLANT) / 2
    body = []
    for day, week, level in days:
        x, y, w, d, s, h = left + week * CELL + (6 - day) * SLANT, 124 + day * DEPTH, CELL - 4, DEPTH - 3, SLANT - 2, RISE[level]
        top = f"{x:.0f},{y + d - h} {x + w:.0f},{y + d - h} {x + w + s:.0f},{y - h} {x + s:.0f},{y - h}"
        if not level:
            body.append(f'<polygon points="{top}" fill="#2B52BC"/>')
            continue
        body.append(
            f'<path d="M{x:.0f} {y + d - h}h{w}v{h}h-{w}z" fill="#D99A00"/>'
            f'<path d="M{x + w:.0f} {y + d - h}l{s} -{d}v{h}l-{s} {d}z" fill="#B87F00"/>'
            f'<polygon points="{top}" fill="#FFC629"/>'
            f'<polygon class="lit" style="animation-delay:{week * 0.28 - 8:.2f}s" points="{top}" fill="#fff"/>')
    title = f"The last {WEEKS} weeks of GitHub contributions, drawn as raised yellow paving blocks. Taller means busier."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{title}"><title>{title}</title>'
            "<style>.lit{opacity:0;animation:lit 8s linear infinite}@keyframes lit{0%{opacity:.8}14%,100%{opacity:0}}"
            "@media(prefers-reduced-motion:reduce){.lit{animation:none}}</style>"
            f'<rect width="{W}" height="{H}" rx="20" fill="#1B3FA0"/>{"".join(body)}</svg>\n')


if __name__ == "__main__":
    with urllib.request.urlopen(f"https://github.com/users/{USER}/contributions", timeout=20) as page:
        days = parse(page.read().decode())
    OUT.write_text(draw(days), encoding="utf-8")
    print(f"Drew {len(days)} days, {sum(1 for d in days if d[2])} active.")
