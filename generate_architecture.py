import argparse
import html
import os
import re
import urllib.request

W, H = 1280, 640

CX0, CX1 = 455, 825
CY0, CY1 = 230, 410

NW, NH = 340, 124
L = 40
R = W - 40 - NW

rows = [90, 240, 400, 550]
exits = [275, 305, 335, 365]
bends_l = [430, 405, 405, 430]

themes = {
    "light": dict(
        bg="#f6f1e7",
        ink="#1c1917",
        mute="#6b625a",
        rule="#ddd2bf",
        accent="#b8541f",
        panel="#fffaf2",
        csub="#ddd2bf",
        cfill="#1c1917",
        ctext="#f6f1e7",
    ),
    "dark": dict(
        bg="#13110f",
        ink="#f4ede2",
        mute="#a39887",
        rule="#332d28",
        accent="#e0793f",
        panel="#1b1815",
        csub="#a39887",
        cfill="#2b2622",
        ctext="#f4ede2",
    ),
}

left = [
    ("Languages", "TypeScript · JavaScript · Go · C++", ["ts", "js", "go", "cpp"]),
    ("Frontend", "React · Next.js · Tailwind · Bootstrap", ["react", "nextjs", "tailwind", "bootstrap"]),
    ("Backend Engineering", "NestJS · Node.js · Express · Go", ["nestjs", "nodejs", "express", "go"]),
    ("State & Testing", "Zustand · Jotai · TanStack · Jest", ["react", "ts", "jest"]),
]

right = [
    ("Solution Architecture", "OOP · Data Structures · REST · RBAC", ["@bp"]),
    ("AI / Integration", "RAG · Gemini · Chatbot Workflows", ["firebase", "ts"]),
    ("Databases", "MySQL · MongoDB · Firebase", ["mysql", "mongodb", "firebase"]),
    ("Tools & Workflow", "VS Code · Git · GitHub · Cursor", ["vscode", "git", "github"]),
]


def load_icon_svg(name: str, theme: str, icons_dir: str | None) -> str:
    """Load an icon SVG from a local directory or fetch it from skillicons.dev."""
    if icons_dir:
        for candidate in (f"{name}-{theme}.svg", f"{name}.svg"):
            path = os.path.join(icons_dir, candidate)
            if os.path.isfile(path):
                with open(path, encoding="utf-8") as f:
                    return f.read()

    url = f"https://skillicons.dev/icons?i={name}&theme={theme}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8")


def icon(name: str, x: float, y: float, size: int, theme: str, icons_dir: str | None, uid: int) -> str:
    src = load_icon_svg(name, theme, icons_dir)

    match = re.search(
        r'<g transform="translate\(0, 0\)">\s*(<svg.*</svg>)\s*</g>',
        src,
        re.S,
    )
    if not match:
        raise ValueError(f"Invalid SVG structure for icon: {name}")

    prefix = f"{name}-{uid}"
    inner = match.group(1)
    inner = re.sub(r'id="([^"]+)"', rf'id="{prefix}-\1"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', rf'url(#{prefix}-\1)', inner)
    inner = re.sub(r'href="#([^"]+)"', rf'href="#{prefix}-\1"', inner)

    return re.sub(
        r"<svg[^>]*>",
        f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 256 256" fill="none">',
        inner,
        count=1,
    )


def blueprint(x: float, y: float, size: int, c: dict) -> str:
    s = size / 28
    return (
        f'<g transform="translate({x} {y}) scale({s})">'
        f'<rect width="28" height="28" rx="6.5" fill="{c["cfill"]}"/>'
        f'<rect x="6" y="6" width="16" height="4" rx="1" fill="{c["accent"]}"/>'
        f'<rect x="6" y="12" width="7" height="10" rx="1" fill="none" stroke="{c["ctext"]}" stroke-width="1.5"/>'
        f'<rect x="15" y="12" width="7" height="10" rx="1" fill="none" stroke="{c["ctext"]}" stroke-width="1.5"/>'
        f"</g>"
    )


def route(sx: float, sy: float, bx: float, ex: float, ey: float, r: float = 12) -> str:
    if sy == ey:
        return f"M{sx} {sy} H{ex}"

    d1 = -1 if bx < sx else 1
    dv = -1 if ey < sy else 1
    d2 = -1 if ex < bx else 1

    return (
        f"M{sx} {sy} H{bx - d1 * r} "
        f"Q{bx} {sy} {bx} {sy + dv * r} "
        f"V{ey - dv * r} "
        f"Q{bx} {ey} {bx + d2 * r} {ey} "
        f"H{ex}"
    )


def build_svg(theme_name: str, c: dict, icons_dir: str | None) -> str:
    uid_counter = 0

    def render_node(x: float, y: float, title: str, sub: str, logos: list[str]) -> str:
        nonlocal uid_counter
        tiles = []
        for i, n in enumerate(logos):
            tx = x + 20 + i * 36
            ty = y - 46
            if n == "@bp":
                tiles.append(blueprint(tx, ty, 30, c))
            else:
                uid_counter += 1
                tiles.append(icon(n, tx, ty, 30, theme_name, icons_dir, uid_counter))

        safe_title = html.escape(title)
        safe_sub = html.escape(sub)
        return f"""
    <g>
      <rect x="{x}" y="{y - NH / 2}" width="{NW}" height="{NH}"
        rx="12" fill="{c['panel']}" stroke="{c['rule']}"/>
      {"".join(tiles)}
      <text x="{x + 20}" y="{y + 16}" class="s"
        font-size="26" fill="{c['ink']}">{safe_title}</text>
      <text x="{x + 20}" y="{y + 42}" class="m"
        font-size="15" fill="{c['mute']}">{safe_sub}</text>
    </g>"""

    paths = []
    nodes = []

    for i, (yc, n) in enumerate(zip(rows, left)):
        paths.append(route(CX0, exits[i], bends_l[i], L + NW, yc))
        nodes.append(render_node(L, yc, *n))

    for i, (yc, n) in enumerate(zip(rows, right)):
        paths.append(route(CX1, exits[i], W - bends_l[i], R, yc))
        nodes.append(render_node(R, yc, *n))

    wires = "".join(
        f"""
        <path d="{d}" fill="none"
          stroke="{c['rule']}" stroke-width="2"/>
        <path class="flow" d="{d}" fill="none"
          stroke="{c['accent']}" stroke-width="2"
          stroke-dasharray="4 14" opacity=".55"/>
        <circle class="pkt" r="4.5" fill="{c['accent']}">
          <animateMotion dur="2.8s"
            begin="-{i * 0.35:.2f}s"
            repeatCount="indefinite" path="{d}"/>
        </circle>"""
        for i, d in enumerate(paths)
    )

    ports = "".join(
        f"""
        <circle cx="{L + NW}" cy="{y}" r="4"
          fill="{c['bg']}" stroke="{c['accent']}" stroke-width="2"/>
        <circle cx="{R}" cy="{y}" r="4"
          fill="{c['bg']}" stroke="{c['accent']}" stroke-width="2"/>"""
        for y in rows
    )

    cx = (CX0 + CX1) // 2
    cy = (CY0 + CY1) // 2

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
      xmlns:xlink="http://www.w3.org/1999/xlink"
      width="{W}" height="{H}"
      viewBox="0 0 {W} {H}"
      role="img"
      aria-label="Majba's Full Stack Developer Technology Architecture">

      <style>
        .s {{
          font-family: Georgia, 'Iowan Old Style',
          'Times New Roman', serif;
        }}

        .m {{
          font-family: ui-monospace, SFMono-Regular,
          Menlo, Consolas, monospace;
        }}

        .flow {{
          animation: flow 1.2s linear infinite;
        }}

        .halo {{
          animation: halo 3s ease-in-out infinite;
          transform-origin: {cx}px {cy}px;
        }}

        @keyframes flow {{
          to {{ stroke-dashoffset: -18; }}
        }}

        @keyframes halo {{
          0%,100% {{ opacity: .15; transform: scale(1); }}
          50% {{ opacity: .45; transform: scale(1.035); }}
        }}

        @media (prefers-reduced-motion: reduce) {{
          .flow,.halo {{ animation: none; }}
          .pkt {{ display: none; }}
        }}
      </style>

      <defs>
        <pattern id="g" width="24" height="24"
          patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="1" fill="{c['rule']}"/>
        </pattern>
      </defs>

      <rect width="{W}" height="{H}" rx="16" fill="{c['bg']}"/>
      <rect width="{W}" height="{H}" rx="16" fill="url(#g)" opacity=".7"/>

      {wires}
      {ports}
      {"".join(nodes)}

      <rect class="halo"
        x="{CX0 - 10}" y="{CY0 - 10}"
        width="{CX1 - CX0 + 20}" height="{CY1 - CY0 + 20}"
        rx="20" fill="none"
        stroke="{c['accent']}" stroke-width="1.5"/>

      <rect x="{CX0}" y="{CY0}"
        width="{CX1 - CX0}" height="{CY1 - CY0}"
        rx="16" fill="{c['cfill']}"/>

      <text x="{cx}" y="{CY0 + 46}"
        text-anchor="middle" class="m"
        font-size="14" letter-spacing="2"
        fill="{c['accent']}">KAZI ZIAUR RAHMAN MAJBA</text>

      <text x="{cx}" y="{CY0 + 100}"
        text-anchor="middle" class="s"
        font-size="42" fill="{c['ctext']}">
        Full Stack Developer
      </text>

      <text x="{cx}" y="{CY0 + 136}"
        text-anchor="middle" class="m"
        font-size="15" letter-spacing="3"
        fill="{c['csub']}">
        SOFTWARE ENGINEER
      </text>

    </svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate light/dark architecture SVGs.")
    parser.add_argument("out", nargs="?", default="assets", help="Output directory (default: assets)")
    parser.add_argument("icons", nargs="?", default=None, help="Optional local icons directory")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    for name, c in themes.items():
        svg = build_svg(name, c, args.icons)
        out_path = os.path.join(args.out, f"architect-{name}.svg")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
