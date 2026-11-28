
import re
import sys
import os

out, icons = sys.argv[1], sys.argv[2]


def icon(name, x, y, size):
    path = os.path.join(icons, f"{name}.svg")

    with open(path, encoding="utf-8") as f:
        src = f.read()

    match = re.search(
        r'<g transform="translate\(0, 0\)">\s*(<svg.*</svg>)\s*</g>',
        src,
        re.S
    )

    if not match:
        raise ValueError(f"Invalid SVG structure: {name}")

    inner = match.group(1)
    inner = re.sub(r'id="([^"]+)"', rf'id="{name}-\1"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', rf'url(#{name}-\1)', inner)
    inner = re.sub(r'href="#([^"]+)"', rf'href="#{name}-\1"', inner)

    return re.sub(
        r'<svg[^>]*>',
        f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 256 256" fill="none">',
        inner,
        count=1
    )


def blueprint(x, y, size, c):
    s = size / 28

    return (
        f'<g transform="translate({x} {y}) scale({s})">'
        f'<rect width="28" height="28" rx="6.5" fill="{c["cfill"]}"/>'
        f'<rect x="6" y="6" width="16" height="4" rx="1" fill="{c["accent"]}"/>'
        f'<rect x="6" y="12" width="7" height="10" rx="1" fill="none" stroke="{c["ctext"]}" stroke-width="1.5"/>'
        f'<rect x="15" y="12" width="7" height="10" rx="1" fill="none" stroke="{c["ctext"]}" stroke-width="1.5"/>'
        f'</g>'
    )


themes = {
    "light": dict(
        bg="#f6f1e7", ink="#1c1917", mute="#6b625a",
        rule="#ddd2bf", accent="#b8541f", panel="#fffaf2",
        csub="#ddd2bf", cfill="#1c1917", ctext="#f6f1e7"
    ),
    "dark": dict(
        bg="#13110f", ink="#f4ede2", mute="#a39887",
        rule="#332d28", accent="#e0793f", panel="#1b1815",
        csub="#a39887", cfill="#2b2622", ctext="#f4ede2"
    ),
}

W, H = 1280, 640

CX0, CX1 = 455, 825
CY0, CY1 = 230, 410

NW, NH = 340, 124
L = 40
R = W - 40 - NW

rows = [90, 240, 400, 550]
exits = [275, 305, 335, 365]
bends_l = [430, 405, 405, 430]

left = [
    ("Solution Architecture", "system design · API design", ["@bp"]),
    ("Frontend", "React · Next.js · TypeScript", ["react", "nextjs", "ts"]),
    ("Backend Engineering", "NestJS · Node.js · Express", ["nestjs", "nodejs", "express"]),
    ("DevOps & Deployment", "Docker · CI/CD · Git", ["docker", "git", "githubactions"]),
]

right = [
    ("AI / Integration", "RAG · LLM · API Integration", ["py", "firebase"]),
    ("Backend Architecture", "REST API · Authentication", ["nestjs", "express"]),
    ("Databases", "PostgreSQL · MySQL · MongoDB", ["postgres", "mysql", "mongodb"]),
    ("Tools & Workflow", "VS Code · Figma · GitHub", ["vscode", "figma", "github"]),
]


def route(sx, sy, bx, ex, ey, r=12):
    if sy == ey:
        return f"M{sx} {sy} H{ex}"

    d1 = -1 if bx < sx else 1
    dv = -1 if ey < sy else 1
    d2 = -1 if ex < bx else 1

    return (
        f"M{sx} {sy} H{bx - d1*r} "
        f"Q{bx} {sy} {bx} {sy + dv*r} "
        f"V{ey - dv*r} "
        f"Q{bx} {ey} {bx + d2*r} {ey} "
        f"H{ex}"
    )


def node(x, y, title, sub, logos, c):
    tiles = "".join(
        blueprint(x + 20 + i * 36, y - 46, 30, c)
        if n == "@bp"
        else icon(n, x + 20 + i * 36, y - 46, 30)
        for i, n in enumerate(logos)
    )

    return f'''
    <g>
      <rect x="{x}" y="{y-NH/2}" width="{NW}" height="{NH}"
        rx="12" fill="{c['panel']}" stroke="{c['rule']}"/>
      {tiles}
      <text x="{x+20}" y="{y+16}" class="s"
        font-size="26" fill="{c['ink']}">{title}</text>
      <text x="{x+20}" y="{y+42}" class="m"
        font-size="15" fill="{c['mute']}">{sub}</text>
    </g>
    '''


os.makedirs(out, exist_ok=True)

for name, c in themes.items():

    paths = []
    nodes = []

    for i, (yc, n) in enumerate(zip(rows, left)):
        paths.append(route(CX0, exits[i], bends_l[i], L + NW, yc))
        nodes.append(node(L, yc, *n, c))

    for i, (yc, n) in enumerate(zip(rows, right)):
        paths.append(route(CX1, exits[i], W - bends_l[i], R, yc))
        nodes.append(node(R, yc, *n, c))

    wires = ""

    for i, d in enumerate(paths):
        wires += f'''
        <path d="{d}" fill="none"
          stroke="{c['rule']}" stroke-width="2"/>

        <path class="flow" d="{d}" fill="none"
          stroke="{c['accent']}" stroke-width="2"
          stroke-dasharray="4 14" opacity=".55"/>

        <circle class="pkt" r="4.5" fill="{c['accent']}">
          <animateMotion dur="2.8s"
            begin="-{i*0.35:.2f}s"
            repeatCount="indefinite" path="{d}"/>
        </circle>
        '''

    ports = "".join(
        f'''
        <circle cx="{L+NW}" cy="{y}" r="4"
          fill="{c['bg']}" stroke="{c['accent']}" stroke-width="2"/>
        <circle cx="{R}" cy="{y}" r="4"
          fill="{c['bg']}" stroke="{c['accent']}" stroke-width="2"/>
        '''
        for y in rows
    )

    cx = (CX0 + CX1) // 2
    cy = (CY0 + CY1) // 2

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg"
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

      <rect width="{W}" height="{H}"
        fill="url(#g)" opacity=".7"/>

      {wires}
      {ports}
      {''.join(nodes)}

      <rect class="halo"
        x="{CX0-10}" y="{CY0-10}"
        width="{CX1-CX0+20}" height="{CY1-CY0+20}"
        rx="20" fill="none"
        stroke="{c['accent']}" stroke-width="1.5"/>

      <rect x="{CX0}" y="{CY0}"
        width="{CX1-CX0}" height="{CY1-CY0}"
        rx="16" fill="{c['cfill']}"/>

      <text x="{cx}" y="{CY0+46}"
        text-anchor="middle" class="m"
        font-size="14" letter-spacing="2"
        fill="{c['accent']}">KAZI ZIAUR RAHMAN MAJBA</text>

      <text x="{cx}" y="{CY0+100}"
        text-anchor="middle" class="s"
        font-size="42" fill="{c['ctext']}">
        Full Stack Developer
      </text>

      <text x="{cx}" y="{CY0+136}"
        text-anchor="middle" class="m"
        font-size="15" letter-spacing="3"
        fill="{c['csub']}">
        SOFTWARE ENGINEER
      </text>

    </svg>
    '''

    with open(
        os.path.join(out, f"architect-{name}.svg"),
        "w",
        encoding="utf-8"
    ) as f:
        f.write(svg)

    print(f"Generated architect-{name}.svg")
