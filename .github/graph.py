import json
import os
import subprocess
from datetime import date, datetime, timezone

SHADES = {"NONE": .09, "FIRST_QUARTILE": .32, "SECOND_QUARTILE": .52, "THIRD_QUARTILE": .75, "FOURTH_QUARTILE": 1}
QUERY = """query($from: DateTime!, $to: DateTime!) { user(login: "ilyopp") { contributionsCollection(from: $from, to: $to) {
contributionCalendar { totalContributions weeks { contributionDays { date weekday contributionCount contributionLevel } } } } } }"""
STYLE = """text{font-family:ui-monospace,'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace;font-size:13px}
@keyframes in{from{opacity:0}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}"""
STEP = 13.75


def fetch(year):
    command = ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"from={year}-01-01T00:00:00Z", "-f", f"to={year}-12-31T23:59:59Z"]
    data = json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout)
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def draw(calendar, today, ink, muted):
    def square(x, y, shade):
        return f'<rect x="{x:.2f}" y="{y:.2f}" width="10.75" height="10.75" rx="2.5" fill="{ink}" fill-opacity="{shade}"/>'

    def label(x, y, text):
        return f'<text x="{x:.2f}" y="{y:.2f}" fill="{muted}">{text}</text>'

    total = calendar["totalContributions"]
    title = f"{total:,} contribution{'' if total == 1 else 's'} in {today.year}"
    parts = [label(44, 113 + row * STEP, name) for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri"))]
    for column, week in enumerate(calendar["weeks"]):
        x = 88 + column * STEP
        squares = ""
        for day in week["contributionDays"]:
            when = date.fromisoformat(day["date"])
            if when.year != today.year:
                continue
            if when.day == 1:
                parts.append(label(x + (STEP if day["weekday"] and when.month > 1 else 0), 92, when.strftime("%b")))
            squares += square(x, 104 + day["weekday"] * STEP, SHADES[day["contributionLevel"]] if when <= today else .04)
        parts.append(f'<g style="animation:in .4s {column * .018:.2f}s backwards">{squares}</g>')
    parts += [square(696 + i * STEP, 217, shade) for i, shade in enumerate(SHADES.values())]
    parts += [label(656, 227, "Less"), label(771, 227, "More")]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="846" height="250" viewBox="0 0 846 250" role="img" aria-label="{title}"><style>{STYLE}</style>'
            f'<text x="44" y="50" style="font-size:22px;font-weight:700" fill="{ink}">{title}</text>{"".join(parts)}</svg>\n')


def main():
    today = datetime.now(timezone.utc).date()
    calendar = fetch(today.year)
    folder = os.path.join(os.path.dirname(__file__), "..", "assets")
    for theme, ink, muted in (("dark", "#fff", "#a3a3a3"), ("light", "#1f2328", "#59636e")):
        with open(os.path.join(folder, f"graph-{theme}.svg"), "w") as file:
            file.write(draw(calendar, today, ink, muted))


if __name__ == "__main__":
    main()
