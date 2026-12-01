"""Generate the profile's statistics SVGs from the real GitHub API.

No third-party widget service is involved, so there is nothing external to go down.
Numbers are read from the GitHub GraphQL API and rendered as static SVG:

    assets/stats/overview.svg       headline counts for the last 12 months
    assets/stats/languages.svg      language share by code size, public non-fork repos
    assets/stats/contributions.svg  12-month contribution heatmap
    README.md                       the block between <!--RECENT_START--> and <!--RECENT_END-->

If the API call fails, existing files are left untouched (a stale chart beats a broken one).

Usage:
    python tools/generate_stats.py                 # token from $GITHUB_TOKEN or `gh auth token`
    python tools/generate_stats.py --dump          # print the raw numbers and exit
    GH_USER=someone python tools/generate_stats.py # override the username
"""

from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import theme as T  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "stats"
USER = os.environ.get("GH_USER", "SEERAPUSANKARARAO")
# Notebook "language" size is dominated by embedded outputs, so it is excluded and labelled as such.
EXCLUDED_LANGS = {"Jupyter Notebook"}

QUERY = """
query($login:String!){
  user(login:$login){
    createdAt
    repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100){
      totalCount
      nodes{ name languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name } } } }
    }
    recent: repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:6, orderBy:{field:PUSHED_AT, direction:DESC}){
      nodes{ name url description pushedAt primaryLanguage{ name } }
    }
    contributionsCollection{
      totalCommitContributions totalPullRequestContributions totalPullRequestReviewContributions
      totalIssueContributions totalRepositoriesWithContributedCommits
      contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount weekday } } }
    }
  }
}
"""


def token() -> str:
    """Return a GitHub token from the environment or the gh CLI."""
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def fetch() -> dict:
    """Run the GraphQL query and return the `user` object."""
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - fixed https URL
        payload = json.load(resp)
    if "errors" in payload or not payload.get("data", {}).get("user"):
        raise RuntimeError(f"GitHub API error: {payload.get('errors') or 'user not found'}")
    return payload["data"]["user"]


def summarise(user: dict) -> dict:
    """Reduce the raw response to the numbers the charts need."""
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    active = [d for d in days if d["contributionCount"] > 0]

    langs: dict[str, int] = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name not in EXCLUDED_LANGS:
                langs[name] = langs.get(name, 0) + edge["size"]

    longest = cur = 0
    prev = None
    for d in days:
        if d["contributionCount"] > 0:
            day = dt.date.fromisoformat(d["date"])
            cur = cur + 1 if prev and (day - prev).days == 1 else 1
            prev = day
            longest = max(longest, cur)
    return {
        "public_repos": user["repositories"]["totalCount"],
        "contributions": cal["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "pull_requests": cc["totalPullRequestContributions"],
        "reviews": cc["totalPullRequestReviewContributions"],
        "issues": cc["totalIssueContributions"],
        "repos_contributed": cc["totalRepositoriesWithContributedCommits"],
        "active_days": len(active),
        "longest_streak_days": longest,
        "recent": [r for r in user["recent"]["nodes"] if r["name"] != USER][:5],
        "weeks": cal["weeks"],
        "languages": sorted(langs.items(), key=lambda kv: kv[1], reverse=True),
        "generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
    }


def render_overview(s: dict) -> str:
    """Headline tiles."""
    w, h = 1200, 200
    tiles = [
        ("Public repositories", s["public_repos"]),
        ("Contributions, 12 mo", s["contributions"]),
        ("Commits, 12 mo", s["commits"]),
        ("Repos with commits, 12 mo", s["repos_contributed"]),
        ("Days with activity, 12 mo", s["active_days"]),
    ]
    out = [T.svg_open(w, h, "GitHub overview", "Headline GitHub counts for the last twelve months"), T.common_defs("ov"), T.panel(w, h, "ov")]
    out.append(f'<text x="40" y="44" font-size="15" letter-spacing="3" fill="{T.CYAN}" font-family="{T.MONO}">GITHUB OVERVIEW</text>')
    tw = (w - 80) / len(tiles)
    for i, (label, value) in enumerate(tiles):
        x = 40 + i * tw
        out.append(f'<rect x="{x + 4:.0f}" y="68" width="{tw - 12:.0f}" height="100" rx="12" fill="{T.PANEL}" stroke="{T.LINE}"/>')
        out.append(f'<text x="{x + 24:.0f}" y="118" font-size="40" font-weight="700" fill="{T.TEXT}">{value:,}</text>')
        out.append(f'<text x="{x + 24:.0f}" y="146" font-size="14" fill="{T.MUTED}">{T.esc(label)}</text>')
        out.append(f'<rect x="{x + 24:.0f}" y="156" width="36" height="3" rx="1.5" fill="url(#ov-accent)"/>')
    out.append(
        f'<text x="{w - 40}" y="44" font-size="12" text-anchor="end" fill="{T.MUTED}" font-family="{T.MONO}">'
        f'public activity · from the GitHub API · {s["generated"]}</text>'
    )
    out.append("</svg>\n")
    return "\n".join(out)


def render_languages(s: dict) -> str:
    """Language share as horizontal bars (top 6)."""
    top = s["languages"][:6]
    total = sum(v for _, v in s["languages"]) or 1
    w, h = 1200, 90 + 46 * max(len(top), 1)
    out = [T.svg_open(w, h, "Language share", "Share of code by language across public repositories"), T.common_defs("lg"), T.panel(w, h, "lg")]
    out.append(f'<text x="40" y="44" font-size="15" letter-spacing="3" fill="{T.CYAN}" font-family="{T.MONO}">LANGUAGES</text>')
    out.append(
        f'<text x="{w - 40}" y="44" font-size="12" text-anchor="end" fill="{T.MUTED}" font-family="{T.MONO}">'
        f'by code size · public, non-fork repos · notebooks excluded · {s["generated"]}</text>'
    )
    bar_x, bar_w = 230, 800
    for i, (name, size) in enumerate(top):
        y = 80 + i * 46
        pct = size / total * 100
        out.append(f'<text x="40" y="{y + 18}" font-size="17" fill="{T.TEXT}">{T.esc(name)}</text>')
        out.append(f'<rect x="{bar_x}" y="{y + 4}" width="{bar_w}" height="18" rx="9" fill="{T.PANEL}" stroke="{T.LINE}"/>')
        out.append(f'<rect x="{bar_x}" y="{y + 4}" width="{max(bar_w * pct / 100, 6):.0f}" height="18" rx="9" fill="url(#lg-accent)"/>')
        out.append(f'<text x="{bar_x + bar_w + 24}" y="{y + 19}" font-size="16" fill="{T.MUTED}" font-family="{T.MONO}">{pct:.1f}%</text>')
    out.append("</svg>\n")
    return "\n".join(out)


def render_heatmap(s: dict) -> str:
    """12-month contribution heatmap with a legend."""
    weeks = s["weeks"]
    counts = sorted(d["contributionCount"] for wk in weeks for d in wk["contributionDays"] if d["contributionCount"] > 0)
    if counts:
        q = [counts[int(len(counts) * f)] for f in (0.25, 0.5, 0.75)]
    else:
        q = [1, 2, 3]
    scale = ["#0E1A33", "#14407F", "#1F6FE0", "#22A9EC", T.CYAN]

    def level(n: int) -> int:
        if n <= 0:
            return 0
        return 1 + sum(n > t for t in q)

    cell, gap, x0, y0 = 16, 5, 74, 92
    w = x0 + len(weeks) * (cell + gap) + 36
    h = y0 + 7 * (cell + gap) + 64
    out = [T.svg_open(w, h, "Contribution activity", "Contribution heatmap for the last twelve months"), T.common_defs("ht"), T.panel(w, h, "ht")]
    out.append(f'<text x="40" y="44" font-size="15" letter-spacing="3" fill="{T.CYAN}" font-family="{T.MONO}">CONTRIBUTION ACTIVITY</text>')
    out.append(
        f'<text x="{w - 40}" y="44" font-size="13" text-anchor="end" fill="{T.MUTED}" font-family="{T.MONO}">'
        f'{s["contributions"]:,} contributions in the last 12 months · {s["generated"]}</text>'
    )
    last_month = None
    for i, wk in enumerate(weeks):
        first = dt.date.fromisoformat(wk["contributionDays"][0]["date"])
        if first.month != last_month and first.day <= 14:
            out.append(f'<text x="{x0 + i * (cell + gap)}" y="{y0 - 12}" font-size="12" fill="{T.MUTED}" font-family="{T.MONO}">{first.strftime("%b")}</text>')
            last_month = first.month
        for d in wk["contributionDays"]:
            y = y0 + d["weekday"] * (cell + gap)
            fill = scale[level(d["contributionCount"])]
            n = d["contributionCount"]
            out.append(
                f'<rect x="{x0 + i * (cell + gap)}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{fill}">'
                f'<title>{n} contribution{"s" if n != 1 else ""} on {d["date"]}</title></rect>'
            )
    for r, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="40" y="{y0 + r * (cell + gap) + 13}" font-size="12" fill="{T.MUTED}" font-family="{T.MONO}">{label}</text>')
    lx = w - 40 - (len(scale) * 21 + 90)
    ly = h - 36
    out.append(f'<text x="{lx}" y="{ly + 12}" font-size="12" fill="{T.MUTED}" font-family="{T.MONO}">Less</text>')
    for i, c in enumerate(scale):
        out.append(f'<rect x="{lx + 38 + i * 21}" y="{ly}" width="16" height="16" rx="3" fill="{c}"/>')
    out.append(f'<text x="{lx + 38 + len(scale) * 21 + 4}" y="{ly + 12}" font-size="12" fill="{T.MUTED}" font-family="{T.MONO}">More</text>')
    out.append("</svg>\n")
    return "\n".join(out)


def short(text: str, limit: int = 105) -> str:
    """First sentence of a description, trimmed to `limit` characters at a word boundary."""
    text = (text or "").replace("|", "/").strip()
    if not text:
        return "-"
    first = text.split(". ")[0].rstrip(".")
    if len(first) <= limit:
        return first
    for sep in ("; ", ", "):  # end on a clause boundary so the text still reads as a phrase
        cut = first.rfind(sep, 0, limit)
        if cut > 45:
            return first[:cut]
    return first[:limit].rsplit(" ", 1)[0] + "..."


def render_recent(s: dict) -> str:
    """Markdown table of the most recently pushed public repositories."""
    rows = ["| Repository | Updated | What it is |", "|---|---|---|"]
    for r in s["recent"]:
        rows.append(f"| [{r['name']}]({r['url']}) | {r['pushedAt'][:10].replace('-', '&#8209;')} | {short(r['description'])} |")
    return "\n".join(rows)


def update_readme(s: dict) -> bool:
    """Replace the block between the RECENT markers in README.md. Returns True if the file changed."""
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    start, end = "<!--RECENT_START-->", "<!--RECENT_END-->"
    if start not in text or end not in text:
        return False
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    new = f"{head}{start}\n{render_recent(s)}\n{end}{tail}"
    if new == text:
        return False
    path.write_text(new, encoding="utf-8")
    return True


def main() -> int:
    """Fetch, render and write the three SVGs; keep old files on failure."""
    try:
        stats = summarise(fetch())
    except Exception as exc:  # noqa: BLE001 - report and keep existing assets
        print(f"stats not updated, existing files kept: {exc}", file=sys.stderr)
        return 0 if "--soft" in sys.argv else 1
    if "--dump" in sys.argv:
        print(json.dumps({k: v for k, v in stats.items() if k != "weeks"}, indent=2))
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "overview.svg").write_text(render_overview(stats), encoding="utf-8")
    (OUT / "languages.svg").write_text(render_languages(stats), encoding="utf-8")
    (OUT / "contributions.svg").write_text(render_heatmap(stats), encoding="utf-8")
    update_readme(stats)
    print(f"wrote 3 SVGs to {OUT} ({stats['contributions']} contributions, {stats['public_repos']} public repos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
