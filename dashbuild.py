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
.de .panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px;margin:0 0 14px}
.de .panel h2{margin:0 0 2px;font-size:15px;font-weight:600;letter-spacing:-.01em}
.de .panel p{margin:0 0 12px;font-size:13px;color:#c2d0e2}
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
  .de .kpis{grid-template-columns:1fr 1fr}
  .de .tabs{overflow-x:auto}
  .de .tab{margin-right:14px;font-size:12.5px}
}
"""


def dot_strip(vals: list[tuple[str, float]], w=980, h=190) -> str:
    lo, hi = 0.15, 1.05
    L_, R_ = 42, w - 24
    X = lambda t: L_ + (R_ - L_) * (t - lo) / (hi - lo)
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}" role="img" aria-label="Case index against 1.00">']
    for tick in (0.2, 0.4, 0.6, 0.8, 1.0):
        out.append(f'<line x1="{X(tick):.1f}" y1="30" x2="{X(tick):.1f}" y2="140" stroke="#525252" stroke-opacity=".35"/>')
        out.append(f'<text x="{X(tick):.1f}" y="158" text-anchor="middle" font-size="13">{tick:.1f}</text>')
    out.append(f'<line x1="{X(1.0):.1f}" y1="24" x2="{X(1.0):.1f}" y2="146" stroke="#90d7c8" stroke-dasharray="4 3"/>')
    out.append(f'<text x="{X(1.0)-8:.1f}" y="20" text-anchor="end" font-size="13" fill="#90d7c8">neutral 1.00</text>')
    for i, (name, x) in enumerate(vals):
        row, col = divmod(i, 2)
        cy = 44 + row * 12
        cx = X(x) + (col * 2.2)
        fill = "#90d7c8" if x >= 0.995 else ("#f0b45a" if x < 0.4 else "#7f8b97")
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="{fill}"/>')
    out.append(f'<text x="{L_}" y="182" font-size="13">{N} cases, lowest {f2(CASES[0][1])} ({CASES[0][0]}), highest {f2(CASES[-1][1])} ({CASES[-1][0]})</text>')
    out.append("</svg>")
    legend = ('<div style="display:flex;gap:18px;font-size:12.5px;color:#b4c3d6;margin-top:6px">'
              '<span><i style="display:inline-block;width:9px;height:9px;border-radius:50%;background:#90d7c8;margin-right:6px"></i>reaches neutral</span>'
              '<span><i style="display:inline-block;width:9px;height:9px;border-radius:50%;background:#f0b45a;margin-right:6px"></i>below 0.40</span>'
              '<span><i style="display:inline-block;width:9px;height:9px;border-radius:50%;background:#7f8b97;margin-right:6px"></i>0.40 to 0.99</span></div>')
    return "".join(out) + legend


def band_bars() -> str:
    bins = [("0.00-0.39", v("omega_bin_00_40")), ("0.40-0.59", v("omega_bin_40_60")),
            ("0.60-0.79", v("omega_bin_60_80")), ("0.80-0.99", v("omega_bin_80_99")),
            ("1.00 exactly", v("omega_bin_100"))]
    top = max(b for _, b in bins)
    rows = []
    for label, b in bins:
        pct = (b / top) * 100
        rows.append(
            f'<div style="display:grid;grid-template-columns:92px 1fr 34px;gap:12px;align-items:center;margin:0 0 10px">'
            f'<span style="font-size:12px;color:var(--muted)">{label}</span>'
            f'<span class="bar" style="width:{pct:.1f}%;height:14px;border-radius:4px;{"background:#90d7c8" if label=="0.60-0.79" else "background:#3b4a5a"}"></span>'
            f'<span style="font-size:13px;text-align:right;font-variant-numeric:tabular-nums">{int(b)}</span></div>')
    return "".join(rows)


def group_bars() -> str:
    groups = [("Nigeria, richest 40%", v("nigeria_top40_share"), "%"),
              ("Nigeria, poorest 40%", v("nigeria_bottom40_share"), "%"),
              ("Jharkhand, richest 40%", v("jharkhand_top40_share"), "%"),
              ("Jharkhand, poorest 40%", v("jharkhand_bottom40_share"), "%")]
    rows = []
    for label, val, unit in groups:
        pct = val / 100 * 100
        hot = "40%" in label and "poorest" in label
        rows.append(
            f'<div style="display:grid;grid-template-columns:190px 1fr 44px;gap:12px;align-items:center;margin:0 0 10px">'
            f'<span style="font-size:12px;color:var(--muted)">{html.escape(label)}</span>'
            f'<span class="bar" style="width:{pct:.1f}%;height:14px;border-radius:4px;{"background:#f0b45a" if hot else "background:#3b4a5a"}"></span>'
            f'<span style="font-size:13px;text-align:right;font-variant-numeric:tabular-nums">{val:.0f}{unit}</span></div>')
    return "".join(rows)


def instrument_rows() -> str:
    inst = [("Existing consumption subsidy", v("omega_electricity_existing")),
            ("Geographic targeting", v("omega_geographic")),
            ("Means testing", v("omega_means_tested"))]
    rows = []
    for label, val in inst:
        pct = min(100, val / 1.3 * 100)
        col = "#90d7c8" if val >= 0.995 else "#3b4a5a"
        rows.append(
            f'<div style="display:grid;grid-template-columns:230px 1fr 52px;gap:12px;align-items:center;margin:0 0 10px">'
            f'<span style="font-size:12px;color:var(--muted)">{label}</span>'
            f'<span class="bar" style="width:{pct:.1f}%;height:14px;border-radius:4px;background:{col}"></span>'
            f'<span style="font-size:13px;text-align:right;font-variant-numeric:tabular-nums">{f2(val)}</span></div>')
    return "".join(rows)


def table_rows() -> str:
    rows = []
    for name, val in sorted(CASES, key=lambda r: -r[1]):
        gap = val - 1.0
        band = "100" if val >= 0.995 else "80-99" if val >= 0.8 else "60-79" if val >= 0.6 else "40-59" if val >= 0.4 else "0-39"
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
  var t=document.querySelector('.de .themebtn');
  if(t){t.addEventListener('click',function(){
    var app=document.querySelector('.de');
    var dark=app.getAttribute('data-theme')!=='light';
    app.setAttribute('data-theme',dark?'light':'dark');
    t.textContent=dark?'Dark':'Light';});}
})();
"""


def build_body() -> str:
    panel1 = (
        '<section class="panel"><h2>A fair share is 1.00, and only one case reaches it</h2>'
        '<p>Each dot is one of the 22 quantity-based electricity subsidy cases from the World Bank '
        'incidence table. Dots to the left of the dashed line mean the household group receives less '
        'than its share of the population.</p>' + dot_strip(CASES) + '</section>')
    panel2 = (
        '<section class="panel"><h2>Nine cases sit between 0.60 and 0.79</h2>'
        '<p>Count of cases by benefit-index band. The mass of the distribution is under three quarters '
        'of a fair share.</p>' + band_bars() + '</section>')
    panel3 = (
        '<section class="panel"><h2>The richest 40% collect ten times the poorest in Nigeria</h2>'
        '<p>Share of the subsidy transfer received by each income group, as published. Jharkhand repeats '
        'the pattern at a smaller amplitude.</p>' + group_bars() + '</section>')
    panel4 = (
        '<section class="panel"><h2>Targeting moves the index, and means testing moves it past neutral</h2>'
        '<p>Benefit index by instrument, same source table. Only means testing crosses 1.00.</p>'
        + instrument_rows() + '</section>')
    table_panel = (
        '<section class="panel"><h2>All 22 cases</h2>'
        '<div class="toolbar"><label for="dband">Band</label>'
        '<select id="dband"><option value="">All cases</option><option value="100">1.00 exactly</option>'
        '<option value="80-99">0.80 to 0.99</option><option value="60-79">0.60 to 0.79</option>'
        '<option value="40-59">0.40 to 0.59</option><option value="0-39">below 0.40</option></select>'
        '<span id="dstat" style="margin-left:auto"></span></div>'
        '<table class="tb"><thead><tr><th>Case</th><th class="n">Index</th>'
        '<th class="n">Gap</th><th></th></tr></thead><tbody>' + table_rows() + '</tbody></table></section>')

    body = (
        '<div class="de" data-theme="dark">'
        '<div class="thead"><div style="display:flex;gap:12px;align-items:center">'
        '<span class="mark">TI</span><div><h1>Tariff incidence</h1>'
        '<p class="sub">Twenty-two electricity subsidy cases scored against a fair share of the transfer. '
        'Every figure is read from the same ledger as the article.</p></div></div>'
        '<button class="themebtn" type="button" aria-label="Switch theme">Light</button></div>'
        '<div class="kpis">'
        f'<div class="kpi"><div class="n">{N}</div><div class="l">cases measured</div></div>'
        f'<div class="kpi"><div class="n">{BELOW}</div><div class="l">below the neutral line</div></div>'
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
        f'<div class="tabpane" id="p-over">{panel1}<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">{panel2}{panel3}</div></div>'
        f'<div class="tabpane" id="p-case" hidden>{table_panel}</div>'
        f'<div class="tabpane" id="p-grp" hidden>{panel3}</div>'
        f'<div class="tabpane" id="p-ins" hidden>{panel4}</div>'
        '<script>' + JS + '</script>'
        '</div>')
    return body


def build_page() -> tuple[str, str, str]:
    css = FONTS + APP_CSS + scope_css((VENDOR / "de.css").read_text())
    title = "Dashboard \u00b7 Tariff incidence"
    return title, css, build_body()
