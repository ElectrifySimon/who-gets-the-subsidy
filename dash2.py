"""Build the /dashboard/ page.

Design source: productivity/dashboard-designer. Card anatomy, plot chrome and
the ECharts-only rule come from its references/editorial-chart-frame.md; the
palette is the article's own, declared once as tokens so the house theme toggle
drives the charts as well.
"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def ledger() -> dict[str, dict]:
    with open(ROOT / "data" / "ledger.csv", newline="") as fh:
        return {r["figure"]: r for r in csv.DictReader(fh)}


L = ledger()


def v(key: str) -> float:
    return float(L[key]["value"])


CASE_KEYS = [k for k in L if k.startswith("omega_") and not k.startswith("omega_bin_")
             and k not in ("omega_electricity_existing", "omega_means_tested",
                           "omega_geographic", "omega_cases",
                           "omega_cases_below_neutral", "omega_median")]
CASES = sorted(((k[6:].replace("_", " ").title(), v(k)) for k in CASE_KEYS), key=lambda r: r[1])
N = len(CASES)
BELOW = sum(1 for _, x in CASES if x < 1.0)
MED = v("omega_median")

BINS = [("0.00-0.39", v("omega_bin_00_40")), ("0.40-0.59", v("omega_bin_40_60")),
        ("0.60-0.79", v("omega_bin_60_80")), ("0.80-0.99", v("omega_bin_80_99")),
        ("1.00", v("omega_bin_100"))]

GROUPS = [("Nigeria", v("nigeria_top40_share"), v("nigeria_bottom40_share")),
          ("Jharkhand", v("jharkhand_top40_share"), v("jharkhand_bottom40_share"))]

INSTRUMENTS = [("Existing consumption subsidy", v("omega_electricity_existing")),
               ("Geographic targeting", v("omega_geographic")),
               ("Means testing", v("omega_means_tested"))]


def band_of(x: float) -> str:
    if x >= 0.995:
        return "1.00"
    if x >= 0.8:
        return "0.80-0.99"
    if x >= 0.6:
        return "0.60-0.79"
    if x >= 0.4:
        return "0.40-0.59"
    return "0.00-0.39"


CSS = """
.dash{--ink:#16232c;--muted:#58585a;--line:#e3e3dd;--surface:#ffffff;--ground:#f7f7f4;
      --accent:#0073a7;--neutral:#c3ccd4;--amber:#f3913a;
      background:var(--ground);border:1px solid var(--line);border-radius:4px;
      padding:26px 26px 22px;margin:6px 0 0;color:var(--ink)}
html[data-theme="dark"] .dash{--ink:#eef4f8;--muted:#8fa8b8;--line:#1c3543;
      --surface:#132630;--ground:#0d1b24;--neutral:#3b5265}
.dash h1{font-size:22px;margin:0;font-weight:600;letter-spacing:-.015em;color:var(--ink)}
.dash .dek{font-size:13px;color:var(--muted);margin:4px 0 0;max-width:78ch;line-height:1.45}
.dash .kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:9px;margin:10px 0 2px}
.dash .kpi{border:1px solid var(--line);border-radius:3px;padding:9px 12px;background:var(--surface)}
.dash .kpi .lab{font-size:10.5px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted);line-height:1.3}
.dash .kpi .val{font-size:23px;font-weight:600;line-height:1.15;margin-top:4px;color:var(--ink);
      font-variant-numeric:tabular-nums}
.dash .tabs{display:flex;gap:2px;border-bottom:1px solid var(--line);margin:10px 0 10px}
.dash .tab{display:inline-flex;align-items:center;gap:7px;font:inherit;font-size:13.5px;color:var(--muted);
      background:none;border:0;padding:9px 13px;cursor:pointer;border-bottom:2px solid transparent}
.dash .tab svg{width:14px;height:14px;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linecap:round}
.dash .tab[aria-selected="true"]{color:var(--ink);border-bottom-color:var(--accent)}
.dash .pane[hidden]{display:none}
.dash .fig{border:1px solid var(--line);border-radius:3px;background:var(--surface);
      padding:16px 18px 12px;margin:0 0 14px}
.dash .fignum{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);
      white-space:nowrap}
.dash .fig h2{font-size:15.5px;font-weight:600;margin:6px 0 3px;color:var(--ink);line-height:1.3}
.dash .fig .unit{font-size:12.5px;color:var(--muted);margin:0 0 4px}
.dash .fig .key{font-size:11.5px;color:var(--muted);margin:2px 0 8px}
.dash .fig .key i{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:5px;vertical-align:middle}.dash .fig .key .sw{background:var(--accent)}.dash .fig .key .ln{width:14px;height:0;border-top:1px dashed var(--muted);border-radius:0}
.dash .plot{width:100%;height:300px}
.dash .plot.tall{height:520px}
.dash .src{font-size:9.8px;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);
      border-top:1px solid var(--line);padding-top:8px;margin:10px 0 0}
.dash table{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px}
.dash th{text-align:left;font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;
      color:var(--muted);font-weight:600;padding:8px 8px;border-bottom:1px solid var(--line);cursor:pointer}
.dash td{padding:7px 8px;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums;color:var(--ink)}
.dash tr:last-child td{border-bottom:0}
.dash .num{text-align:right}
.dash .bar{display:inline-block;height:5px;background:var(--accent);vertical-align:middle}
.dash .toolbar{display:flex;gap:10px;align-items:center;font-size:12.5px;color:var(--muted);margin:10px 0 2px}
.dash select{font:inherit;font-size:12.5px;padding:5px 8px;border:1px solid var(--line);
      border-radius:2px;background:var(--surface);color:var(--ink)}
@media(max-width:760px){
  .dash{padding:16px}
  .dash .kpis{grid-template-columns:1fr 1fr}
  .dash .tabs{overflow-x:auto}
  .dash .plot{height:260px}
  .dash .plot.tall{height:560px}
}
"""


def fig(num: str, title: str, unit: str, pid: str, source: str, tall: bool = False,
        key: str = "") -> str:
    k = f'<p class="key">{key}</p>' if key else ""
    return (f'<figure class="fig card"><div class="fignum">Figure {num}</div>'
            f'<h2>{title}</h2><p class="unit">{unit}</p>{k}'
            f'<div class="plot{" tall" if tall else ""}" id="{pid}"></div>'
            f'<div class="src">{source}</div></figure>')


def table_rows() -> str:
    out = []
    for name, val in sorted(CASES, key=lambda r: -r[1]):
        gap = val - 1.0
        out.append(
            f'<tr data-band="{band_of(val)}"><td>{html.escape(name)}</td>'
            f'<td class="num">{val:.2f}</td><td class="num">{gap:+.2f}</td>'
            f'<td style="width:110px"><span class="bar" style="width:{max(2, val*100):.0f}%"></span></td></tr>')
    return "".join(out)


DATA = {
    "cases": [[n, round(x, 2)] for n, x in CASES],
    "bins": [[b, int(c)] for b, c in BINS],
    "groups": [{"country": c, "rich": r, "poor": p} for c, r, p in GROUPS],
    "instruments": [[n, round(x, 2)] for n, x in INSTRUMENTS],
}

JS = r"""
(function(){
  var D = __DATA__;
  var charts = {};
  function tok(n){
    return getComputedStyle(document.querySelector('.dash')).getPropertyValue(n).trim();
  }
  function frame(){
    return {ink:tok('--ink'),muted:tok('--muted'),line:tok('--line'),
            accent:tok('--accent'),neutral:tok('--neutral'),amber:tok('--amber')};
  }
  function axisValue(t){
    return {type:'value',axisLine:{show:false},axisTick:{show:false},
      axisLabel:{color:t.muted,fontSize:10.5},
      splitLine:{show:true,lineStyle:{color:t.line,opacity:.55}}};
  }
  function axisCat(t){
    return {type:'category',axisLine:{show:false},axisTick:{show:false},
      axisLabel:{color:t.muted,fontSize:10.5}};
  }
  function mount(id, build){
    var el=document.getElementById(id);
    if(!el || !el.offsetHeight){return;}
    var c=charts[id]||(charts[id]=echarts.init(el));
    c.setOption(build(frame()), true);
    c.resize();
  }
  var builders = {
    f11: function(t){
      var o={
        textStyle:{fontFamily:'Figtree,system-ui,sans-serif'},
        animation:false,
        grid:{left:158,right:50,top:40,bottom:28,containLabel:false},
        tooltip:{confine:true,backgroundColor:t.ink,borderWidth:0,
                 textStyle:{color:'#fff',fontSize:12},
                 formatter:function(p){return p.value[1]+' &nbsp; '+p.value[0].toFixed(2);}},
        xAxis:Object.assign(axisValue(t),{min:0.2,max:1.05,interval:0.2}),
        yAxis:Object.assign(axisCat(t),{data:D.cases.map(function(r){return r[0];})})
      };
      o.series=[
        {type:'scatter',symbolSize:7,
         data:D.cases.map(function(r){return {value:[r[1],r[0]],
           itemStyle:{color:r[1]>=0.995?t.accent:t.muted}};}),
         markLine:{silent:true,symbol:'none',label:{show:false},
           lineStyle:{color:t.muted,type:'dashed',width:1},data:[{xAxis:1}]}},
        {type:'scatter',symbolSize:0,
         data:D.cases.filter(function(r){return r[1]>=0.995;}).map(function(r){
           return {value:[r[1],r[0]],label:{show:true,position:'right',distance:10,
             formatter:r[1].toFixed(2),color:t.ink,fontSize:11.5,fontWeight:600}};})}];
      return o;
    },
    f12: function(t){
      return {
        textStyle:{fontFamily:'Figtree,system-ui,sans-serif'},
        animation:false,
        grid:{left:40,right:26,top:38,bottom:28,containLabel:false},
        tooltip:{confine:true,backgroundColor:t.ink,borderWidth:0,
                 textStyle:{color:'#fff',fontSize:12}},
        xAxis:Object.assign(axisCat(t),{data:D.bins.map(function(r){return r[0];})}),
        yAxis:Object.assign(axisValue(t),{min:0,max:10,splitNumber:3}),
        series:[{type:'bar',barMaxWidth:26,barCategoryGap:'42%',
          data:D.bins.map(function(r){return {value:r[1],
            itemStyle:{color:r[0]==='0.60-0.79'?t.accent:t.neutral}};}),
          label:{show:true,position:'top',color:t.ink,fontSize:11.5,fontWeight:600}}]
      };
    },
    f21: function(t){
      return {
        textStyle:{fontFamily:'Figtree,system-ui,sans-serif'},
        animation:false,
        grid:{left:96,right:70,top:46,bottom:26,containLabel:false},
        legend:{left:0,top:0,icon:'rect',itemWidth:9,itemHeight:9,itemGap:14,
                textStyle:{color:t.muted,fontSize:11}},
        tooltip:{confine:true,backgroundColor:t.ink,borderWidth:0,
                 textStyle:{color:'#fff',fontSize:12}},
        xAxis:Object.assign(axisValue(t),{min:0,max:100,
          axisLabel:{color:t.muted,fontSize:10.5,formatter:'{value}%'}}),
        yAxis:Object.assign(axisCat(t),{inverse:true,data:D.groups.map(function(r){return r.country;}),
          axisLabel:{color:t.ink,fontSize:11.5}}),
        series:[
          {name:'Richest 40%',type:'bar',barMaxWidth:14,barCategoryGap:'46%',
           itemStyle:{color:t.accent},data:D.groups.map(function(r){return r.rich;}),
           label:{show:true,position:'right',color:t.ink,fontSize:11.5,formatter:'{c}%'}},
          {name:'Poorest 40%',type:'bar',barMaxWidth:14,barCategoryGap:'46%',
           itemStyle:{color:t.amber},data:D.groups.map(function(r){return r.poor;}),
           label:{show:true,position:'right',color:t.ink,fontSize:11.5,formatter:'{c}%'}}]
      };
    },
    f31: function(t){
      return {
        textStyle:{fontFamily:'Figtree,system-ui,sans-serif'},
        animation:false,
        grid:{left:238,right:70,top:30,bottom:28,containLabel:false},
        tooltip:{confine:true,backgroundColor:t.ink,borderWidth:0,
                 textStyle:{color:'#fff',fontSize:12}},
        xAxis:Object.assign(axisValue(t),{min:0,max:1.4}),
        yAxis:Object.assign(axisCat(t),{inverse:true,data:D.instruments.map(function(r){return r[0];}),
          axisLabel:{color:t.ink,fontSize:11.5}}),
        series:[{type:'scatter',symbolSize:12,
          data:D.instruments.map(function(r){return {value:[r[1],r[0]],
            itemStyle:{color:r[1]>=1?t.accent:t.neutral},
            label:{show:true,position:'right',distance:10,formatter:r[1].toFixed(2),
              color:t.ink,fontSize:11.5,fontWeight:600}};}),
          markLine:{silent:true,symbol:'none',label:{show:false},
            lineStyle:{color:t.muted,type:'dashed',width:1},data:[{xAxis:1}]}}]
      };
    }
  };
  var PANES=[['f11','p-over'],['f12','p-over'],['f21','p-grp'],['f31','p-ins']];
  function mountAll(){
    PANES.forEach(function(p){
      var pane=document.getElementById(p[1]);
      if(pane && !pane.hidden){ mount(p[0],builders[p[0]]); }
    });
  }
  var tabs=[].slice.call(document.querySelectorAll('.dash .tabs .tab'));
  tabs.forEach(function(b){
    b.addEventListener('click',function(){
      tabs.forEach(function(x){x.setAttribute('aria-selected','false');});
      b.setAttribute('aria-selected','true');
      [].forEach.call(document.querySelectorAll('.dash .pane'),function(p){p.hidden=true;});
      var pane=document.getElementById(b.getAttribute('data-pane'));
      if(pane){pane.hidden=false;}
      mountAll();
    });
  });
  var tb=document.querySelector('.dash table');
  if(tb){
    var body=tb.tBodies[0], sel=document.getElementById('dband'), stat=document.getElementById('dstat');
    function paint(){
      if(!stat){return;}
      var rows=[].slice.call(body.rows);
      var shown=rows.filter(function(r){return r.style.display!=='none';});
      var below=shown.filter(function(r){return parseFloat(r.cells[1].textContent)<1;}).length;
      stat.textContent=shown.length+' of '+rows.length+' cases shown, '+below+' below a fair share';
    }
    if(sel){sel.addEventListener('change',function(){
      [].forEach.call(body.rows,function(r){
        r.style.display=(!sel.value||r.getAttribute('data-band')===sel.value)?'':'none';});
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
  mountAll();
  window.addEventListener('resize',function(){mountAll();});
  new MutationObserver(function(){mountAll();})
    .observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
  window.__dash = {mountAll:mountAll, charts:charts};
})();
"""


def build_body() -> str:
    kpis = [("Cases measured", str(N)), ("Below a fair share", str(BELOW)),
            ("Median index (1.00 = fair)", f"{MED:.2f}"),
            ("Geographic targeting (index)", f"{v('omega_geographic'):.2f}"),
            ("Means testing (index)", f"{v('omega_means_tested'):.2f}")]
    kpi_html = "".join(
        f'<div class="kpi"><div class="lab">{lab}</div><div class="val">{val}</div></div>'
        for lab, val in kpis)

    WB06 = "Source: World Bank (2006), WPS 3878, Table 1; n = 22 cases"
    WB23 = "Source: World Bank (2023), Nigeria and Jharkhand tariff incidence tables"

    over = (fig("1.1", "Benefit index by case, against a fair share",
                "Index, 1.00 = a fair share; 22 cases, highest at the top",
                "f11", WB06, tall=True,
                key='<i class="sw"></i>reaches a fair share <span style="margin-left:16px"><i class="ln"></i>1.00, a fair share</span>')
            + fig("1.2", "Number of cases by band of the benefit index",
                  "Cases per band; index bands of 0.20 except the last", "f12", WB06))

    cases = ('<figure class="fig card"><div class="fignum">Figure 2.1</div>'
             '<h2>All 22 cases, sortable and filterable</h2>'
             '<p class="unit">Index and gap to a fair share; filter by band</p>'
             '<div class="toolbar"><label for="dband">Band</label>'
             '<select id="dband"><option value="">All cases</option>'
             + "".join(f'<option value="{b}">{b}</option>' for b, _ in BINS) +
             '</select><span id="dstat" style="margin-left:auto"></span></div>'
             '<table><thead><tr><th>Case</th><th class="num">Index</th>'
             '<th class="num">Gap</th><th></th></tr></thead><tbody>' + table_rows() + '</tbody></table>'
             f'<div class="src">{WB06}</div></figure>')

    grp = fig("3.1", "Share of the transfer received, richest and poorest 40%",
              "Per cent of transfer; Nigeria and Jharkhand", "f21", WB23)
    ins = fig("4.1", "Benefit index by targeting instrument",
              "Index, 1.00 = a fair share; mean across the cases in each class", "f31", WB06,
              key='<i class="sw"></i>clears 1.00 <span style="margin-left:16px"><i class="ln"></i>1.00, a fair share</span>')

    body = (
        '<div class="dash">'
        '<h1>Tariff incidence</h1>'
        '<p class="dek">Twenty-two electricity subsidy cases scored against a fair share of the transfer. '
        'Every figure is read from the same ledger as the article.</p>'
        f'<div class="kpis">{kpi_html}</div>'
        '<div class="tabs" role="tablist">'
        '<button class="tab" data-pane="p-over" role="tab" aria-selected="true"><svg viewBox="0 0 16 16" aria-hidden="true"><rect x="2" y="2" width="5" height="5" rx="1"/><rect x="9" y="2" width="5" height="5" rx="1"/><rect x="2" y="9" width="5" height="5" rx="1"/><rect x="9" y="9" width="5" height="5" rx="1"/></svg><span>Overview</span></button>'
        '<button class="tab" data-pane="p-case" role="tab" aria-selected="false"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 4h12M2 8h12M2 12h8"/></svg><span>Cases</span></button>'
        '<button class="tab" data-pane="p-grp" role="tab" aria-selected="false"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 13V7M6 13V3M10 13V9M14 13V5"/></svg><span>Income groups</span></button>'
        '<button class="tab" data-pane="p-ins" role="tab" aria-selected="false"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="4" cy="8" r="1.6"/><circle cx="9" cy="8" r="1.6"/><circle cx="13" cy="8" r="1.6"/></svg><span>Instruments</span></button>'
        '</div>'
        f'<div class="pane" id="p-over">{over}</div>'
        f'<div class="pane" id="p-case" hidden>{cases}</div>'
        f'<div class="pane" id="p-grp" hidden>{grp}</div>'
        f'<div class="pane" id="p-ins" hidden>{ins}</div>'
        '</div>'
        '<script src="../vendor/echarts.min.js"></script>'
        '<script>' + JS.replace("__DATA__", json.dumps(DATA, ensure_ascii=False)) + '</script>')
    return body


def build_page() -> tuple[str, str, str]:
    return "Dashboard \u00b7 Tariff incidence", CSS, build_body()
