"""Design tokens and SVG helpers shared by every generator in this repository.

One palette, one type scale. Change a value here and re-run `tools/build_assets.py`
(and `tools/generate_stats.py`) to restyle the whole profile consistently.

GitHub renders repository SVGs through <img>, so scripts and external resources
(fonts, images) never load. Everything is therefore self-contained, and text uses
system font stacks. All assets draw their own dark background, so they look the same
on GitHub's light and dark themes.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

# --- palette -----------------------------------------------------------------
VOID = "#040814"      # page-level black-navy
NAVY = "#081226"      # primary surface
PANEL = "#0B1730"     # raised surface
CHARCOAL = "#121A2B"  # neutral surface
LINE = "#1B2C4F"      # hairlines and borders
TEXT = "#E8F0FF"      # primary text
MUTED = "#8CA0C4"     # secondary text (>= 4.5:1 on NAVY)
BLUE = "#3D7BFF"      # electric blue
CYAN = "#22D3EE"      # cyan accent
VIOLET = "#8B5CF6"    # subtle violet accent

# --- type --------------------------------------------------------------------
SANS = "'Segoe UI','SF Pro Display','Inter','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','SF Mono','Cascadia Code',Menlo,Consolas,'Liberation Mono',monospace"


def esc(text: str) -> str:
    """XML-escape text for safe inclusion in SVG."""
    return escape(str(text), {'"': "&quot;"})


def svg_open(width: int, height: int, title: str, desc: str = "") -> str:
    """Open an SVG element with an accessible title and description."""
    d = f"<desc>{esc(desc)}</desc>" if desc else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}" '
        f'font-family="{SANS}">\n<title>{esc(title)}</title>{d}\n'
    )


def common_defs(uid: str) -> str:
    """Gradients and a soft glow filter. `uid` keeps ids unique per file."""
    return f"""<defs>
  <linearGradient id="{uid}-bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{VOID}"/><stop offset="0.55" stop-color="{NAVY}"/><stop offset="1" stop-color="{CHARCOAL}"/>
  </linearGradient>
  <linearGradient id="{uid}-accent" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{BLUE}"/><stop offset="0.6" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/>
  </linearGradient>
  <linearGradient id="{uid}-accent-v" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{BLUE}"/>
  </linearGradient>
  <radialGradient id="{uid}-halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{CYAN}" stop-opacity="0.35"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
  </radialGradient>
  <filter id="{uid}-glow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
"""


def panel(width: int, height: int, uid: str, radius: int = 18) -> str:
    """Rounded dark panel with a hairline border; the base of every asset."""
    return (
        f'<rect width="{width}" height="{height}" rx="{radius}" fill="url(#{uid}-bg)"/>\n'
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{radius}" '
        f'fill="none" stroke="{LINE}"/>\n'
    )
