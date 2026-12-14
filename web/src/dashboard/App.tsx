import { Tabs, TabsList, TabsTrigger, TabsContent, Card, CardContent, CardHeader, CardTitle } from "@etherealui/react";
import { LayoutDashboard, ListOrdered, Users, SlidersHorizontal } from "lucide-react";
import data from "./data.json";

const CASES = data.cases as { label: string; value: number }[];
const BINS = data.bins as { label: string; value: number }[];
const GROUPS = data.groups as { label: string; value: number }[];

const TABS = [
  { id: "overview", label: "Overview", Icon: LayoutDashboard },
  { id: "db-cases", label: "Cases", Icon: ListOrdered },
  { id: "groups", label: "Groups", Icon: Users },
  { id: "instruments", label: "Instruments", Icon: SlidersHorizontal },
];

function Kpi({ title, value, note, tone }: { title: string; value: string; note: string; tone?: "down" | "up" }) {
  return (
    <div className="db-kpi kpi">
      <p className="db-kpi-title t">{title}</p>
      <p className="db-kpi-value k">{value}</p>
      <p className={tone ? `db-kpi-note d ${tone}` : "db-kpi-note d"}>{note}</p>
    </div>
  );
}

/** Vertical db-bars drawn as SVG: no chart library, no legend furniture. */
function Bars({ rows, max, unit, variant = "d" }: { rows: { label: string; value: number }[]; max: number; unit: string; variant?: "d" | "m" }) {
  // Two viewBoxes, because one fixed frame scales the type under the 10px floor
  // on a phone. tokens.css shows exactly one of them.
  const small = variant === "m";
  const w = small ? 340 : 560;
  const h = small ? 210 : 200;
  const pad = small ? { t: 26, r: 8, b: 38, l: 30 } : { t: 24, r: 10, b: 36, l: 38 };
  const fs = small ? 13 : 16;
  const bw = (w - pad.l - pad.r) / rows.length;
  const y = (v: number) => h - pad.b - (v / max) * (h - pad.t - pad.b);
  const ticks = [0, max / 2, max];
  return (
    <svg
      viewBox={`0 0 ${w} ${h}`}
      className={small ? "db-bars db-bars-m" : "db-bars db-bars-d"}
      role="img"
      aria-label={`${unit}, ${rows.length} bars`}
    >
      {ticks.map((t) => (
        <g key={t}>
          <line x1={pad.l} x2={w - pad.r} y1={y(t)} y2={y(t)} className="grid" />
          <text x={pad.l - 6} y={y(t) + fs * 0.34} className="tick" textAnchor="end" style={{ fontSize: fs }}>
            {Number.isInteger(t) ? t : t.toFixed(1)}
          </text>
        </g>
      ))}
      {rows.map((r, i) => {
        const x = pad.l + i * bw + bw * 0.2;
        const barW = bw * 0.6;
        return (
          <g key={r.label}>
            <rect x={x} y={y(r.value)} width={barW} height={h - pad.b - y(r.value)} rx={2} className="fill" />
            <text x={x + barW / 2} y={y(r.value) - 5} className="val" textAnchor="middle" style={{ fontSize: fs }}>
              {Number.isInteger(r.value) ? r.value : r.value.toFixed(2)}
            </text>
            <text x={x + barW / 2} y={h - pad.b + fs + 2} className="tick" textAnchor="middle" style={{ fontSize: fs }}>
              {r.label}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

function BarsPair(props: { rows: { label: string; value: number }[]; max: number; unit: string }) {
  return (
    <>
      <Bars {...props} variant="d" />
      <Bars {...props} variant="m" />
    </>
  );
}

function CaseTable({ rows, max }: { rows: { label: string; value: number }[]; max: number }) {
  return (
    <table className="db-cases">
      <thead>
        <tr>
          <th>Case</th>
          <th className="num">Index</th>
          <th className="scale"><span className="sr">Share of a fair share of 1.00</span></th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={r.label}>
            <td>{r.label}</td>
            <td className="num">{r.value.toFixed(2)}</td>
            <td className="scale">
              <span className="db-bar" style={{ width: `${Math.min(100, (r.value / max) * 100)}%` }} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function Panel({ title, unit, children }: { title: string; unit: string; children: React.ReactNode }) {
  return (
    <Card className="db-panel card">
      <CardHeader className="db-panel-head">
        <CardTitle className="db-panel-title">{title}</CardTitle>
        <p className="db-panel-unit">{unit}</p>
      </CardHeader>
      <CardContent className="db-panel-body">{children}</CardContent>
    </Card>
  );
}

export function App() {
  const desc = [...CASES].reverse();
  return (
    <div className="db-wrap">
      <header className="db-head">
        <h1>Tariff Incidence Dashboard</h1>
        <p>22 countries and states, share of the subsidy reaching the poorest 40% against a fair share of 1.00</p>
      </header>

      <Tabs defaultValue="overview">
        <TabsList className="db-rail tabs" aria-label="Dashboard views">
          {TABS.map(({ id, label, Icon }) => (
            <TabsTrigger key={id} value={id} className="db-tab tab">
              <Icon size={15} strokeWidth={1.8} aria-hidden="true" />
              <span>{label}</span>
            </TabsTrigger>
          ))}
        </TabsList>

        <TabsContent value="overview">
          <div id="kpis" className="db-kpis">
            <Kpi title="Cases" value="22" note="22 countries and states" />
            <Kpi title="Below a fair share" value="21" note="1 case reaches parity" tone="down" />
            <Kpi title="Median index" value="0.66" note="0.66 against 1.00" tone="down" />
            <Kpi title="Geographic targeting" value="0.90" note="best instrument" tone="up" />
            <Kpi title="Means testing" value="1.23" note="above parity" tone="up" />
          </div>
          <div className="db-grid2">
            <Panel title="Cases by band of the benefit index" unit="Count of cases">
              <BarsPair rows={BINS} max={10} unit="Cases" />
            </Panel>
            <Panel title="The six best served cases" unit="Benefit index, 1.00 is a fair share">
              <CaseTable rows={desc.slice(0, 6)} max={1} />
            </Panel>
          </div>
        </TabsContent>

        <TabsContent value="db-cases">
          <div className="db-grid2">
            <Panel title="Top half of the ladder" unit="Benefit index">
              <CaseTable rows={desc.slice(0, 11)} max={1} />
            </Panel>
            <Panel title="Bottom half of the ladder" unit="Benefit index">
              <CaseTable rows={desc.slice(11)} max={1} />
            </Panel>
          </div>
        </TabsContent>

        <TabsContent value="groups">
          <Panel title="Benefit index by targeting instrument" unit="Index, 1.00 is a fair share">
            <BarsPair rows={GROUPS} max={1.4} unit="Index" />
          </Panel>
        </TabsContent>

        <TabsContent value="instruments">
          <div id="kpis" className="db-kpis">
            {GROUPS.map((g) => (
              <Kpi key={g.label} title={g.label} value={g.value.toFixed(2)} note="index" tone={g.value >= 1 ? "up" : "down"} />
            ))}
          </div>
          <Panel title="Every measured case" unit="Benefit index, sorted">
            <CaseTable rows={CASES} max={1} />
          </Panel>
        </TabsContent>
      </Tabs>
    </div>
  );
}
