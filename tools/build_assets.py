"""Build every static SVG used by the profile README.

Run:  python tools/build_assets.py
Output: assets/banner, assets/illustrations, assets/projects, assets/icons

All drawings come from code and the shared tokens in `theme.py`, so the visual language
stays consistent and any change (copy, colour, order) is one edit plus one re-run.
Illustrations are concept diagrams; they do not carry measured data.
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import theme as T  # noqa: E402
from theme import BLUE, CHARCOAL, CYAN, LINE, MONO, MUTED, NAVY, PANEL, TEXT, VIOLET, VOID, esc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def write(rel: str, body: str) -> None:
    """Write one SVG under assets/ (creating folders)."""
    path = ASSETS / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def text_w(label: str, size: float, k: float = 0.6) -> float:
    """Conservative width estimate (covers wide fallback fonts such as DejaVu)."""
    return len(label) * size * k


# --------------------------------------------------------------------------- chips
def chip(x: float, y: float, label: str, *, size: int = 14, stroke: str = BLUE, fill: str = PANEL, mono: bool = False) -> tuple[str, float]:
    """A rounded chip at (x, y) (top-left). Returns (svg, width)."""
    k = 0.62 if mono else 0.54
    w = text_w(label, size, k) + 26
    fam = f' font-family="{MONO}"' if mono else ""
    svg = (
        f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="30" rx="15" fill="{fill}" stroke="{stroke}" stroke-opacity="0.55"/>'
        f'<text x="{x + w / 2:.0f}" y="{y + 20:.0f}" font-size="{size}" text-anchor="middle" fill="{TEXT}"{fam}>{esc(label)}</text>'
    )
    return svg, w


def flow_chips(x: float, y: float, max_w: float, labels: list[str], *, gap: int = 10, row_h: int = 40, **kw) -> tuple[str, float]:
    """Lay chips out left-to-right, wrapping at max_w. Returns (svg, bottom_y)."""
    out, cx, cy = [], 0.0, y
    for label in labels:
        _, w = chip(0, 0, label, **kw)
        if cx and cx + w > max_w:
            cx, cy = 0.0, cy + row_h
        svg, _ = chip(x + cx, cy, label, **kw)
        out.append(svg)
        cx += w + gap
    return "".join(out), cy + 30


# --------------------------------------------------------------------------- neural mesh
def mesh(u: str, x0: float, x1: float, y0: float, y1: float, counts: list[int], seed: int, *, halos: bool = True, edge_opacity: float = 0.16) -> str:
    """Layered neural-network drawing with one highlighted signal path."""
    rnd = random.Random(seed)
    biggest = max(counts)
    layers: list[list[tuple[float, float]]] = []
    for i, c in enumerate(counts):
        x = x0 + (x1 - x0) * i / (len(counts) - 1)
        span = (y1 - y0) * (0.5 + 0.5 * c / biggest)
        top = (y0 + y1) / 2 - span / 2
        layers.append([(x + rnd.uniform(-9, 9), top + span * (j + 0.5) / c + rnd.uniform(-10, 10)) for j in range(c)])
    out = []
    for a, b in zip(layers, layers[1:]):
        for (xa, ya) in a:
            for (xb, yb) in b:
                out.append(f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}" stroke="{BLUE}" stroke-opacity="{edge_opacity}" stroke-width="1"/>')
    path_idx = [rnd.randrange(len(layer)) for layer in layers]
    pts = " ".join(f"{layers[i][k][0]:.1f},{layers[i][k][1]:.1f}" for i, k in enumerate(path_idx))
    out.append(f'<polyline points="{pts}" fill="none" stroke="url(#{u}-accent)" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" filter="url(#{u}-glow)" opacity="0.95"/>')
    for i, layer in enumerate(layers):
        for k, (x, y) in enumerate(layer):
            on_path = path_idx[i] == k
            if on_path and halos:
                dur = 3 + (i % 3)
                out.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="26" fill="url(#{u}-halo)">'
                    f'<animate attributeName="opacity" values="0.35;0.9;0.35" dur="{dur}s" repeatCount="indefinite"/></circle>'
                )
            out.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6.5 if on_path else 4.6}" '
                f'fill="{CYAN if on_path else NAVY}" stroke="{CYAN if (i + k) % 2 else BLUE}" stroke-width="1.5"/>'
            )
    return "\n".join(out)


# --------------------------------------------------------------------------- banner
def hero() -> None:
    """Main banner."""
    w, h, u = 1280, 440, "hero"
    s = [T.svg_open(w, h, "Sankara Rao, AI Engineer", "Generative AI, agentic systems, enterprise AI and backend engineering"), T.common_defs(u), T.panel(w, h, u, 24)]
    s.append(
        f'<defs><clipPath id="{u}-clip"><rect width="{w}" height="{h}" rx="24"/></clipPath>'
        f'<pattern id="{u}-dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{LINE}"/></pattern>'
        f'<linearGradient id="{u}-fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff"/><stop offset="0.75" stop-color="#000"/></linearGradient>'
        f'<mask id="{u}-m"><rect width="{w}" height="{h}" fill="url(#{u}-fade)"/></mask>'
        f'<radialGradient id="{u}-violet" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0.24"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient></defs>'
    )
    s.append(f'<g clip-path="url(#{u}-clip)">')
    s.append(f'<rect width="{w}" height="{h}" fill="url(#{u}-dots)" mask="url(#{u}-m)"/>')
    s.append(f'<circle cx="1010" cy="220" r="360" fill="url(#{u}-violet)"/>')
    s.append(mesh(u, 790, 1228, 70, 372, [4, 6, 7, 5, 3], seed=11))
    s.append("</g>")
    s.append(f'<text x="64" y="92" font-size="17" letter-spacing="4" fill="{CYAN}" font-family="{MONO}">AI ENGINEER  ·  GENERATIVE AI  ·  AGENTIC SYSTEMS</text>')
    s.append(f'<text x="62" y="186" font-size="86" font-weight="700" fill="{TEXT}">Sankara Rao</text>')
    s.append(f'<rect x="64" y="208" width="132" height="4" rx="2" fill="url(#{u}-accent)"/>')
    s.append(f'<text x="64" y="262" font-size="32" fill="#C9D8F5">I architect intelligent systems,</text>')
    s.append(f'<text x="64" y="304" font-size="32" font-weight="600" fill="url(#{u}-accent)">not just models.</text>')
    x = 64.0
    for label in ("Generative AI", "Agentic AI", "Enterprise AI", "Backend Systems"):
        svg, cw = chip(x, 336, label, size=16, mono=True)
        s.append(svg)
        x += cw + 12
    s.append(f'<text x="64" y="410" font-size="14" letter-spacing="2" fill="{MUTED}" font-family="{MONO}">GROUNDED  ·  TESTED  ·  HONEST ABOUT DATA</text>')
    s.append("</svg>\n")
    write("banner/hero.svg", "\n".join(s))


def divider() -> None:
    """Thin section divider."""
    w, h, u = 1280, 28, "dv"
    s = [T.svg_open(w, h, "Divider"), T.common_defs(u)]
    s.append(
        f'<defs><linearGradient id="{u}-line" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/>'
        f'<stop offset="0.3" stop-color="{BLUE}"/><stop offset="0.5" stop-color="{CYAN}"/><stop offset="0.7" stop-color="{VIOLET}"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient></defs>'
    )
    s.append(f'<rect x="40" y="13" width="1200" height="2" rx="1" fill="url(#{u}-line)"/>')
    s.append(f'<rect x="632" y="6" width="16" height="16" rx="3" transform="rotate(45 640 14)" fill="{NAVY}" stroke="{CYAN}" stroke-width="1.5"/>')
    s.append(f'<circle cx="640" cy="14" r="2.5" fill="{CYAN}"/>')
    s.append("</svg>\n")
    write("banner/divider.svg", "\n".join(s))


def section_header(slug: str, num: str, kicker: str, title: str) -> None:
    """Numbered section title bar."""
    w, h, u = 1280, 104, f"sh{num}"
    s = [T.svg_open(w, h, title, f"Section {num}: {kicker}"), T.common_defs(u), T.panel(w, h, u, 18)]
    s.append(f'<rect x="0" y="24" width="5" height="56" rx="2.5" fill="url(#{u}-accent-v)"/>')
    s.append(f'<text x="44" y="38" font-size="13" letter-spacing="4" fill="{CYAN}" font-family="{MONO}">{num}  /  {esc(kicker)}</text>')
    s.append(f'<text x="44" y="82" font-size="38" font-weight="700" fill="{TEXT}">{esc(title)}</text>')
    s.append(mesh(u, 1000, 1236, 22, 82, [2, 3, 3, 2], seed=int(num) * 7, halos=False, edge_opacity=0.22))
    s.append("</svg>\n")
    write(f"banner/section-{slug}.svg", "\n".join(s))


def signature() -> None:
    """Closing signature."""
    w, h, u = 1280, 210, "sig"
    s = [T.svg_open(w, h, "Sankara Rao signature"), T.common_defs(u), T.panel(w, h, u, 22)]
    s.append(mesh(u, 60, 380, 30, 180, [3, 4, 3, 2], seed=5, halos=False, edge_opacity=0.2))
    s.append(mesh(u, 900, 1220, 30, 180, [2, 3, 4, 3], seed=9, halos=False, edge_opacity=0.2))
    s.append(f'<text x="640" y="104" font-size="62" font-style="italic" text-anchor="middle" fill="url(#{u}-accent)" font-family="\'Palatino Linotype\',Palatino,Georgia,serif">Sankara Rao</text>')
    s.append(f'<rect x="540" y="124" width="200" height="2" rx="1" fill="url(#{u}-accent)"/>')
    s.append(f'<text x="640" y="162" font-size="17" letter-spacing="3" text-anchor="middle" fill="{MUTED}" font-family="{MONO}">BUILD INTELLIGENT SYSTEMS. SHIP THEM RESPONSIBLY.</text>')
    s.append("</svg>\n")
    write("banner/signature.svg", "\n".join(s))


# --------------------------------------------------------------------------- icons (48 x 48 grid)
def icon_doc() -> str:
    return (
        f'<path d="M12 5h17l9 9v29H12z" fill="none" stroke="{CYAN}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="M29 5v9h9" fill="none" stroke="{CYAN}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="M18 22h14M18 28h10" stroke="{BLUE}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M18 36l4 4 8-9" fill="none" stroke="{VIOLET}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def icon_agents() -> str:
    pts = [(24, 6), (41, 17), (37, 38), (11, 38), (7, 17)]
    lines = "".join(f'<line x1="24" y1="24" x2="{x}" y2="{y}" stroke="{BLUE}" stroke-width="1.8"/>' for x, y in pts)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="{NAVY}" stroke="{CYAN}" stroke-width="2"/>' for x, y in pts)
    return lines + f'<circle cx="24" cy="24" r="7" fill="{CYAN}"/>' + dots


def icon_backend() -> str:
    rows = "".join(
        f'<rect x="7" y="{y}" width="34" height="9" rx="2.5" fill="none" stroke="{CYAN if i != 1 else BLUE}" stroke-width="2.2"/>'
        f'<circle cx="13" cy="{y + 4.5}" r="1.6" fill="{VIOLET}"/><path d="M19 {y + 4.5}h14" stroke="{MUTED}" stroke-width="1.8" stroke-linecap="round"/>'
        for i, y in enumerate((7, 19, 31))
    )
    return rows


def icon_forecast() -> str:
    return (
        f'<path d="M7 7v34h34" fill="none" stroke="{MUTED}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<polyline points="11,32 18,25 24,28 31,17" fill="none" stroke="{CYAN}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<polyline points="31,17 41,10" fill="none" stroke="{VIOLET}" stroke-width="2.6" stroke-dasharray="3 4" stroke-linecap="round"/>'
        f'<circle cx="31" cy="17" r="3" fill="{CYAN}"/>'
    )


def icon_vision() -> str:
    c = f'stroke="{CYAN}" stroke-width="2.6" fill="none" stroke-linecap="round"'
    return (
        f'<path d="M6 16V8a2 2 0 0 1 2-2h8M32 6h8a2 2 0 0 1 2 2v8M42 32v8a2 2 0 0 1-2 2h-8M16 42H8a2 2 0 0 1-2-2v-8" {c}/>'
        f'<circle cx="24" cy="24" r="8" fill="none" stroke="{BLUE}" stroke-width="2.4"/><circle cx="24" cy="24" r="3" fill="{VIOLET}"/>'
    )


def icon_automation() -> str:
    return (
        f'<path d="M38 20a14 14 0 0 0-25-5" fill="none" stroke="{CYAN}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M13 6v10h10" fill="none" stroke="{CYAN}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M10 28a14 14 0 0 0 25 5" fill="none" stroke="{BLUE}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M35 42V32H25" fill="none" stroke="{BLUE}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="24" cy="24" r="3.5" fill="{VIOLET}"/>'
    )


ICONS = {
    "document-ai": icon_doc,
    "agents": icon_agents,
    "backend": icon_backend,
    "forecasting": icon_forecast,
    "vision": icon_vision,
    "automation": icon_automation,
}


def icon_files() -> None:
    """Standalone 64 px icon tiles."""
    for name, fn in ICONS.items():
        u = f"ic-{name}"
        s = [T.svg_open(64, 64, name.replace("-", " ")), T.common_defs(u), T.panel(64, 64, u, 14), f'<g transform="translate(8 8)">{fn()}</g>', "</svg>\n"]
        write(f"icons/{name}.svg", "\n".join(s))


def button(slug: str, label: str, width: int) -> None:
    """Pill button used in the contact section."""
    h, u = 56, f"bt-{slug}"
    s = [T.svg_open(width, h, label), T.common_defs(u)]
    s.append(f'<rect x="1" y="1" width="{width - 2}" height="{h - 2}" rx="28" fill="{PANEL}" stroke="url(#{u}-accent)" stroke-width="1.6"/>')
    s.append(f'<text x="{width / 2 - 12:.0f}" y="35" font-size="17" font-weight="600" text-anchor="middle" fill="{TEXT}">{esc(label)}</text>')
    s.append(f'<path d="M{width - 44} 28h16m-6-6 6 6-6 6" fill="none" stroke="{CYAN}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append("</svg>\n")
    write(f"icons/btn-{slug}.svg", "\n".join(s))


# --------------------------------------------------------------------------- what I build / arsenal
def what_i_build() -> None:
    """Six capability cards."""
    cards = [
        ("document-ai", "Grounded Document AI", ["RAG over enterprise", "documents, with citations", "and validators."]),
        ("agents", "Agentic Workflows", ["Agents that plan, retrieve and", "act, with a person approving", "the outcome."]),
        ("backend", "Enterprise Backends", ["FastAPI services with auth,", "RBAC, streaming and typed,", "tested contracts."]),
        ("forecasting", "Forecasting & Scoring", ["Cash-flow forecasts and", "explainable credit-health", "scores, with caveats shown."]),
        ("vision", "Computer Vision Apps", ["Detection, tracking and", "risk-prediction dashboards", "on real video."]),
        ("automation", "Intelligent Automation", ["AI drafts, people decide:", "reminders, RFP answers,", "purchase orders."]),
    ]
    w, h, u = 1280, 500, "wib"
    s = [T.svg_open(w, h, "What I build", "Six capability areas"), T.common_defs(u)]
    cw, ch, gap = 384, 216, 24
    for i, (icon, title, lines) in enumerate(cards):
        x = 40 + (i % 3) * (cw + gap)
        y = 20 + (i // 3) * (ch + gap)
        s.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="18" fill="url(#{u}-bg)" stroke="{LINE}"/>')
        s.append(f'<rect x="{x}" y="{y + 28}" width="4" height="40" rx="2" fill="url(#{u}-accent-v)"/>')
        s.append(f'<g transform="translate({x + 28} {y + 26}) scale(1.15)">{ICONS[icon]()}</g>')
        s.append(f'<text x="{x + 28}" y="{y + 114}" font-size="24" font-weight="700" fill="{TEXT}">{esc(title)}</text>')
        for j, line in enumerate(lines):
            s.append(f'<text x="{x + 28}" y="{y + 144 + j * 24}" font-size="17" fill="{MUTED}">{esc(line)}</text>')
    s.append("</svg>\n")
    write("illustrations/what-i-build.svg", "\n".join(s))


ARSENAL = [
    ("GENERATIVE AI & AGENTS", ["LLM tool use", "RAG", "Hybrid retrieval", "Agent orchestration", "Guardrails & validators", "Prompt-injection defense", "LLM evaluation", "LLM provider failover"]),
    ("RETRIEVAL & DATA STORES", ["FAISS", "Pinecone", "BM25", "TF-IDF", "LangChain", "PostgreSQL", "MySQL", "SQLite"]),
    ("ML & COMPUTER VISION", ["PyTorch", "scikit-learn", "pandas", "Forecasting", "Explainable scoring", "Ranking", "YOLOv8", "OpenCV", "DeepFace"]),
    ("BACKEND & SYSTEMS", ["Python", "FastAPI", "Pydantic", "SQLAlchemy", "Alembic", "REST & SSE streaming", "JWT & RBAC", "pytest", "sqlglot"]),
    ("FRONTEND & PRODUCT", ["Next.js", "React", "TypeScript", "Tailwind CSS", "Vite", "Streamlit", "Approval-gated workflows"]),
    ("DELIVERY & OPERATIONS", ["Docker", "Docker Compose", "Hugging Face Spaces", "Vercel", "MLflow", "Browser-checked e2e tests"]),
]


def arsenal() -> None:
    """Grouped skill chips; every item appears in a repository's code or dependencies."""
    cw, gap, pad = 384, 24, 22
    layouts = []
    for title, labels in ARSENAL:
        svg, bottom = flow_chips(0, 0, cw - 2 * pad, labels, size=16)
        layouts.append((title, labels, bottom))
    row_h = [max(layouts[i][2] for i in range(r * 3, r * 3 + 3)) + 68 + 26 for r in range(2)]
    w, h, u = 1280, int(row_h[0] + row_h[1] + gap + 40), "ars"
    s = [T.svg_open(w, h, "Technical arsenal", "Skills grouped by area"), T.common_defs(u)]
    for i, (title, labels, _) in enumerate(layouts):
        r, c = divmod(i, 3)
        x = 40 + c * (cw + gap)
        y = 20 + (0 if r == 0 else row_h[0] + gap)
        s.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{row_h[r]:.0f}" rx="18" fill="url(#{u}-bg)" stroke="{LINE}"/>')
        s.append(f'<rect x="{x + pad}" y="{y + 24}" width="22" height="3" rx="1.5" fill="url(#{u}-accent)"/>')
        s.append(f'<text x="{x + pad}" y="{y + 50}" font-size="14" letter-spacing="2.5" fill="{CYAN}" font-family="{MONO}">{esc(title)}</text>')
        chips, _ = flow_chips(x + pad, y + 68, cw - 2 * pad, labels, size=16)
        s.append(chips)
    s.append("</svg>\n")
    write("illustrations/arsenal.svg", "\n".join(s))


# --------------------------------------------------------------------------- concept illustrations
def agentic_loop() -> None:
    """The grounded agent loop (design principle, not a measured system)."""
    w, h, u = 1280, 570, "loop"
    s = [T.svg_open(w, h, "The grounded agent loop", "Plan, retrieve, act, verify, respond, with a person in the loop"), T.common_defs(u), T.panel(w, h, u, 22)]
    s.append(f'<defs><marker id="{u}-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{CYAN}"/></marker></defs>')
    s.append(f'<text x="48" y="52" font-size="14" letter-spacing="4" fill="{CYAN}" font-family="{MONO}">DESIGN PRINCIPLE</text>')
    s.append(f'<text x="48" y="92" font-size="30" font-weight="700" fill="{TEXT}">The grounded agent loop</text>')
    cx, cy, R, r = 330, 340, 150, 28

    def pt(deg: float, rad: float = R) -> tuple[float, float]:
        a = math.radians(deg)
        return cx + rad * math.cos(a), cy + rad * math.sin(a)

    names = ["PLAN", "RETRIEVE", "ACT", "VERIFY", "RESPOND"]
    delta = math.degrees(2 * math.asin((r + 10) / (2 * R)))
    for i in range(5):
        a0, a1 = -90 + 72 * i + delta, -90 + 72 * (i + 1) - delta
        (x0, y0), (x1, y1) = pt(a0), pt(a1)
        s.append(f'<path d="M{x0:.1f} {y0:.1f} A{R} {R} 0 0 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{BLUE}" stroke-width="2" marker-end="url(#{u}-arr)"/>')
    for i, name in enumerate(names):
        deg = -90 + 72 * i
        x, y = pt(deg)
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 8}" fill="url(#{u}-halo)"/>')
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{NAVY}" stroke="{CYAN}" stroke-width="2"/>')
        s.append(f'<text x="{x:.1f}" y="{y + 7:.1f}" font-size="20" font-weight="700" text-anchor="middle" fill="{TEXT}" font-family="{MONO}">{i + 1}</text>')
        lx, ly = pt(deg, R + 62)
        cosv = math.cos(math.radians(deg))
        anchor = "middle" if abs(cosv) < 0.3 else ("start" if cosv > 0 else "end")
        if abs(cosv) >= 0.3:
            lx = x + (r + 14) * (1 if cosv > 0 else -1)
            ly = y + 5
        elif deg == -90:
            ly = y - r - 14
        s.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="13" letter-spacing="2.5" text-anchor="{anchor}" fill="{CYAN}" font-family="{MONO}">{name}</text>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="62" fill="none" stroke="{VIOLET}" stroke-opacity="0.7" stroke-dasharray="4 6"/>')
    s.append(f'<text x="{cx}" y="{cy - 4}" font-size="13" letter-spacing="2" text-anchor="middle" fill="{TEXT}" font-family="{MONO}">HUMAN</text>')
    s.append(f'<text x="{cx}" y="{cy + 16}" font-size="13" letter-spacing="2" text-anchor="middle" fill="{TEXT}" font-family="{MONO}">IN THE LOOP</text>')
    rows = [
        ("Plan", "Decompose the request; allow only registered, read-only tools."),
        ("Retrieve", "Pull evidence from approved sources: vectors, keywords, SQL."),
        ("Act", "Call deterministic tools. The model never does the arithmetic."),
        ("Verify", "Validators check citations, numbers and policy before output."),
        ("Respond", "Show the answer with its evidence; a person approves actions."),
    ]
    for i, (t, d) in enumerate(rows):
        y = 170 + i * 72
        s.append(f'<text x="700" y="{y}" font-size="15" fill="{CYAN}" font-family="{MONO}">0{i + 1}</text>')
        s.append(f'<text x="744" y="{y}" font-size="23" font-weight="700" fill="{TEXT}">{t}</text>')
        s.append(f'<text x="744" y="{y + 28}" font-size="16" fill="{MUTED}">{esc(d)}</text>')
        if i < 4:
            s.append(f'<rect x="700" y="{y + 46}" width="540" height="1" fill="{LINE}"/>')
    s.append("</svg>\n")
    write("illustrations/agentic-loop.svg", "\n".join(s))


def system_stack() -> None:
    """The model is one layer of six (design principle)."""
    w, h, u = 1280, 470, "stk"
    s = [T.svg_open(w, h, "The model is one layer of six", "Layered view of an enterprise AI system"), T.common_defs(u), T.panel(w, h, u, 22)]
    s.append(f'<text x="48" y="52" font-size="14" letter-spacing="4" fill="{CYAN}" font-family="{MONO}">DESIGN PRINCIPLE</text>')
    layers = [
        ("Product & UI", "Next.js · React · Streamlit", False),
        ("APIs & services", "FastAPI · streaming · auth", False),
        ("Guardrails & validators", "citations · policy · approvals", False),
        ("Reasoning", "LLMs and agents", True),
        ("Retrieval & memory", "vector · keyword · SQL", False),
        ("Data & ingestion", "parsers · chunking · quality checks", False),
    ]
    x0, y0, lw, lh, gap = 48, 84, 560, 54, 10
    for i, (name, sub, hot) in enumerate(layers):
        y = y0 + i * (lh + gap)
        fill = f"url(#{u}-accent)" if hot else PANEL
        s.append(f'<rect x="{x0}" y="{y}" width="{lw}" height="{lh}" rx="12" fill="{fill}" fill-opacity="{0.9 if hot else 1}" stroke="{CYAN if hot else LINE}"/>')
        tc = VOID if hot else TEXT
        s.append(f'<text x="{x0 + 22}" y="{y + 33}" font-size="19" font-weight="700" fill="{tc}">{esc(name)}</text>')
        s.append(f'<text x="{x0 + lw - 22}" y="{y + 33}" font-size="14" text-anchor="end" fill="{VOID if hot else MUTED}" font-family="{MONO}">{esc(sub)}</text>')
    total = 6 * lh + 5 * gap
    s.append(f'<rect x="{x0 + lw + 14}" y="{y0}" width="52" height="{total}" rx="12" fill="{PANEL}" stroke="{VIOLET}" stroke-opacity="0.8"/>')
    s.append(f'<text transform="translate({x0 + lw + 46} {y0 + total / 2}) rotate(-90)" font-size="14" letter-spacing="4" text-anchor="middle" fill="{TEXT}" font-family="{MONO}">EVALUATION</text>')
    s.append(f'<text x="760" y="170" font-size="34" font-weight="700" fill="{TEXT}">The model is one</text>')
    s.append(f'<text x="760" y="214" font-size="34" font-weight="700" fill="url(#{u}-accent)">layer of six.</text>')
    for i, line in enumerate(("Most of an AI system's reliability lives around the model:", "what it retrieves, what checks its output, how it is", "evaluated, and the product people actually use.")):
        s.append(f'<text x="760" y="{262 + i * 30}" font-size="18" fill="{MUTED}">{esc(line)}</text>')
    s.append("</svg>\n")
    write("illustrations/system-stack.svg", "\n".join(s))


# --------------------------------------------------------------------------- project cards
def motif_docs(ox: float, oy: float, u: str) -> str:
    out = []
    for k in (2, 1, 0):
        x, y = ox + 6 + (2 - k) * 0 + k * 20, oy + 40 - k * 14
        out.append(f'<rect x="{x}" y="{y}" width="150" height="150" rx="12" fill="{PANEL}" stroke="{LINE if k else CYAN}" stroke-opacity="{0.55 if k else 0.9}"/>')
    x, y = ox + 6, oy + 40
    for i, wd in enumerate((110, 90, 120, 70)):
        yy = y + 28 + i * 24
        hot = i == 2
        out.append(f'<rect x="{x + 18}" y="{yy}" width="{wd}" height="8" rx="4" fill="{"url(#" + u + "-accent)" if hot else LINE}"/>')
    out.append(f'<rect x="{x + 94}" y="{y + 28 + 2 * 24 - 11}" width="34" height="20" rx="6" fill="{NAVY}" stroke="{CYAN}"/>')
    out.append(f'<text x="{x + 111}" y="{y + 28 + 2 * 24 + 4}" font-size="13" text-anchor="middle" fill="{CYAN}" font-family="{MONO}">[1]</text>')
    out.append(f'<circle cx="{x + 150}" cy="{y}" r="16" fill="{NAVY}" stroke="{VIOLET}" stroke-width="2"/>')
    out.append(f'<path d="M{x + 142} {y}l5 5 9-10" fill="none" stroke="{VIOLET}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def motif_hub(ox: float, oy: float, u: str) -> str:
    cx, cy = ox + 140, oy + 100
    out = [f'<circle cx="{cx}" cy="{cy}" r="78" fill="none" stroke="{LINE}" stroke-dasharray="3 6"/>']
    for i in range(6):
        a = math.radians(-90 + 60 * i)
        x, y = cx + 78 * math.cos(a), cy + 78 * math.sin(a)
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{BLUE}" stroke-opacity="0.7" stroke-width="1.6"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{NAVY}" stroke="{CYAN if i % 2 == 0 else VIOLET}" stroke-width="2"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="44" fill="url(#{u}-halo)"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="24" fill="{NAVY}" stroke="{CYAN}" stroke-width="2.4" filter="url(#{u}-glow)"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="{CYAN}"/>')
    return "".join(out)


def motif_funnel(ox: float, oy: float, u: str) -> str:
    out = []
    rows = [(260, "100,000", 0.28), (180, "~2,000", 0.5), (100, "100", 0.85)]
    for i, (wd, label, op) in enumerate(rows):
        y = oy + 28 + i * 58
        x = ox + 140 - wd / 2
        out.append(f'<rect x="{x}" y="{y}" width="{wd}" height="44" rx="10" fill="{BLUE}" fill-opacity="{op}" stroke="{CYAN}" stroke-opacity="0.7"/>')
        out.append(f'<text x="{ox + 140}" y="{y + 28}" font-size="16" font-weight="700" text-anchor="middle" fill="{TEXT}" font-family="{MONO}">{label}</text>')
        if i < 2:
            out.append(f'<path d="M{ox + 132} {y + 48}l8 7 8-7" fill="none" stroke="{VIOLET}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def motif_translit(ox: float, oy: float, u: str) -> str:
    out = []
    for bx, label, col in ((ox + 6, "EN", CYAN), (ox + 178, "JA", VIOLET)):
        out.append(f'<rect x="{bx}" y="{oy + 36}" width="96" height="128" rx="14" fill="{PANEL}" stroke="{col}" stroke-opacity="0.8"/>')
        out.append(f'<text x="{bx + 48}" y="{oy + 72}" font-size="22" font-weight="700" text-anchor="middle" fill="{col}" font-family="{MONO}">{label}</text>')
        for i, wd in enumerate((60, 44, 52, 34)):
            out.append(f'<rect x="{bx + 18}" y="{oy + 88 + i * 17}" width="{wd}" height="7" rx="3.5" fill="{LINE}"/>')
    out.append(f'<path d="M{ox + 110} {oy + 92}h54m-8-8 8 8-8 8M{ox + 164} {oy + 118}h-54m8-8-8 8 8 8" fill="none" stroke="{CYAN}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def motif_chat(ox: float, oy: float, u: str) -> str:
    out = [
        f'<path d="M{ox + 22} {oy + 30}h150a16 16 0 0 1 16 16v30a16 16 0 0 1-16 16h-120l-26 18v-18a16 16 0 0 1-16-16v-30a16 16 0 0 1 16-16z" fill="{PANEL}" stroke="{CYAN}" stroke-opacity="0.85"/>',
        f'<circle cx="{ox + 64}" cy="{oy + 62}" r="5" fill="{CYAN}"/><circle cx="{ox + 86}" cy="{oy + 62}" r="5" fill="{BLUE}"/><circle cx="{ox + 108}" cy="{oy + 62}" r="5" fill="{VIOLET}"/>',
        f'<path d="M{ox + 90} {oy + 120}h140a16 16 0 0 1 16 16v26a16 16 0 0 1-16 16h-8v16l-24-16h-108a16 16 0 0 1-16-16v-26a16 16 0 0 1 16-16z" fill="url(#{u}-accent)" fill-opacity="0.22" stroke="{BLUE}"/>',
        f'<rect x="{ox + 106}" y="{oy + 138}" width="110" height="7" rx="3.5" fill="{TEXT}" fill-opacity="0.8"/><rect x="{ox + 106}" y="{oy + 154}" width="76" height="7" rx="3.5" fill="{TEXT}" fill-opacity="0.5"/>',
    ]
    return "".join(out)


def motif_vision(ox: float, oy: float, u: str) -> str:
    out = [f'<rect x="{ox + 6}" y="{oy + 8}" width="268" height="128" rx="12" fill="{PANEL}" stroke="{LINE}"/>']
    c = f'stroke="{CYAN}" stroke-width="2.4" fill="none" stroke-linecap="round"'
    x0, y0, x1, y1 = ox + 6, oy + 8, ox + 274, oy + 136
    out.append(f'<path d="M{x0} {y0 + 18}v-6a12 12 0 0 1 12-12h0M{x1 - 18} {y0}a12 12 0 0 1 12 12v6M{x1} {y1 - 18}v6a12 12 0 0 1-12 12M{x0 + 18} {y1}a12 12 0 0 1-12-12v-6" {c} transform="translate(0 0)"/>')
    for bx, by, bw, bh, col in ((ox + 36, oy + 56, 62, 54, CYAN), (ox + 130, oy + 40, 70, 74, VIOLET), (ox + 214, oy + 70, 42, 40, BLUE)):
        out.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="4" fill="none" stroke="{col}" stroke-width="2"/>')
    out.append(f'<path d="M{ox + 6} {oy + 188}C{ox + 60} {oy + 184} {ox + 90} {oy + 180} {ox + 130} {oy + 170}S{ox + 220} {oy + 168} {ox + 274} {oy + 150}" fill="none" stroke="url(#{u}-accent)" stroke-width="2.6" stroke-linecap="round" filter="url(#{u}-glow)"/>')
    return "".join(out)


PROJECTS = [
    {
        "slug": "01-document-ai", "num": "01", "motif": motif_docs, "tag": "PUBLIC REPOSITORY", "tag_col": CYAN,
        "title": ["Enterprise Document AI", "& Compliance Automation"],
        "tagline": ["Drafts RFP answers only from approved sources, cites every claim", "and lets a person approve each one."],
        "chips": ["Python", "FastAPI", "Hybrid retrieval", "LLM gateway", "XLSX / DOCX"],
    },
    {
        "slug": "02-reged-eddie", "num": "02", "motif": motif_hub, "tag": "PRIVATE WORK", "tag_col": VIOLET,
        "title": ["ReGed – Eddie", "Enterprise Multi-Agent AI"],
        "tagline": ["An enterprise multi-agent AI system."],
        "chips": [],
    },
    {
        "slug": "03-resume-matching", "num": "03", "motif": motif_funnel, "tag": "PUBLIC REPOSITORY", "tag_col": CYAN,
        "title": ["AI Resume Screening", "& Matching System"],
        "tagline": ["Ranks the top 100 of 100,000 candidate profiles offline,", "with an evidence-cited reason for every pick."],
        "chips": ["Python", "BM25", "scikit-learn", "FastAPI", "Streamlit"],
    },
    {
        "slug": "04-transliteration", "num": "04", "motif": motif_translit, "tag": "PRIVATE WORK", "tag_col": VIOLET,
        "title": ["English–Japanese", "Transliteration System"],
        "tagline": ["Converts text between English and Japanese scripts."],
        "chips": [],
    },
    {
        "slug": "05-askhr", "num": "05", "motif": motif_chat, "tag": "PRIVATE WORK", "tag_col": VIOLET,
        "title": ["AskHR", "Conversational AI"],
        "tagline": ["A conversational assistant for HR questions."],
        "chips": [],
    },
    {
        "slug": "06-ml-vision", "num": "06", "motif": motif_vision, "tag": "PUBLIC REPOSITORIES", "tag_col": CYAN,
        "title": ["Machine Learning", "& Computer Vision"],
        "tagline": ["Accident anticipation from dashcam video, people tracking", "and face matching, each as a working dashboard."],
        "chips": ["PyTorch", "YOLOv8", "OpenCV", "DeepFace", "FastAPI", "React"],
    },
]


def project_card(p: dict) -> None:
    """One showcase banner."""
    u = f"pc{p['num']}"
    chips, bottom = flow_chips(250, 236, 660, p["chips"], size=15) if p["chips"] else ("", 236)
    w, h = 1280, max(300, int(bottom) + 40)
    s = [T.svg_open(w, h, " ".join(p["title"]), " ".join(p["tagline"])), T.common_defs(u), T.panel(w, h, u, 22)]
    s.append(f'<text x="44" y="150" font-size="132" font-weight="800" fill="none" stroke="url(#{u}-accent)" stroke-width="2" stroke-opacity="0.9">{p["num"]}</text>')
    tx = 250
    y = 92
    for line in p["title"]:
        s.append(f'<text x="{tx}" y="{y}" font-size="34" font-weight="700" fill="{TEXT}">{esc(line)}</text>')
        y += 42
    y += 4
    for line in p["tagline"]:
        s.append(f'<text x="{tx}" y="{y}" font-size="18" fill="{MUTED}">{esc(line)}</text>')
        y += 26
    tag = p["tag"]
    tw = text_w(tag, 13, 0.66) + 30
    s.append(f'<rect x="{tx}" y="26" width="{tw:.0f}" height="26" rx="13" fill="none" stroke="{p["tag_col"]}" stroke-opacity="0.7"/>')
    s.append(f'<text x="{tx + tw / 2:.0f}" y="44" font-size="13" letter-spacing="2" text-anchor="middle" fill="{p["tag_col"]}" font-family="{MONO}">{tag}</text>')
    if p["chips"]:
        s.append(chips)
    else:
        s.append(f'<text x="{tx}" y="256" font-size="15" fill="{MUTED}" font-family="{MONO}">Architecture and stack are not published.</text>')
    s.append(f'<g>{p["motif"](930, 54, u)}</g>')
    s.append("</svg>\n")
    write(f"projects/{p['slug']}.svg", "\n".join(s))


def main() -> None:
    """Build all assets."""
    hero()
    divider()
    signature()
    for slug, num, kicker, title in [
        ("about", "01", "PROFILE", "About Me"),
        ("build", "02", "CAPABILITIES", "What I Build"),
        ("arsenal", "03", "STACK", "Technical Arsenal"),
        ("genai", "04", "SPECIALIZATION", "AI, ML & GenAI"),
        ("projects", "05", "SELECTED WORK", "Featured Projects"),
        ("interests", "06", "CURIOSITY", "Engineering Interests"),
        ("stats", "07", "NUMBERS", "GitHub Statistics"),
        ("activity", "08", "LIVE", "Recent Activity"),
        ("connect", "09", "CONTACT", "Connect"),
    ]:
        section_header(slug, num, kicker, title)
    icon_files()
    button("github", "github.com/SEERAPUSANKARARAO", 380)
    button("repositories", "Browse all repositories", 320)
    what_i_build()
    arsenal()
    agentic_loop()
    system_stack()
    for p in PROJECTS:
        project_card(p)
    print("assets built:", sum(1 for _ in ASSETS.rglob("*.svg")), "svg files")


if __name__ == "__main__":
    main()
