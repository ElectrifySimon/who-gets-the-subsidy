import { createRoot } from "react-dom/client";
import CountUp from "./bits/CountUp.jsx";

// Story islands. Every number is already in the HTML as text; this bundle only
// animates it. With JS off, or before hydration, the page reads complete, and
// every gate that reads static markup still sees the figure.
type Spec = { el: HTMLElement; to: number; decimals: number; suffix: string };

function specs(): Spec[] {
  return [...document.querySelectorAll<HTMLElement>("b[data-count]")].map((el) => ({
    el,
    to: Number(el.dataset.count),
    decimals: Number(el.dataset.decimals ?? 0),
    suffix: el.dataset.suffix ?? "",
  }));
}

function mount() {
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce) return;
  for (const s of specs()) {
    if (!Number.isFinite(s.to)) continue;
    const root = createRoot(s.el);
    root.render(
      <CountUp
        to={s.to}
        from={0}
        duration={1.4}
        separator=","
        decimals={s.decimals}
        suffix={s.suffix}
        trigger="view"
      />,
    );
  }
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", mount);
} else {
  mount();
}
