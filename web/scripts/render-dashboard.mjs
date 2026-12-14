// Server-renders the dashboard to HTML at build time, so every gate that reads
// the page sees real markup and the first paint needs no JavaScript. The
// browser bundle then hydrates the same tree.
import { createElement } from "react";
import { renderToString } from "react-dom/server";
import { writeFileSync, mkdirSync } from "node:fs";
import { App } from "../src/dashboard/App";

const html = renderToString(createElement(App));
mkdirSync(new URL("../.cache/", import.meta.url), { recursive: true });
const out = new URL("../.cache/dashboard-body.html", import.meta.url);
writeFileSync(out, html);
console.log(`dashboard ssr: ${html.length} bytes`);
