#!/usr/bin/env python3
"""Build the affordability story from the house shell and the ledger."""
import csv
import html
import re
from pathlib import Path

W = Path(__file__).parent
SHELL = Path.home() / ".hermes/skills/productivity/datastory/templates/story/shell.html"

LEDGER = {}
for r in csv.DictReader((W / "data/ledger.csv").open()):
    LEDGER[r["figure"]] = r


def v(slug):
    return float(LEDGER[slug]["value"])


def fmt(x, dp=2):
    s = f"{x:,.{dp}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def src(*slugs):
    seen, out = set(), []
    for s in slugs:
        r = LEDGER[s]
        key = (r["publisher"], r["date"][:4])
        if key in seen:
            continue
        seen.add(key)
        out.append(f'{r["publisher"]} ({r["date"][:4]})')
    return "; ".join(out) + "."


# ---------- shell ----------
shell = SHELL.read_text()
CSS = re.search(r"<style>(.*?)</style>", shell, re.S).group(1)
HEADER = re.search(r'(<header class="site-header">.*?</header>)', shell, re.S).group(1)
FOOTER = re.search(r'(<footer class="site-foot">.*?</footer>)', shell, re.S).group(1)


GLYPH = {
    "home": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9 12h6M9 16h6"/></svg>',
    "mech": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3.2"/><path d="M12 2.6v3M12 18.4v3M2.6 12h3M18.4 12h3M5.4 5.4l2.1 2.1M16.5 16.5l2.1 2.1M18.6 5.4l-2.1 2.1M7.5 16.5l-2.1 2.1"/></svg>',
    "insights": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M12 2.6l2.1 6.1 6.1 2.1-6.1 2.1L12 19l-2.1-6.1L3.8 10.8l6.1-2.1z"/></svg>',
    "dash": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="8"/><path d="M12 12l4-4M12 4v1.5M20 12h-1.5M12 20v-1.5M4 12h1.5"/></svg>',
    "refs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M4 4h7v16H4zM13 4h7v16h-7z"/></svg>',
    "board": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M4 19V9M10 19V5M16 19v-7M22 19H2"/></svg>',
}
PAGES = [
    ("index.html", "home", "What happened"),
    ("mechanism/", "mech", "Mechanism"),
    ("alternative/", "insights", "Insights"),
    ("dashboard/", "board", "Dashboard"),
    ("incidence/", "dash", "Incidence"),
    ("sources/", "refs", "References"),
]


def nav(depth, active):
    """One icon per page row in SCOPE.md, in narrative order."""
    out = ['<nav class="nav">']
    for href, key, label in PAGES:
        if key == "refs":
            out.append('<button class="ibtn" type="button" data-toggle-theme aria-label="Switch theme" '
                       'title="Switch theme" style="background:none;cursor:pointer;font:600 13px var(--font-display)">Aa</button>')
        on = " on" if key == active else ""
        out.append(f'<a class="ibtn{on}" href="{depth}{href}" aria-label="{label}" title="{label}">{GLYPH[key]}</a>')
    out.append("</nav>")
    return "\n    ".join(out)


EXTRA_CSS = """
/* Header and footer: EU balancing shell (repo eu-balancing-2026-12-07). */
.wrap{max-width:var(--wrap,1120px);margin:0 auto;padding:0 28px}
.site-header{background:var(--surface,#fff);border-bottom:1px solid var(--line,#e3e3dd);position:relative;z-index:5}
.site-header .hd{display:flex;align-items:center;justify-content:space-between;gap:18px;min-height:59px}
.brand{display:flex;align-items:center;gap:11px;color:var(--ink,#16232c);font-weight:700;font-size:15px;letter-spacing:-.014em;white-space:nowrap}
.brand svg{flex:none}
.site-header .nav{display:flex;align-items:center;gap:7px}
.ibtn{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;border:1px solid var(--line,#e3e3dd);color:var(--muted,#58585a);background:transparent;transition:background .15s,color .15s,border-color .15s}
.ibtn svg{width:16px;height:16px}
.ibtn:hover{color:#0073a7;border-color:#0073a7}
.ibtn.on{background:#0073a7;border-color:#0073a7;color:#fff}
.tbtn{width:34px;height:34px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;background:none;border:1px solid var(--line,#e3e3dd);color:var(--muted,#58585a);cursor:pointer;font-size:14px;line-height:1}
.tbtn:hover{color:#0073a7;border-color:#0073a7}
.site-foot{border-top:1px solid var(--line,#e3e3dd);background:var(--surface,#fff);padding:34px 0 44px;margin-top:56px}
.site-foot .ft{display:flex;flex-direction:row;gap:44px;justify-content:space-between;align-items:flex-start}
.site-foot .foot-l{flex:1 1 56%;min-width:0}
.site-foot .foot-r{flex:1 1 40%;min-width:0}
.site-foot p{font-size:12.5px;line-height:1.65;color:var(--muted,#58585a);max-width:92ch;margin:0 0 11px}
.site-foot .foot-disc{color:var(--ink,#16232c);font-size:13px}
.site-foot .foot-legal{font-size:12px;opacity:.85;margin:0}
.site-foot a{display:inline-block;padding:6px 0;color:inherit;text-decoration:underline;text-underline-offset:2px}
@media(max-width:560px){
.site-header .hd{flex-wrap:nowrap;min-height:56px;padding:8px 0;gap:8px}
.brand{font-size:12.5px;white-space:nowrap;gap:8px}
.brand .b2{display:none}
.ibtn,.tbtn{width:40px;height:40px}
.ibtn svg{width:17px;height:17px}
.site-header .nav{gap:4px}
.site-foot .ft{flex-direction:column;gap:18px}
}

.card h3{font:600 26px/1.25 var(--font-display);letter-spacing:-.01em}
.card .unit{font-size:13px;line-height:1.5;color:var(--muted)}
.card .src{font-size:12.5px;line-height:1.5;color:var(--muted)}
@media(max-width:560px){.card h3{font-size:20px}}
.stats .stat b{display:block;line-height:1.05}
.stats .stat span{display:block;margin-top:5px}
.filterbar{display:flex;gap:14px;align-items:center;margin:18px 0 10px;font-size:13px;color:var(--muted)}
.filterbar select{font:inherit;padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:var(--surface);color:var(--ink)}
.filterbar .bstat{margin-left:auto}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.cta{border-top:1px solid var(--line);margin:48px 0 0;padding:32px 0 0;display:flex;gap:20px;align-items:baseline;justify-content:space-between;flex-wrap:wrap}
.cta .cta-txt{font-size:13px;line-height:1.5;color:var(--muted);max-width:46ch}
.cta a{font-weight:600;color:var(--ink);text-decoration:underline;text-underline-offset:3px;white-space:nowrap}
.card .plot svg.s-d,.card .plot svg.s-m{width:100%;height:auto}
.card .plot svg.s-m{display:none}
@media(max-width:560px){
  .card .plot svg.s-d{display:none}
  .card .plot svg.s-m{display:block}
}

.act .lead{font-size:18px;line-height:1.55;margin:0 0 20px;max-width:680px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin:8px 0 28px}
.stat .num{margin:0 0 6px;font:700 30px/1 var(--font-display);letter-spacing:-.02em;color:var(--accent)}
.stat .cap{margin:0;font-size:14px;line-height:1.45;color:var(--muted);max-width:28ch}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin:26px 0 34px}
.kpi{border:1px solid var(--line);border-radius:6px;padding:18px 18px 16px}
.kpi .lab{margin:0 0 8px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.kpi .val{margin:0 0 6px;font:700 30px/1 var(--font-display);letter-spacing:-.02em;color:var(--accent)}
.kpi .sub{margin:0;font-size:13px;line-height:1.45;color:var(--muted)}
.tablewrap{border:1px solid var(--line);border-radius:6px;overflow-x:auto;margin:26px 0 18px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:11px 14px;border-bottom:1px solid var(--line);white-space:nowrap}
th{font:600 12px/1 var(--font-display);letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
tbody tr:last-child td{border-bottom:0}
.count{margin:0 0 26px;font-size:13px;color:var(--muted)}
svg text{font-family:var(--font-ui)}
svg .ax{fill:var(--muted);font-size:12px}
svg .axn{fill:var(--muted);font-size:12px;text-anchor:middle}
svg .axname{fill:var(--muted);font-size:10.5px;font-weight:600}
.s-m .axname{font-size:12.5px}
svg .cat{fill:var(--ink);font-size:12px;text-anchor:middle}
svg .vl{fill:var(--ink);font-size:12px;font-weight:600}
svg .vlm{fill:var(--ink);font-size:12px;font-weight:600;text-anchor:middle}
svg .note{fill:var(--muted);font-size:13px}
@media(max-width:760px){
  .stats,.kpis{grid-template-columns:1fr}
  .card{padding:18px 16px 16px}
}
"""



# One action per page, in narrative order. Chrome only: no data hue, no new type size.
CTA = {
    "home": ("The structure behind that split.", "mechanism/", "Read the mechanism"),
    "mech": ("What those shares are worth, case by case.", "incidence/", "See the incidence"),
    "dash": ("All 22 cases, sortable, with the gap to neutral.", "dashboard/", "Open the dashboard"),
    "board": ("What a government can do instead.", "alternative/", "Read the alternative"),
    "insights": ("Every figure, with the publisher beside it.", "sources/", "Check the sources"),
    "refs": ("Back to the argument the figures support.", "index.html", "Return to the claim"),
}


def cta(active, depth):
    text, href, label = CTA[active]
    return (f'<section class="cta"><div class="cta-txt">{text}</div>'
            f'<a href="{depth}{href}">{label} &#8594;</a></section>')



BAR_MARK = ('<svg viewBox="0 0 100 100" width="17" height="17" aria-hidden="true" focusable="false">'
            '<rect x="11" y="52" width="18" height="36" rx="5" fill="#FFB020"/>'
            '<rect x="41" y="30" width="18" height="58" rx="5" fill="#FFB020"/>'
            '<rect x="71" y="8" width="18" height="80" rx="5" fill="#FFB020"/></svg>')


def header_eu(depth, active):
    """EU-balancing shell: brand with the bar mark on the left, round icon nav on the right."""
    items = []
    for href, key, label in PAGES:
        on = " on" if key == active else ""
        items.append(f'<a class="ibtn{on}" href="{depth}{href}" aria-label="{label}" '
                     f'title="{label}">{GLYPH[key]}</a>')
        if key == "refs":
            items.append('<button class="tbtn" type="button" data-toggle-theme '
                         'aria-label="Switch theme" title="Switch theme">&#9790;</button>')
    return ('<header class="site-header"><div class="wrap hd">'
            f'<div class="brand">{BAR_MARK}<span class="b1">Tariff incidence</span>'
            '<span class="b2">&middot; Electricity subsidy &middot; 2026</span></div>'
            '<div class="nav">' + "".join(items) + '</div></div></header>')


def footer_eu(depth):
    return ('<footer class="site-foot"><div class="wrap ft">'
            '<div class="foot-l"><p class="foot-disc">This page republishes published tariff and subsidy data '
            'for information only: not investment or policy advice, and no warranty of accuracy, completeness '
            'or timeliness, since sources may be revised. An independent personal project, not affiliated with '
            'the World Bank, IISD or any government named in the figures.</p></div>'
            '<div class="foot-r"><p class="foot-src">Built December 2026. Sources: World Bank (2023) tariff and '
            'subsidy incidence data; IISD Global Subsidies Initiative studies. Charts redrawn from published '
            f'values, no figure altered. <a href="{depth}sources/">References, APA 7th edition</a>.</p>'
            '<p class="foot-legal">H&eacute;bergeur&nbsp;: GitHub, Inc., 88 Colin P. Kelly Jr. Street, '
            'San Francisco, CA 94107, USA.</p></div>'
            '</div></footer>')


def page(name, title, eyebrow, h1, standfirst, body, active):
    depth = "" if "/" not in name else "../"
    hd = header_eu(depth, active)
    for href, key in (("index.html", "home"), ("alternative/", "insights"),
                      ("incidence/", "dash"), ("sources/", "refs")):
        hd = hd.replace(f'href="{href}"', f'href="{depth}{href}"')

    def pick(m):
        tag = m.group(0)
        want = {"home": f'href="{depth}index.html"', "mech": f'href="{depth}mechanism/"',
                "insights": f'href="{depth}alternative/"',
                "dash": f'href="{depth}incidence/"', "refs": f'href="{depth}sources/"'}[active]
        if 'aria-label="What happened"' in tag and "href=" not in tag:
            tag = tag.replace("<a ", f'<a href="{depth}index.html" ', 1)
        is_on = want in tag
        tag = re.sub(r'class="ibtn[^"]*"', 'class="ibtn on"' if is_on else 'class="ibtn"', tag)
        tag = re.sub(r'\s*aria-current="page"', '', tag)
        return tag

    _ = pick  # header is built whole; the template's nav rewrite is retired
    ft = footer_eu(depth)
    cta_html = cta(active, depth)
    for tok, val in (("{{DOMAIN}}", "Electricity prices"), ("{{EVENT}}", "2026"),
                     ("{{PUBLISHER}}", "ElectrifySimon"), ("{{BUILD_MONTH}}", "December 2026")):
        hd = hd.replace(tok, val)
        ft = ft.replace(tok, val)
    return f"""<!doctype html>
<html lang="en" data-theme="light" data-shell="story/v2">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="Electricity affordability, 2026. What a tariff discount does to the household that cannot pay.">
<link rel="icon" href="{depth}assets/favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="{depth}assets/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="{depth}assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="{depth}assets/favicon-16.png">
<link rel="apple-touch-icon" sizes="180x180" href="{depth}assets/apple-touch-icon.png">
<meta name="theme-color" content="#0B2233">
<style>{CSS}{EXTRA_CSS}</style>
</head>
<body>
{hd}
<section class="hero"><div class="hero-mark" aria-hidden="true"><svg viewBox="0 0 100 100"><rect x="11" y="52" width="18" height="36" rx="5" fill="#FFB020"/><rect x="41" y="30" width="18" height="58" rx="5" fill="#FFB020"/><rect x="71" y="8" width="18" height="80" rx="5" fill="#FFB020"/></svg></div>
  <div class="wrap">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <p class="standfirst">{standfirst}</p>
  </div>
</section>
<main class="wrap">
{body}
{cta_html}
</main>
{ft}
<script>
(function(){{var b=document.querySelector('[data-toggle-theme]');if(!b)return;
b.addEventListener('click',function(){{var h=document.documentElement;
h.setAttribute('data-theme',h.getAttribute('data-theme')==='dark'?'light':'dark');}});}})();
(function(){{var t=document.getElementById('ledger');if(!t)return;
var body=t.tBodies[0],rows=[].slice.call(body.rows),count=document.getElementById('count');
function paint(){{var n=body.rows.length;if(count)count.textContent=n+' countries';}}
[].forEach.call(t.querySelectorAll('th[data-sort]'),function(th){{
 var dir=1;th.style.cursor='pointer';
 th.addEventListener('click',function(){{
  var i=[].indexOf.call(th.parentNode.children,th);
  rows.sort(function(a,b){{var x=a.cells[i].dataset.v||a.cells[i].textContent,y=b.cells[i].dataset.v||b.cells[i].textContent;
   var nx=parseFloat(x),ny=parseFloat(y);
   return (isNaN(nx)||isNaN(ny)?x.localeCompare(y):nx-ny)*dir;}});
  dir=-dir;rows.forEach(function(r){{body.appendChild(r);}});paint();}});}});
paint();}})();
</script>
</body>
</html>
"""


# ---------- charts ----------
# chart-system tokens (creative/chart-system, section 2b). Fixed, never judged.
MAIN = "#0073a7"      # the series that carries the claim
ACC = "#f3913a"       # a second actor, only when a second actor exists
NEUTRAL = "#c3ccd4"   # context, never point
INK = "#16232c"
MUT = "#58585A"
LINE = "#e3e3dd"
CATS_UNIT = ""
GEOM = {
    "d": dict(W_=720, H_=340, L=112, R=692, T=34, B=286),
    "m": dict(W_=360, H_=430, L=30, R=350, T=26, B=352),
}
W_, H_, L, R, T, B = 720, 340, 112, 692, 34, 286


def set_geom(mode):
    """Two layouts, one drawing routine: desktop 720x340, portrait 360x430."""
    global W_, H_, L, R, T, B
    g = GEOM[mode]
    W_, H_, L, R, T, B = g["W_"], g["H_"], g["L"], g["R"], g["T"], g["B"]


def bars_v(*a, **k):
    set_geom("d"); d = _bars_v(*a, **k).replace('role="img"', 'class="s-d" role="img"')
    set_geom("m"); m = _bars_v(*a, **k).replace('role="img"', 'class="s-m" role="img"')
    set_geom("d")
    return d + m


def bars_h(*a, **k):
    set_geom("d"); d = _bars_h(*a, **k).replace('role="img"', 'class="s-d" role="img"')
    set_geom("m"); m = _bars_h(*a, **k).replace('role="img"', 'class="s-m" role="img"')
    set_geom("d")
    return d + m


def card(title, unit, svg, source):
    return (f'<figure class="card"><h3>{title}</h3><p class="unit">{unit}</p>'
            f'<div class="plot chart">{svg}</div><p class="src">Source: {source}</p></figure>')


def _bars_v(cats, vals, labels, accent_i=0, ymax=None, dp=0, suffix=""):
    """Distribution: counts by band. Value-axis name at the axis origin, hairline grid."""
    ymax = ymax or max(vals) * 1.18
    n = len(cats)
    step = (R - L) / n
    bw = min(96, step * 0.52)
    unit = "per cent" if suffix == "%" else "cases"
    out = [f'<svg viewBox="0 0 {W_} {H_}" role="img" preserveAspectRatio="xMidYMid meet">']
    out.append(f'<text class="axname" x="{L}" y="{T-14}">{unit}</text>')
    for g in range(5):
        y = B - (B - T) * g / 4
        out.append(f'<line x1="{L}" y1="{y:.1f}" x2="{R}" y2="{y:.1f}" stroke="{LINE}" stroke-width="1"/>')
        out.append(f'<text class="ax" x="{L-10}" y="{y+4:.1f}" text-anchor="end">{fmt(ymax*g/4,dp)}</text>')
    for i, (c, val) in enumerate(zip(cats, vals)):
        cx = L + step * (i + 0.5)
        h = (B - T) * val / ymax
        fill = MAIN if i == accent_i else NEUTRAL
        out.append(f'<rect x="{cx-bw/2:.1f}" y="{B-h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{fill}" rx="2"/>')
        out.append(f'<text class="vlm" x="{cx:.1f}" y="{B-h-10:.1f}">{labels[i]}{suffix}</text>')
        out.append(f'<text class="cat" x="{cx:.1f}" y="{B+26}">{c}</text>')
    out.append('</svg>')
    return "".join(out)


def _bars_h(cats, vals, labels, accent_i=None, suffix=""):
    """Ranking: horizontal bars, sorted descending, zero baseline, no vertical gridlines.

    The claim bar is the largest value and takes the one saturated hue; every other
    bar is context and takes the neutral. A bar that is neither the claim nor beside
    it never gets a colour, because colour here means a value.
    """
    rows = sorted(zip(cats, vals, labels), key=lambda r: -r[1])
    # accent_i is an index into the ORIGINAL order: it names the bar that carries the
    # claim, which is often not the largest. Sorting must not move the colour to the top.
    claim_val = vals[accent_i] if accent_i is not None else max(vals)
    xmax = max(vals) * 1.28
    n = len(rows)
    step = (B - T) / n
    bh = min(30, step * 0.5)
    out = [f'<svg viewBox="0 0 {W_} {H_}" role="img" preserveAspectRatio="xMidYMid meet">']
    unit = "per cent" if suffix == "%" else "index"
    out.append(f'<text class="axname" x="{L}" y="{T-14}">{unit}</text>')
    out.append(f'<line x1="{L}" y1="{T}" x2="{L}" y2="{B}" stroke="{LINE}" stroke-width="1"/>')
    for i, (c, val, lab) in enumerate(rows):
        cy = T + step * (i + 0.5)
        w = (R - L - 56) * val / xmax
        fill = MAIN if abs(val - claim_val) < 1e-9 else NEUTRAL
        out.append(f'<rect x="{L}" y="{cy-bh/2:.1f}" width="{w:.1f}" height="{bh:.1f}" fill="{fill}" rx="2"/>')
        out.append(f'<text class="vlm" x="{L+w+12:.1f}" y="{cy+5:.1f}" style="text-anchor:start">{lab}{suffix}</text>')
        c = c if len(c) <= 26 else c[:25].rstrip(" ,") + "\u2026"
        out.append(f'<text class="cat" x="{L}" y="{cy-bh/2-8:.1f}" style="text-anchor:start">{c}</text>')
    out.append('</svg>')
    return "".join(out)


# ---------- derived ----------
CASES = [(k[6:], v(k)) for k in LEDGER if k.startswith("omega_") and not k.startswith("omega_bin_")
         and k not in ("omega_electricity_existing", "omega_means_tested", "omega_geographic",
                       "omega_cases", "omega_cases_below_neutral", "omega_median")]
CASES.sort(key=lambda r: r[1])


def label(name):
    return name.replace("_", " ").title()


def statband(items, kpi=False):
    cells = "".join(
        '<div class="kpi"><div class="stat"><b>{}</b><span>{}</span></div></div>'.format(b, t)
        if kpi else
        '<div class="stat"><b>{}</b><span>{}</span></div>'.format(b, t) for b, t in items)
    return '<div class="stats">' + cells + '</div>' 


def table(headers, rows, cls=""):
    h = "".join(f"<th>{x}</th>" for x in headers)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tablewrap"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


# ---------- page 1: the claim ----------
hook_chart = card(
    "Nigeria pays 80% of its tariff support to the richest 40%",
    "Share of spending on tariff shortfalls by household group, Nigeria (%).",
    bars_h(["Top 40%", "Bottom 40%", "Poorest 20%"],
           [v("nigeria_top40_share"), v("nigeria_bottom40_share"), v("nigeria_poorest20_share")],
           [fmt(v("nigeria_top40_share"), 0), fmt(v("nigeria_bottom40_share"), 0),
            fmt(v("nigeria_poorest20_share"), 0)], accent_i=0, suffix="%"),
    src("nigeria_top40_share", "nigeria_bottom40_share"))

strip = card(
    "Nine of 22 cases fall between 0.60 and 0.79",
    "(cases) Electricity subsidy cases by benefit index band, 1.00 neutral.",
    bars_v(["0.0-0.39", "0.40-0.59", "0.60-0.79", "0.80-0.99", "1.00"],
           [v("omega_bin_00_40"), v("omega_bin_40_60"), v("omega_bin_60_80"),
            v("omega_bin_80_99"), v("omega_bin_100")],
           [fmt(v("omega_bin_00_40"), 0), fmt(v("omega_bin_40_60"), 0), fmt(v("omega_bin_60_80"), 0),
            fmt(v("omega_bin_80_99"), 0), fmt(v("omega_bin_100"), 0)],
           accent_i=2, ymax=12, suffix=""),
    src("omega_cases"))

turn_chart = card(
    "The best case reaches 1.00 and nothing passes it",
    "(index) Weakest, median and strongest of the 22 measured cases.",
    bars_h(["Guatemala", "Median case", "Gujarat"],
           [v("omega_guatemala"), v("omega_median"), v("omega_gujarat")],
           [fmt(v("omega_guatemala"), 2), fmt(v("omega_median"), 2), fmt(v("omega_gujarat"), 2)],
           accent_i=2, suffix=""),
    src("omega_guatemala", "omega_gujarat"))

res_chart = card(
    "Means testing carries the poorest 40% past a fair share",
    "Benefit index by targeting method, electricity (1.00 neutral).",
    bars_h(["Quantity", "Geographic", "Means-tested"],
           [v("omega_electricity_existing"), v("omega_geographic"), v("omega_means_tested")],
           [fmt(v("omega_electricity_existing"), 2), fmt(v("omega_geographic"), 2),
            fmt(v("omega_means_tested"), 2)], accent_i=2, suffix=""),
    src("omega_electricity_existing", "omega_means_tested"))

res_chart_ins = card(
    "A transfer reaches 123% where the price reaches 63%",
    "(index, 1.00 neutral) Targeting method, electricity.",
    bars_h(["Quantity", "Geographic", "Means-tested"],
           [v("omega_electricity_existing"), v("omega_geographic"), v("omega_means_tested")],
           [fmt(v("omega_electricity_existing"), 2), fmt(v("omega_geographic"), 2),
            fmt(v("omega_means_tested"), 2)], accent_i=2, suffix=""),
    src("omega_electricity_existing", "omega_means_tested"))

acts = [
    ("The richest 40% collect 80% of Nigeria's tariff support",
     ["Nigeria spends public money to hold the price of electricity below what it costs to supply. "
      "The stated purpose is to shield the household that cannot pay. The published distribution of that "
      "spending points the other way: four fifths of it lands on the richest two fifths of households, "
      "and the poorest fifth receives less than two percent.",
      "Nothing in the transfer asks how much a household earns. It is delivered inside the price, per "
      "kilowatt-hour, so the size of the payment is set by the size of the meter reading. A house with "
      "air conditioning and a second freezer is a better customer of the subsidy than a room with one lamp."],
     hook_chart),
    ("In 21 of 22 measured cases the poorest 40% get less than their share",
     ["Nigeria is not an outlier: twenty-two electricity subsidy cases have been measured with the same "
      "index, from Guatemala to Gujarat, and the median sits at 0.66. A value of one would mean the "
      "poorest 40% receive 40% of the benefit; the median case delivers 26%.",
      "The measurement is not a survey of intentions. It compares what each household pays with what its "
      "consumption costs to serve, then adds those differences up by income group. Where the poor are "
      "less likely to have a connection, or a meter, the index falls further, because a subsidy delivered "
      "through the tariff cannot reach a household that is not on the wire."],
     strip),
    ("Tuning the blocks moves 22 cases from 0.20 to neutral at best",
     ["A common repair is to shrink the cheap first block and raise the top one. Those cases measure how far "
      "that travels. At the bottom, a Guatemalan discount for households under 300 kWh a month, delivers an "
      "index of 0.20. Gujarat at the top reaches 1.00 exactly, a distribution no better than "
      "sending every household an equal cheque.",
      "The block structure is not the binding constraint. Coverage, metering and the fact that the rich "
      "consume more do most of the work, and none of those are tariff parameters. A government that redraws "
      "the blocks can move a regressive transfer to neutral, and no further."],
     turn_chart),
    ("A 2019 shortfall of 524 billion outran the 428 billion health budget",
     ["The transfer is not free, and it is not small. Nigeria's tariff shortfall reached 524 billion naira "
      "in 2019, against a federal health budget of 428 billion. Collection losses ran at 50% of revenue "
      "against the 26% the regulator allowed, so part of the bill pays for electricity that was never paid for.",
      "Jharkhand, a state of 33 million people, spent 984 crore rupees on residential electricity subsidies "
      "in 2019 and delivered a quarter of the benefit to the bottom 40%. The poorest fifth of households "
      "there spend 12.8% of income on electricity, against 3.7% for the richest fifth, so the transfer "
      "arrives after the affordability problem has already been paid for."],
     statband([("524", "billion naira of tariff shortfall in Nigeria, 2019"),
               ("428", "billion naira of federal health budget, same year"),
               ("50%", "collection and technical losses against 26% allowed")])),
    ("Means testing lifts the poorest 40% from 63% to 123% of a fair share",
     ["The same ledger carries the alternative, and the direction of the transfer reverses. Where a subsidy is allocated by an assessment of the "
      "household rather than by the meter, the measured index rises to 1.23, and geographic targeting "
      "lands at 0.90. The quantity-based cases average 0.63, against 1.23 where an assessment decides. "
      "the fiscal cost is set by the number of eligible households rather than by their consumption.",
      "Targeting carries its own cost, and it is paid in exclusion. Means-tested schemes exclude large numbers of poor households, "
      "between 75% and 98% in the cases measured, so the design has to buy coverage with simplicity. A "
      "lifeline block small enough to be cheap, paid for by a tariff that recovers cost above it, is the "
      "version that survives contact with a low-capacity registry."],
     res_chart),
]

acts_html = ""
for claim, paras, exhibit in acts:
    acts_html += ('<section class="act"><h2>' + claim + "</h2>" +
                  "".join(f"<p>{x}</p>" for x in paras) + exhibit + "</section>")

root = page("index.html", "Subsidy dollars reach the poorest at 66% \u00b7 2026", "The transfer",
            "Subsidy dollars reach the poorest at 66%",
            "Across 22 measured schemes on four continents, the payment follows the meter, and the meter belongs to the household that consumes most.",
            acts_html, "home")

# ---------- page 2: the numbers ----------
kpis = statband([("80%", "of Nigeria's tariff support reaches the richest 40%"),
                 ("2%", "of it reaches the poorest 20%"),
                 ("0.66", "median benefit index across 22 cases"),
                 ("1.00", "neutral: a share equal to the population")], kpi=True)

country_chart = card(
    "Two measured countries put 60% or more on the richest 40%",
    "Share of benefit (%). Top is the richest 40%, bottom the poorest 40%.",
    bars_h(["Nigeria top", "Nigeria bottom", "Jharkhand top", "Jharkhand bottom"],
           [v("nigeria_top40_share"), v("nigeria_bottom40_share"),
            v("jharkhand_top40_share"), v("jharkhand_bottom40_share")],
           [fmt(v("nigeria_top40_share"), 0), fmt(v("nigeria_bottom40_share"), 0),
            fmt(v("jharkhand_top40_share"), 0), fmt(v("jharkhand_bottom40_share"), 0)],
           accent_i=1, suffix="%"),
    src("nigeria_top40_share", "jharkhand_top40_share"))

case_rows = [[label(n), fmt(x, 2), fmt(x * 40, 1) + "%"] for n, x in sorted(CASES, key=lambda r: -r[1])]
case_table = table(["Case", "Benefit index", "Implied share to the poorest 40%"], case_rows)

dash_body = (
    '<section class="act"><h2>The median case delivers 26% of a fair share</h2>'
    '<p>The distribution has a shape that survives translation between currencies and tariff schedules. '
    'Four numbers carry it: the share reaching the top group, the share reaching the bottom, the median '
    'index across measured cases, and the value of the index at which a subsidy stops being regressive. '
    'Everything below is a country reading of those four numbers.</p>' + kpis +
    '<p>A benefit index of 1.00 means the poorest 40% of households receive 40% of the money. The median '
    'measured case delivers 26%, and the arithmetic is unforgiving: every point below one is a transfer '
    'that arrives at a household with more appliances than the household it was designed for.</p></section>'
    '<section class="act"><h2>Two countries, one direction: 60% and 80% to the top</h2>'
    '<p>Nigeria records the distribution of its tariff shortfall by household group, and Jharkhand records '
    'the distribution of a state subsidy from a survey of 900 households. The methods differ, the '
    'currencies differ, the tariff schedules differ, and the direction does not: the top two quintiles '
    'take 60% in Jharkhand and 80% in Nigeria, while the bottom two take 25% and 8%.</p>' + country_chart +
    '</section>'
    '<section class="act"><h2>The 22 measured cases run from 0.20 to neutral</h2>'
    '<p>Each measured case appears below with the index as published and the '
    'share it implies for the poorest 40%. The implied share is the index multiplied by 40, which is the '
    'arithmetic the source uses when it reports that Guatemala delivers 8% of its benefit to the poorest '
    'two quintiles.</p>' + case_table +
    '<p class="count">' + str(len(CASES)) + ' cases, one index, no case above neutral.</p></section>')

dash = page("incidence/index.html", "Who receives the subsidy, case by case \u00b7 2026", "The numbers",
            "Twenty-one of twenty-two cases fall below a fair share",
            "The index compares the share of benefit reaching the poorest 40% with their share of the population. One is neutral, and almost nothing reaches it.",
            dash_body, "dash")

# ---------- page 3: the decision ----------
ins_body = (
    '<section class="act"><h2>A published subsidy budget puts 80% with the top 40%</h2>'
    '<p>No ministry can defend a transfer it has not measured. Nigeria publishes the share of its tariff '
    'shortfall by household group, and that single table settles the argument: 80% of the spending reaches '
    'the richest 40%, and less than 2% reaches the poorest fifth. A government that publishes this number '
    'annually makes the reform arguable on evidence rather than on ideology. The decision it supports is to '
    'fund a targeted transfer out of the subsidy budget and cut the price support that pays the largest '
    'meters, and that is the argument the evidence carries.</p>'
    '<p>The measurement is cheap where a household survey already exists, and it needs no new registry. '
    'Consumption from the survey, multiplied by the gap between price and cost of supply, produces the '
    'same index the World Bank uses across 22 cases.</p>' + statband(
        [("80%", "to the richest 40% in Nigeria"),
         ("8%", "to the bottom 40%"),
         ("2%", "to the poorest 20%")]) + '</section>'
    '<section class="act"><h2>Means testing reaches 123% where the price reaches 63%</h2>'
    '<p>Means-tested electricity subsidies reach an index of 1.23 where quantity-based ones reach 0.63, and '
    'the difference is the instrument rather than the budget. Money spent through the tariff is rationed by '
    'consumption; money spent through an assessment is rationed by eligibility, so the same envelope can '
    'be concentrated on households below a threshold.</p>'
    '<p>The design constraint is exclusion. Means-tested schemes miss between 75% and 98% of poor '
    'households in the cases measured, which is why the transfer has to be simple enough to administer '
    'and generous enough to matter, and why a cost-recovering tariff above a small lifeline block is the '
    'usual companion.' + res_chart_ins + '</section>'
    '<section class="act"><h2>Capping the tariff at 300 kWh frees 306 crore rupees</h2>'
    '<p>Jharkhand spends 984 crore rupees a year on residential electricity subsidies and could release '
    '306 crore of it by restricting the benefit above 300 kWh a month, a level few poor households reach. '
    'A saving without a destination is a cut, so the proposal pairs the tariff change with the transfer it '
    'funds, and the pairing is what makes it survivable in a state assembly.</p>'
    + table(["Instrument", "Size", "Where it lands"],
            [["Targeted transfer", "123% of a fair share", "Households below a published threshold"],
             ["Geographic targeting", "90% of a fair share", "Regions with concentrated poverty"],
             ["Quantity targeting", "63% of a fair share", "Whoever consumes most"]]) + '</section>')

# ---------- page 2: mechanism ----------
mech_body = (
    '<section class="act"><h2>Nigeria pays the richest 40% 10 times what the poorest collect</h2>'
    '<p>The tariff shortfall in Nigeria sends 80% of its spending to the richest 40% of households and 8% '
    'to the bottom 40%, while the poorest fifth receives less than 2%. Jharkhand, measured separately, '
    'sends 60% to the richest 40% and 25% to the bottom 40%. Both transfers are quantity-based, because '
    'the state pays a share of every kilowatt-hour sold, which means the meter decides the size of the '
    'payment rather than the income of the household behind it. Consumption is the means test.</p>'
    + card("Subsidy share reaches 8% for Nigeria\u2019s poorest 40% and 25% in Jharkhand",
           "Percent of the transfer received by each income group (%).",
           bars_h(["Nigeria richest 40%", "Nigeria poorest 40%", "Jharkhand richest 40%", "Jharkhand poorest 40%"],
                  [v("nigeria_top40_share"), v("nigeria_bottom40_share"),
                   v("jharkhand_top40_share"), v("jharkhand_bottom40_share")],
                  ["80%", "8%", "60%", "25%"], accent_i=1, suffix="%"),
           src("nigeria_top40_share", "jharkhand_top40_share"))
    + '</section>'
    '<section class="act"><h2>A per-unit transfer makes the poor spend 12.8% of income against 3.7%</h2>'
    '<p>In Jharkhand the poorest fifth spent 12.8% of household income on residential electricity while the '
    'richest fifth spent 3.7%. A payment made per unit therefore covers a large share of a small bill and a '
    'small share of a large one. The household that needs the most help carries the heaviest relative cost '
    'and receives the smaller absolute transfer.</p></section>'
    '<section class="act"><h2>Fiscal cost follows consumption, at 524 billion against a 428 billion health budget</h2>'
    '<p>Nigeria\u2019s tariff shortfall reached 524 billion naira in 2019, against a federal health budget of '
    '428 billion for the same year. Jharkhand spent 984 crore rupees on residential electricity in the year '
    'studied. Because the payment is made per unit, the bill rises with the quantity sold, so the state that '
    'consumes more pays more whatever its poverty rate.</p></section>'
)
mech = page("mechanism/index.html", "The meter decides who collects 80% of the subsidy \u00b7 2026",
            "The block structure",
            "The meter decides who collects 80% of the subsidy",
            "A quantity-based transfer pays per kilowatt-hour, so the share a household collects tracks its consumption: 80% to the richest 40% in Nigeria, 60% in Jharkhand.",
            mech_body, "mech")

ins = page("alternative/index.html", "Fund a transfer, not a price \u00b7 2026", "What works",
           "Fund a transfer, not a price",
           "Publish who receives the money, move the 80% that misses the poor out of the tariff, and name what the saving buys.",
           ins_body, "insights")

# ---------- page 4: sources ----------
docs = {}
for r in LEDGER.values():
    key = (r["publisher"], r["document"], r["date"], r["url"])
    docs[key] = docs.get(key, 0) + 1
NDOCS = len(docs)
ref_rows = [[r["figure"], r["value"], html.escape(r["unit"]),
             f'<a href="{r["url"]}">{r["publisher"]}</a>', r["kind"]] for r in
            sorted(LEDGER.values(), key=lambda r: (r["publisher"], r["figure"]))]
ref_body = ('<section class="act"><h2>' + str(len(LEDGER)) + ' figures from ' + str(NDOCS) +
            ' documents</h2><p>The ledger is the only source a page may draw from. Each row is one figure, '
            'with the publisher, the document, the edition date, the URL and whether the value was read in '
            'the document or computed from other rows. A computed row carries its formula in the note '
            'column, so the arithmetic can be repeated rather than trusted.</p>'
            '<div class="tablewrap"><table><thead><tr><th>Figure</th><th>Value</th><th>Unit</th>'
            '<th>Publisher</th><th>Kind</th></tr></thead><tbody>' +
            "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in ref_rows) +
            '</tbody></table></div><p class="count">' + str(len(LEDGER)) + ' figures, ' +
            str(NDOCS) + ' documents</p>'
            '<p>Three rows are computed rather than quoted: the count of cases, the count below neutral, and '
            'the median index. Each note states the source table and the operation. The implied share to the '
            'poorest 40% shown on the numbers page is the published index multiplied by 40, which reproduces '
            'the 8% the source reports for Guatemala.</p>'
            '<p>One figure in the set is a ceiling rather than a measurement, and the note says so: Nigeria '
            'reports the poorest fifth at less than 2%, and the row is recorded at 2. The distinction matters '
            'when the number is quoted, because a ceiling flatters the case for reform by a small margin, and '
            'the case does not need the help.</p></section>')
refs = page("sources/index.html", "Sources and method \u00b7 2026", "Sources",
            str(NDOCS) + " documents carry every figure in the argument",
            "One rule across four pages: a figure without a publisher is not published, and a computed figure states its formula.",
            ref_body, "refs")


# ---------- page 5: the dashboard ----------
CASES_DESC = sorted(CASES, key=lambda r: -r[1])
MED = v("omega_median")


def case_label(name):
    return name.replace("_", " ").title()


def dots(vals):
    """Deviation strip: every case against the 1.00 neutral line. No categories, so no bar chart."""
    lo, hi = 0.20, 1.06
    x = lambda t: L + (R - L - 40) * (t - lo) / (hi - lo)
    out = [f'<svg viewBox="0 0 {W_} {H_}" role="img" preserveAspectRatio="xMidYMid meet">']
    out.append(f'<text class="axname" x="{L}" y="{T-14}">index, 1.00 is a fair share</text>')
    for tick in (0.2, 0.4, 0.6, 0.8, 1.0):
        out.append(f'<text class="ax" x="{x(tick):.1f}" y="{B-6:.1f}" text-anchor="middle">{tick:.1f}</text>')
    out.append(f'<line x1="{x(1.0):.1f}" y1="{T+6}" x2="{x(1.0):.1f}" y2="{B-20}" stroke="{INK}" stroke-width="1" stroke-dasharray="4 3"/>')
    out.append(f'<text class="ax" x="{x(1.0)-6:.1f}" y="{T+2}" text-anchor="end">neutral</text>')
    for i, (name, val) in enumerate(sorted(vals, key=lambda r: r[1])):
        cy = T + 26 + (i % 11) * 17 + (0 if i < 11 else 0)
        cx = x(val)
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.2" fill="{MAIN if i == len(vals)-1 else NEUTRAL}"/>')
    out.append('</svg>')
    return "".join(out)


def dots_pair(vals):
    set_geom("d"); d = dots(vals).replace('role="img"', 'class="s-d" role="img"')
    set_geom("m"); m = dots(vals).replace('role="img"', 'class="s-m" role="img"')
    set_geom("d")
    return d + m


def band_of(val):
    if val >= 0.995:
        return "100"
    if val >= 0.8:
        return "80-99"
    if val >= 0.6:
        return "60-79"
    if val >= 0.4:
        return "40-59"
    return "0-39"


rows = "".join(
    f'<tr data-band="{band_of(val)}"><td>{case_label(name)}</td>'
    f'<td class="num">{fmt(val, 2)}</td>'
    f'<td class="num">{fmt(val - 1.0, 2)}</td></tr>'
    for name, val in CASES_DESC)

board_body = (
    '<section class="act"><h2>Twenty-one of twenty-two cases sit below neutral</h2>'
    '<p>Every figure on this page is read from the same ledger as the text. Sort the table by index, or '
    'filter it to a band, and the counts above it recompute; nothing on the page is a picture of a number '
    'that the table does not carry. The strip plots each case against the 1.00 line, where a household '
    'group would receive a share equal to its size.</p>'
    '<div class="stats">'
    f'<div class="stat"><b>{fmt(v("omega_cases"), 0)}</b><span>cases measured</span></div>'
    f'<div class="stat"><b>{fmt(v("omega_cases_below_neutral"), 0)}</b><span>below the neutral line</span></div>'
    f'<div class="stat"><b>{fmt(MED, 2)}</b><span>median index</span></div>'
    f'<div class="stat"><b>{fmt(v("nigeria_bottom40_share"), 0)}%</b><span>to Nigeria\u2019s poorest 40%</span></div>'
    '</div></section>'
    '<section class="act"><h2>The distribution clusters between 0.60 and 0.79</h2>'
    + card("Nine of 22 cases fall between 0.60 and 0.79",
           "Cases by benefit index band, 1.00 neutral (cases).",
           bars_v(["0.0-0.39", "0.40-0.59", "0.60-0.79", "0.80-0.99", "1.00"],
                  [v("omega_bin_00_40"), v("omega_bin_40_60"), v("omega_bin_60_80"),
                   v("omega_bin_80_99"), v("omega_bin_100")],
                  [fmt(v("omega_bin_00_40"), 0), fmt(v("omega_bin_40_60"), 0),
                   fmt(v("omega_bin_60_80"), 0), fmt(v("omega_bin_80_99"), 0),
                   fmt(v("omega_bin_100"), 0)], accent_i=2, ymax=12),
           src("omega_cases"))
    + '</section>'
    '<section class="act"><h2>Every case, with the gap to a fair share</h2>'
    + card("The weakest case collects a fifth of a fair share",
           "Benefit index and gap to neutral, 22 cases (index).",
           dots_pair(CASES),
           src("omega_cases", "omega_cases_below_neutral"))
    + '<div class="filterbar"><label for="band">Band</label>'
      '<select id="band"><option value="">All cases</option>'
      '<option value="100">1.00 exactly</option><option value="80-99">0.80 to 0.99</option>'
      '<option value="60-79">0.60 to 0.79</option><option value="40-59">0.40 to 0.59</option>'
      '<option value="0-39">below 0.40</option></select>'
      '<span class="bstat" id="bstat">22 of 22 cases shown, 21 below neutral</span></div>'
    '<div class="tablewrap"><table id="btable"><thead><tr><th data-sort="0">Case</th>'
    '<th data-sort="1" class="num">Index</th><th data-sort="2" class="num">Gap to 1.00</th></tr></thead>'
    f'<tbody>{rows}</tbody></table></div>'
    '<script>(function(){{var t=document.getElementById("btable"),body=t.tBodies[0],'
    'sel=document.getElementById("band"),out=document.getElementById("bstat");'
    'function paint(){{var rows=[].slice.call(body.rows),shown=rows.filter(function(r){{return r.style.display!=="none";}});'
    'var below=shown.filter(function(r){{return parseFloat(r.cells[1].textContent)<1;}}).length;'
    'out.textContent=shown.length+" of "+rows.length+" cases shown, "+below+" below neutral";}}'
    'sel.addEventListener("change",function(){{var v=sel.value;[].forEach.call(body.rows,function(r){{'
    'r.style.display=(!v||r.getAttribute("data-band")===v)?"":"none";}});paint();}});'
    '[].forEach.call(t.tHead.rows[0].cells,function(th,i){{var dir=1;th.style.cursor="pointer";'
    'th.addEventListener("click",function(){{dir=-dir;var rows=[].slice.call(body.rows);'
    'rows.sort(function(a,b){{var x=a.cells[i].textContent,y=b.cells[i].textContent;'
    'var nx=parseFloat(x),ny=parseFloat(y);return (isNaN(nx)||isNaN(ny)?x.localeCompare(y):nx-ny)*dir;}});'
    'rows.forEach(function(r){{body.appendChild(r);}});paint();}});}});paint();}})();</script>'
    '</section>')

board = page("dashboard/index.html", "Dashboard \u00b7 2026", "Dashboard",
             "Twenty-two cases, against a fair share of 1.00",
             "Sort the table or filter it to a band; the counts above recompute from the rows on screen.",
             board_body, "board")

for name, html_out in (("index.html", root), ("mechanism/index.html", mech),
                       ("alternative/index.html", ins),
                       ("dashboard/index.html", board), ("incidence/index.html", dash),
                       ("sources/index.html", refs)):
    (W / name).parent.mkdir(parents=True, exist_ok=True)
    (W / name).write_text(html_out)
    print("wrote", name)
