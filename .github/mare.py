"""Desenha a atividade pública dos últimos 60 dias como ondas de luz."""

import json
import math
import sys
from pathlib import Path
from xml.etree import ElementTree


def wave(heights, depth):
    # Interpolação cúbica com tangentes horizontais nas cristas e nos vales.
    coords = []
    for day, h in enumerate(heights):
        x = 46 + day * 16
        shift = math.sin(day / 4 + depth * 5) * depth * 11
        y = 175 - h * (1 - depth * 0.68) + depth * 10 + shift
        coords.append((x, y))
    segments = [f"M{coords[0][0]} {coords[0][1]:.2f}"]
    for (x, y), (u, v) in zip(coords, coords[1:]):
        segments.append(f"C{x+8} {y:.2f} {u-8} {v:.2f} {u} {v:.2f}")
    return "".join(segments)


def render(counts):
    peak = max(max(counts), 1)
    heights = [106 * math.log1p(n) / math.log1p(peak) for n in counts]
    total = sum(counts)
    label = f"{total} " + ("contribuição" if total == 1 else "contribuições")
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1036" height="228" viewBox="0 0 1036 228" role="img">
<title>{label} nos últimos 60 dias</title>
<desc>Contribuições diárias, da mais antiga à mais recente. Altura em escala logarítmica. {', '.join(map(str, counts))}.</desc>
<defs>
  <linearGradient id="night" x2="1" y2=".22"><stop stop-color="#031027"/><stop offset=".56" stop-color="#091331"/><stop offset="1" stop-color="#161333"/></linearGradient>
  <linearGradient id="light"><stop stop-color="#56f4e4"/><stop offset=".38" stop-color="#49c6ff"/><stop offset=".7" stop-color="#a69cff"/><stop offset="1" stop-color="#ffafac"/></linearGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>
</defs>
<style>
@media (prefers-reduced-motion:no-preference){{
  .flow{{animation: current 15s linear infinite}}
  @keyframes current{{to{{stroke-dashoffset:-1200}}}}
}}
</style>
<rect width="1036" height="228" rx="18" fill="url(#night)"/>
<g font-family="Segoe UI,Arial,sans-serif">
  <text x="44" y="49" fill="#edf8ff" font-size="28" font-weight="600">{label}</text>
  <text x="992" y="48" text-anchor="end" fill="#bad5ea" font-size="21" letter-spacing="1">Últimos 60 dias</text>
</g>
<g fill="none" stroke="url(#light)">"""]
    for i in range(24, 0, -1):
        svg.append(f'<path d="{wave(heights, i / 24)}" stroke-opacity=".18" stroke-width=".9"/>')
    contour = wave(heights, 0)
    svg.extend([
        f'<path d="{contour}" stroke-width="6" opacity=".72" filter="url(#glow)"/>',
        f'<path d="{contour}" stroke-width="2.3"/>',
        f'<path d="{contour}" class="flow" pathLength="1200" stroke="#fff" stroke-linecap="round" stroke-width="2.7" stroke-dasharray="24 376"/>',
        '</g>',
    ])
    for day, height in enumerate(heights):
        x, y = 46 + 16 * day, 175 - height
        if counts[day]:
            svg.append(f'<circle cx="{x}" cy="{y:.2f}" r="2.9" fill="#defdff"/>')
        svg.append(f'<circle cx="{x}" cy="206" r="1.4" fill="#7590bd" opacity=".58"/>')
    svg.append('</svg>')
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    weeks = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]][-60:]
    if len(days) != 60 or len({day["date"] for day in days}) != 60:
        raise ValueError("Calendário incompleto")
    chart = render([day["contributionCount"] for day in days])
    ElementTree.fromstring(chart)
    Path(sys.argv[1]).write_text(chart, encoding="utf-8")
