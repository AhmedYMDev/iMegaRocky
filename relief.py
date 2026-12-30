"""Draws the last year of GitHub contributions as a relief. Reads the GraphQL answer on stdin."""
import json
import sys

THEMES = {
    "light": dict(text="#1f2328", muted="#59636e", flat=("#e6eaef", "#d3d9e0", "#dce1e7"),
                  bar=("#f0a35e", "#b9561b", "#d9752f")),
    "dark": dict(text="#f0f3f6", muted="#9198a1", flat=("#262c36", "#171b22", "#1e232b"),
                 bar=("#ffc078", "#b4531a", "#e27c35")),
}


def height(count):
    # Square root keeps one very busy day from flattening all the others.
    return 2 if count == 0 else 10 + 19 * count ** 0.5


def bar(week, day, count, theme):
    x, y = 40 + 15 * week + 9 * day, 330 - 4 * week + 5.5 * day
    wx, wy, dx, dy, h = 13, -3.5, 7.6, 4.6, height(count)
    top, left, front = theme["bar" if count else "flat"]
    # Weeks go up to the right, days come toward the viewer.
    a, b, c, d = (x, y), (x + wx, y + wy), (x + wx + dx, y + wy + dy), (x + dx, y + dy)

    def face(points, fill):
        return f'<path fill="{fill}" d="M' + "L".join(f"{px:.1f} {py:.1f}" for px, py in points) + 'Z"/>'

    def up(p):
        return p[0], p[1] - h

    faces = face([up(a), up(d), d, a], left) + face([up(d), up(c), c, d], front) + face([up(a), up(b), up(c), up(d)], top)
    if not count:
        return faces
    return f'<g class="b" style="transform-origin:{x:.0f}px {y + dy:.0f}px;animation-delay:{week * 14}ms">{faces}</g>'


def draw(calendar, theme):
    total = calendar["totalContributions"]
    bars = []
    for w in range(len(calendar["weeks"]) - 1, -1, -1):  # far to near
        for i, day in enumerate(calendar["weeks"][w]["contributionDays"]):
            if day["contributionCount"]:
                bars.append(bar(w, i, 0, theme))  # floor under the bar while it grows
            bars.append(bar(w, i, day["contributionCount"], theme))
    font = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif\""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 400" role="img" {font}>'
        f"<title>Ahmed Yassine Metkoul, {total} contributions in the last year</title>"
        "<style>.b{animation:up .7s cubic-bezier(.2,.8,.2,1) backwards}@keyframes up{from{transform:scaleY(0)}}"
        "@media (prefers-reduced-motion:reduce){.b{animation:none}}</style>"
        f'<text x="40" y="66" font-size="42" font-weight="600" letter-spacing="-.8" fill="{theme["text"]}">Ahmed Yassine Metkoul</text>'
        f'<text x="40" y="102" font-size="20" fill="{theme["muted"]}">Deep learning, data pipelines and a bit of VR</text>'
        + "".join(bars)
        + f'<text x="900" y="350" font-size="15" text-anchor="end" fill="{theme["muted"]}">'
        f'<tspan fill="{theme["text"]}" font-weight="600">{total}</tspan> contributions in the last year, one bar per active day</text></svg>\n'
    )


if __name__ == "__main__":
    calendar = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d["contributionCount"] for w in calendar["weeks"] for d in w["contributionDays"]]
    assert sum(days) == calendar["totalContributions"], "incomplete calendar"
    for name, theme in THEMES.items():
        with open(f"relief-{name}.svg", "w", encoding="utf-8") as f:
            f.write(draw(calendar, theme))
