"""Build the /dashboard/ page in the DashElectrify shell.

The article pages are editorial; this one is an application. It borrows the
DashElectrify surface wholesale: its stylesheet, its type stack, its tab row,
its KPI cards, its graphite ground. The data is the tariff-incidence ledger and
nothing else, so every number on screen is one the article already cites.

The stylesheet is scoped under `.de` at build time, because the article shell
also defines `body`, `h1` and `.card`, and an unscoped app would repaint the
whole site.
"""
from __future__ import annotations

import csv
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENDOR = ROOT / "vendor"


def ledger() -> dict[str, dict]:
    with open(ROOT / "data" / "ledger.csv", newline="") as fh:
        return {r["figure"]: r for r in csv.DictReader(fh)}


L = ledger()


def v(key: str) -> float:
    return float(L[key]["value"])


def f1(x: float) -> str:
    return f"{x:.1f}"


def f2(x: float) -> str:
    return f"{x:.2f}"


CASE_KEYS = [k for k in L if k.startswith("omega_") and not k.startswith("omega_bin_")
             and k not in ("omega_electricity_existing", "omega_means_tested",
                           "omega_geographic", "omega_cases",
                           "omega_cases_below_neutral", "omega_median")]
CASES = sorted(((k[6:].replace("_", " ").title(), v(k)) for k in CASE_KEYS), key=lambda r: r[1])
N = len(CASES)
BELOW = sum(1 for _, x in CASES if x < 1.0)
MED = v("omega_median")


def scope_css(css: str) -> str:
    """Prefix every selector with `.de `, recursing into @media, leaving @keyframes alone."""
    def walk(block: str) -> str:
        out, i = [], 0
        while i < len(block):
            at = block.find("@media", i)
            brace = block.find("{", i)
            if at != -1 and (brace == -1 or at < brace):
                inner_start = block.find("{", at)
                depth, j = 1, inner_start + 1
                while depth:
                    if block[j] == "{":
                        depth += 1
                    elif block[j] == "}":
                        depth -= 1
                    j += 1
                head = block[at:inner_start]
                out.append(f"{head}{{{walk(block[inner_start + 1:j - 1])}}}")
                i = j
                continue
            if brace == -1:
                break
            sel = block[i:brace].strip()
            close = block.find("}", brace)
            body = block[brace + 1:close]
            if "feTurbulence" in body or "data:image/svg+xml" in body:
                i = close + 1
                continue
            if sel.startswith(":root"):
                out.append(f"{sel.replace(':root', '.de')}{{{body}}}")
                i = close + 1
                continue
            if sel.startswith("@") or sel.startswith("html"):
                out.append(f"{sel}{{{body}}}")
            else:
                parts = []
                for s in sel.split(","):
                    s = s.strip()
                    if not s:
                        continue
                    if s in ("body", "*", "html", "html,body"):
                        parts.append(".de")
                    elif s.startswith("body "):
                        parts.append(".de " + s[5:])
                    elif s.startswith("html "):
                        parts.append(".de " + s[5:])
                    else:
                        parts.append(".de " + s)
                out.append(",".join(parts) + "{" + body + "}")
            i = close + 1
        return "".join(out)

    css = re.sub(r"@font-face\{[^}]*\}", "", css)
    css = re.sub(r"@keyframes[^{]*\{(?:[^{}]|\{[^{}]*\})*\}\s*\}", "", css)
    return walk(css)


FONTS = """
@font-face{font-family:"Instrument Sans";src:url(../vendor/fonts/instrument-sans.woff2) format("woff2");
  font-weight:400 700;font-style:normal;font-display:swap}
@font-face{font-family:"Bricolage Grotesque";src:url(../vendor/fonts/bricolage-grotesque.woff2) format("woff2");
  font-weight:400 800;font-style:normal;font-display:swap}
"""

APP_CSS = """
.de[data-theme="dark"]{color-scheme:dark;--bg:#0a1220;--surface:#111c2c;--surface2:#18253a;--line:#2f4460;
  --ink:#edf3fc;--muted:#b4c3d6;--accent:#4a8cff;--accent-ink:#f4f8ff;--accent2:#f0b45a;
  --e1:inset 0 1px 0 rgba(255,255,255,.07),0 1px 2px rgba(0,0,0,.4);
  --e2:inset 0 1px 0 rgba(255,255,255,.07),0 2px 4px rgba(0,0,0,.35),0 14px 34px rgba(0,0,0,.4)}
.de[data-theme="light"]{color-scheme:light;--bg:#f4f6fa;--surface:#ffffff;--surface2:#eef1f6;--line:#d6dde8;
  --ink:#101a26;--muted:#5a6b80;--accent:#00463d;--accent-ink:#f4fffc;--accent2:#a86a12;
  --e1:0 1px 2px rgba(16,24,32,.08);--e2:0 2px 4px rgba(16,24,32,.08),0 14px 34px rgba(16,24,32,.10)}
.de{--pad:28px;background:var(--bg);color:var(--ink);border-radius:14px;padding:var(--pad);
    font-family:"Instrument Sans",Figtree,sans-serif;margin:8px 0 0}
.de .kpis{margin:22px 0 18px}
.de .kpi{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px 16px;box-shadow:var(--e1)}
.de .kpi .n{font-family:"Bricolage Grotesque",sans-serif;font-size:clamp(22px,2.4vw,27px);font-weight:600;line-height:1.05}
.de .kpi .l{font-size:12px;color:var(--muted);margin-top:6px}
.de .kpi .u{font-size:.55em;font-weight:600;color:var(--muted);margin-left:2px}
.de .panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:0 0 16px}
.de .panel.card{height:auto !important;min-height:0 !important;max-height:none !important}
.de .plot{height:auto !important;min-height:0 !important;max-height:none !important;overflow:visible}
.de .panel h2.ct{margin:0 0 6px;font-size:18px;line-height:1.25;font-weight:600;letter-spacing:-.015em;max-width:46ch}
.de .panel{margin:0 0 16px}
.de .panel p.sub{margin:0 0 16px;font-size:13px;color:#8fa8b8}
.de .panel p.src{margin:12px 0 0;font-size:12.5px;color:#8fa8b8}
.de svg text{fill:#c2d0e2;font-size:12px;font-family:"Instrument Sans",sans-serif}
.de .tab{padding:10px 14px;margin:0 4px 0 0;font-size:14px;font-weight:600;color:#c9d6e6;cursor:pointer;border-radius:9px 9px 0 0}
.de .tab.on{color:#ffffff;background:var(--surface2);border-bottom-color:var(--accent);box-shadow:inset 0 2px 0 var(--accent)}
.de .tabs{display:flex;gap:0;border-bottom:1px solid var(--line);margin:22px 0 14px;padding-top:4px}
.de .tabpane[hidden]{display:none}
.de .tb{width:100%;border-collapse:collapse;font-size:13px}
.de .tb th{text-align:left;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);
    font-weight:600;padding:9px 10px;border-bottom:1px solid var(--line);cursor:pointer}
.de .tb td{padding:8px 10px;border-bottom:1px solid color-mix(in srgb,var(--line) 55%,transparent);font-variant-numeric:tabular-nums}
.de .tb tr:last-child td{border-bottom:0}
.de .tb .n{text-align:right}
.de .bar{height:6px;border-radius:3px;background:var(--accent);display:inline-block;vertical-align:middle}
.de .toolbar{display:flex;gap:10px;align-items:center;margin:0 0 10px;font-size:12.5px;color:var(--muted)}
.de .toolbar select{font:inherit;font-size:12.5px;padding:6px 9px;border-radius:9px;border:1px solid var(--line);
    background:var(--surface2);color:var(--ink)}
.de .thead{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin:0 0 14px}
.de .mark{width:38px;height:38px;border-radius:11px;background:var(--accent);color:var(--accent-ink);
    display:grid;place-items:center;font-family:"Bricolage Grotesque",sans-serif;font-weight:700;font-size:15px}
.de h1{font-size:clamp(21px,2.2vw,27px);margin:0;letter-spacing:-.02em;font-family:"Bricolage Grotesque",sans-serif}
.de .sub{font-size:12.5px;color:var(--muted);margin:4px 0 0;max-width:70ch}
@media(max-width:760px){
  .de{--pad:16px}
  .de .plot{overflow-x:auto;overflow-y:hidden}
  .de .plot svg{min-width:880px}
  .de .panel h2.ct{font-size:16px}
  .de .kpis{grid-template-columns:1fr 1fr}
  .de .tabs{overflow-x:auto}
  .de .tab{margin-right:14px;font-size:12.5px}
}
"""



# ---- chart tokens, from chart-system section 2b (dark ground) -----------------
INK, MUTED, HAIR, SURF = "#eef4f8", "#8fa8b8", "#1c3543", "#132630"
MAIN, ACCENT, NEUTRAL = "#0073a7", "#f3913a", "#c3ccd4"

PLOT_L, PLOT_R = 186, 928          # ladder plot rectangle, px in a 1000 box
VALUE_X = 946


def svg_open(w, h, label):
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}" role="img" '
            f'aria-label="{html.escape(label)}" style="display:block;width:100%;height:auto">')


def axis_name(x, y, text):
    return (f'<text class="axname" x="{x}" y="{y}" font-size="12" font-weight="600" fill="{MUTED}" '
            f'letter-spacing=".04em">{html.escape(text)}</text>')


def ladder() -> str:
    """Every case as a dot against the 1.00 line. Deviation chart: no bar, no zero axis."""
    lo, hi = 0.15, 1.05
    x = lambda v: PLOT_L + (PLOT_R - PLOT_L) * (v - lo) / (hi - lo)
    top, row = 42, 21
    h = top + len(CASES) * row + 20
    out = [svg_open(1000, h, "Benefit index for each of 22 electricity subsidy cases")]
    out.append(axis_name(PLOT_L - 168, 22, "index"))
    for tick in (0.2, 0.4, 0.6, 0.8, 1.0):
        out.append(f'<line x1="{x(tick):.1f}" y1="{top-6}" x2="{x(tick):.1f}" y2="{h-22}" '
                   f'stroke="{HAIR}" stroke-width="1"/>')
    out.append(f'<line x1="{x(1.0):.1f}" y1="{top-6}" x2="{x(1.0):.1f}" y2="{h-22}" '
               f'stroke="{MUTED}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    for i, (name, val) in enumerate(CASES):
        cy = top + i * row + 8
        main = val >= 0.995
        out.append(f'<text x="{PLOT_L-12}" y="{cy+4}" text-anchor="end" font-size="11.5" '
                   f'fill="{INK if main else MUTED}">{html.escape(name)}</text>')
        out.append(f'<circle cx="{x(val):.1f}" cy="{cy}" r="4.5" fill="{MAIN if main else NEUTRAL}"/>')
        out.append(f'<text x="{VALUE_X}" y="{cy+4}" font-size="12" fill="{INK if main else MUTED}" '
                   f'font-variant-numeric="tabular-nums">{val:.2f}</text>')
    for tick in (0.2, 0.4, 0.6, 0.8, 1.0):
        out.append(f'<text x="{x(tick):.1f}" y="{h-4}" text-anchor="middle" font-size="12.5" '
                   f'fill="{MUTED}">{tick:.1f}</text>')
    out.append("</svg>")
    return "".join(out)


def histogram() -> str:
    """Counts by band. Columns, counts on top, click a column to filter the table."""
    bins = [("0.00-0.39", v("omega_bin_00_40")), ("0.40-0.59", v("omega_bin_40_60")),
            ("0.60-0.79", v("omega_bin_60_80")), ("0.80-0.99", v("omega_bin_80_99")),
            ("1.00", v("omega_bin_100"))]
    W_, H_ = 1000, 250
    base, top, ymax = 196, 52, 10
    slot = (PLOT_R - PLOT_L) / len(bins)
    bw = min(96, slot * 0.5)
    y = lambda n: base - (base - top) * n / ymax
    out = [svg_open(W_, H_, "Cases by benefit-index band")]
    out.append(axis_name(PLOT_L - 34, top - 10, "cases"))
    for n in (0, 3, 6, 9):
        out.append(f'<line x1="{PLOT_L-16}" y1="{y(n):.1f}" x2="{PLOT_R}" y2="{y(n):.1f}" '
                   f'stroke="{HAIR}" stroke-width="1"/>')
        out.append(f'<text x="{PLOT_L-22}" y="{y(n)+4:.1f}" text-anchor="end" font-size="11.5" '
                   f'fill="{MUTED}">{n}</text>')
    for i, (label, n) in enumerate(bins):
        cx = PLOT_L + slot * (i + 0.5)
        hot = label == "0.60-0.79"
        out.append(f'<g class="bin" data-band="{label}" style="cursor:pointer">')
        out.append(f'<rect x="{cx-bw/2:.1f}" y="{y(n):.1f}" width="{bw:.1f}" height="{base-y(n):.1f}" '
                   f'fill="{MAIN if hot else "#2c4657"}" rx="2"/>')
        out.append(f'<text x="{cx:.1f}" y="{y(n)-9:.1f}" text-anchor="middle" font-size="13" '
                   f'font-weight="600" fill="{INK}">{int(n)}</text>')
        out.append(f'<text x="{cx:.1f}" y="{base+18:.1f}" text-anchor="middle" font-size="12.5" '
                   f'fill="{MUTED}">{label}</text>')
        out.append('</g>')
    out.append("</svg>")
    return "".join(out)


def groups() -> str:
    """Poorest against richest, two countries, one 0-100 scale, labels direct."""
    rows = [("Nigeria", v("nigeria_top40_share"), v("nigeria_bottom40_share")),
            ("Jharkhand", v("jharkhand_top40_share"), v("jharkhand_bottom40_share"))]
    W_, H_ = 1000, 270
    L_, R_ = 150, 880
    top, band, gap = 56, 26, 34
    x = lambda p: L_ + (R_ - L_) * p / 100
    out = [svg_open(W_, H_, "Share of the subsidy transfer by income group")]
    out.append(axis_name(L_, top - 14, "share of transfer, per cent"))
    for p in (0, 25, 50, 75, 100):
        out.append(f'<line x1="{x(p):.1f}" y1="{top-6}" x2="{x(p):.1f}" y2="{H_-52}" '
                   f'stroke="{HAIR}" stroke-width="1"/>')
        out.append(f'<text x="{x(p):.1f}" y="{H_-32}" text-anchor="middle" font-size="12.5" '
                   f'fill="{MUTED}">{p}%</text>')
    for i, (country, rich, poor) in enumerate(rows):
        y0 = top + i * (2 * band + gap)
        out.append(f'<text x="{L_-14}" y="{y0+band+4}" text-anchor="end" font-size="12.5" fill="{INK}">{country}</text>')
        for j, (lbl, val, col) in enumerate((("richest 40%", rich, MAIN), ("poorest 40%", poor, ACCENT))):
            yy = y0 + j * band
            out.append(f'<rect x="{L_}" y="{yy}" width="{x(val)-L_:.1f}" height="20" fill="{col}" rx="2"/>')
            out.append(f'<text x="{x(val)+10:.1f}" y="{yy+14}" font-size="12" fill="{INK}">'
                       f'{val:.0f}% <tspan fill="{MUTED}">{lbl}</tspan></text>')
    out.append("</svg>")
    return "".join(out)


def instruments() -> str:
    """Three instruments against the same 1.00 line. Dot plot, not bars from zero."""
    rows = [("Existing consumption subsidy", v("omega_electricity_existing")),
            ("Geographic targeting", v("omega_geographic")),
            ("Means testing", v("omega_means_tested"))]
    W_, H_ = 1000, 210
    L_, R_ = 250, 860
    lo, hi = 0.0, 1.4
    x = lambda val: L_ + (R_ - L_) * (val - lo) / (hi - lo)
    top, row = 52, 44
    out = [svg_open(W_, H_, "Benefit index by targeting instrument")]
    out.append(axis_name(L_, top - 18, "index"))
    for tk in (0, 0.5, 1.0, 1.4):
        out.append(f'<line x1="{x(tk):.1f}" y1="{top-8}" x2="{x(tk):.1f}" y2="{H_-32}" stroke="{HAIR}"/>')
        out.append(f'<text x="{x(tk):.1f}" y="{H_-14}" text-anchor="middle" font-size="12.5" fill="{MUTED}">{tk:.1f}</text>')
    out.append(f'<line x1="{x(1.0):.1f}" y1="{top-8}" x2="{x(1.0):.1f}" y2="{H_-32}" '
               f'stroke="{MUTED}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    for i, (name, val) in enumerate(rows):
        cy = top + i * row + 10
        out.append(f'<text x="{L_-16}" y="{cy+5}" text-anchor="end" font-size="12.5" fill="{INK}">{name}</text>')
        out.append(f'<circle cx="{x(val):.1f}" cy="{cy}" r="7" fill="{MAIN if val>=1 else NEUTRAL}"/>')
        out.append(f'<text x="{x(val)+14:.1f}" y="{cy+5}" font-size="12.5" fill="{INK}">{val:.2f}</text>')
    out.append("</svg>")
    return "".join(out)

def table_rows() -> str:
    rows = []
    for name, val in sorted(CASES, key=lambda r: -r[1]):
        gap = val - 1.0
        band = ("1.00" if val >= 0.995 else "0.80-0.99" if val >= 0.8 else
                "0.60-0.79" if val >= 0.6 else "0.40-0.59" if val >= 0.4 else "0.00-0.39")
        rows.append(
            f'<tr data-band="{band}"><td>{html.escape(name)}</td>'
            f'<td class="n">{f2(val)}</td><td class="n">{gap:+.2f}</td>'
            f'<td style="width:120px"><span class="bar" style="width:{max(2, val*100):.0f}%;'
            f'{"background:#90d7c8" if val>=0.995 else "background:#3b4a5a"}"></span></td></tr>')
    return "".join(rows)


JS = r"""
(function(){
  var tabs=[].slice.call(document.querySelectorAll('.de .tab'));
  tabs.forEach(function(t){
    t.addEventListener('click',function(){
      tabs.forEach(function(x){x.classList.remove('on');x.setAttribute('aria-selected','false');});
      t.classList.add('on');t.setAttribute('aria-selected','true');
      [].forEach.call(document.querySelectorAll('.de .tabpane'),function(p){p.hidden=true;});
      var pane=document.getElementById(t.getAttribute('data-pane'));
      if(pane){pane.hidden=false;}
    });
  });
  var tb=document.querySelector('.de .tb');
  if(tb){
    var body=tb.tBodies[0], sel=document.getElementById('dband'), stat=document.getElementById('dstat');
    function paint(){
      var rows=[].slice.call(body.rows);
      var shown=rows.filter(function(r){return r.style.display!=='none';});
      var below=shown.filter(function(r){return parseFloat(r.cells[1].textContent)<1;}).length;
      if(stat){stat.textContent=shown.length+' of '+rows.length+' cases shown, '+below+' below neutral';}
    }
    if(sel){sel.addEventListener('change',function(){
      [].forEach.call(body.rows,function(r){r.style.display=(!sel.value||r.getAttribute('data-band')===sel.value)?'':'none';});
      paint();});}
    [].forEach.call(tb.tHead.rows[0].cells,function(th,i){
      var dir=1;
      th.addEventListener('click',function(){
        dir=-dir;
        var rows=[].slice.call(body.rows);
        rows.sort(function(a,b){
          var x=a.cells[i].textContent,y=b.cells[i].textContent,nx=parseFloat(x),ny=parseFloat(y);
          return (isNaN(nx)||isNaN(ny)?x.localeCompare(y):nx-ny)*dir;});
        rows.forEach(function(r){body.appendChild(r);});paint();});
    });
    paint();
  }
  [].forEach.call(document.querySelectorAll('.de .bin'),function(g){
    g.addEventListener('click',function(){
      var sel=document.getElementById('dband');
      if(!sel){return;}
      sel.value=g.getAttribute('data-band');
      sel.dispatchEvent(new Event('change'));
      var tab=[].filter.call(document.querySelectorAll('.de .tab'),function(x){
        return x.getAttribute('data-pane')==='p-case';})[0];
      if(tab){tab.click();}
    });});
  var t=document.querySelector('.de .themebtn');
  if(t){t.addEventListener('click',function(){
    var app=document.querySelector('.de');
    var dark=app.getAttribute('data-theme')!=='light';
    app.setAttribute('data-theme',dark?'light':'dark');
    t.textContent=dark?'Dark':'Light';});}
})();
"""


def card(title: str, sub: str, svg: str, source: str) -> str:
    return (f'<figure class="panel card"><h2 class="ct">{title}</h2>'
            f'<p class="sub">{sub}</p><div class="plot">{svg}</div><p class="src">{source}</p></figure>')


def build_body() -> str:
    WB06 = "Source: World Bank (2006), WPS 3878, Table 1. n = 22 electricity subsidy cases."
    WB23 = "Source: World Bank (2023), Nigeria and Jharkhand tariff incidence tables."

    overview = (
        card("One of 22 cases reaches a fair share, and it is Gujarat",
             "index, 1.00 is a fair share &middot; 22 cases", ladder(), WB06)
        + card("Nine of 22 cases cluster between 0.60 and 0.79 of a fair share",
               "cases &middot; band of the benefit index &middot; click a column to filter the table",
               histogram(), WB06))
    table_panel = (
        '<figure class="panel card"><h2 class="ct">All 22 cases, sortable</h2>'
        '<p class="sub">index &middot; 22 cases &middot; band filter recomputes the count line</p>'
        '<div class="toolbar"><label for="dband">Band</label>'
        '<select id="dband"><option value="">All cases</option><option value="0.00-0.39">0.00 to 0.39</option>'
        '<option value="0.40-0.59">0.40 to 0.59</option><option value="0.60-0.79">0.60 to 0.79</option>'
        '<option value="0.80-0.99">0.80 to 0.99</option><option value="1.00">1.00 exactly</option></select>'
        '<span id="dstat" style="margin-left:auto"></span></div>'
        '<div class="plot"><table class="tb"><thead><tr><th>Case</th><th class="n">Index</th>'
        '<th class="n">Gap</th><th></th></tr></thead><tbody>' + table_rows() + '</tbody></table></div>'
        f'<p class="src">{WB06}</p></figure>')
    grp = card("The richest 40% take 80% of Nigeria&#8217;s transfer, ten times the poorest",
               "share of transfer, per cent &middot; two jurisdictions", groups(), WB23)
    ins = card("Means testing is the only instrument that clears a fair share",
               "index, 1.00 is a fair share &middot; three instruments", instruments(), WB06)

    body = (
        '<div class="de" data-theme="dark">'
        '<div class="thead"><div style="display:flex;gap:12px;align-items:center">'
        '<span class="mark">TI</span><div><h1>Tariff incidence</h1>'
        '<p class="sub" style="margin:4px 0 0;max-width:70ch">Twenty-two electricity subsidy cases '
        'scored against a fair share of the transfer. Every figure is read from the same ledger as the article.</p>'
        '</div></div><button class="themebtn" type="button" aria-label="Switch theme">Light</button></div>'
        '<div class="kpis">'
        f'<div class="kpi"><div class="n">{N}</div><div class="l">cases measured</div></div>'
        f'<div class="kpi"><div class="n">{BELOW}</div><div class="l">below a fair share</div></div>'
        f'<div class="kpi"><div class="n">{f2(MED)}</div><div class="l">median index</div></div>'
        f'<div class="kpi"><div class="n">{v("omega_geographic"):.2f}</div><div class="l">geographic targeting</div></div>'
        f'<div class="kpi"><div class="n">{v("omega_means_tested"):.2f}</div><div class="l">means testing</div></div>'
        '</div>'
        '<div class="tabs" role="tablist">'
        '<button class="tab on" data-pane="p-over" role="tab" aria-selected="true">Overview</button>'
        '<button class="tab" data-pane="p-case" role="tab" aria-selected="false">Cases</button>'
        '<button class="tab" data-pane="p-grp" role="tab" aria-selected="false">Income groups</button>'
        '<button class="tab" data-pane="p-ins" role="tab" aria-selected="false">Instruments</button>'
        '</div>'
        f'<div class="tabpane" id="p-over">{overview}</div>'
        f'<div class="tabpane" id="p-case" hidden>{table_panel}</div>'
        f'<div class="tabpane" id="p-grp" hidden>{grp}</div>'
        f'<div class="tabpane" id="p-ins" hidden>{ins}</div>'
        '<script>' + JS + '</script>'
        '</div>')
    return body


def build_page() -> tuple[str, str, str]:
    css = FONTS + APP_CSS + scope_css((VENDOR / "de.css").read_text())
    title = "Dashboard \u00b7 Tariff incidence"
    return title, css, build_body()
