import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Case {
  id: string; dataset: string; slice: "development" | "sealed"; variant: string; union: string; storage: string;
  deaths: string; violations: string; truncations: string | null; max_rel_dev: string | null; source: string; claim_ids: string[];
}

const PREFS_KEY = "study-059-bench";
const VARIANTS = ["released", "float64", "sizefix32", "sizefix64"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
};

const caseName = (c: Case): string => `${c.dataset}, ${c.union} union, ${c.storage} storage`;

function deathBar(c: Case): HTMLElement {
  const wrap = el("div", "dbar");
  const n = Number(c.deaths);
  const v = Number(c.violations);
  const bar = el("div", "dbar-track");
  bar.setAttribute("role", "img");
  bar.setAttribute("aria-label", `${c.violations} of ${c.deaths} death times off by more than the tolerance`);
  const off = el("span", "dbar-off");
  off.style.width = `${(100 * v) / n}%`;
  bar.append(off);
  wrap.append(bar);
  const legend = el("p", "dbar-legend");
  legend.append(el("span", "fig", `${c.violations} of ${c.deaths}`), document.createTextNode(" death times off by more than 1e-5"));
  wrap.append(legend);
  return wrap;
}

function pair(dl: HTMLElement, label: string, value: string): void {
  dl.append(el("dt", undefined, label), el("dd", "fig-cell", value));
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const byId = new Map(cases.map((c) => [c.id, c]));
  const prefs = readPrefs(PREFS_KEY, { selected: "seeds-released", compare: "" });
  let selected = byId.has(prefs.selected) ? prefs.selected : "seeds-released";
  let compare = byId.has(prefs.compare) ? prefs.compare : "";

  const example = byId.get("mfeat-sizefix64")!;
  document.querySelector("#example-bar")!.replaceChildren(deathBar(example));
  document.querySelector("#control-bar")!.replaceChildren(deathBar(byId.get("mfeat-float64")!));

  // Case list
  const list = document.querySelector<HTMLElement>("#cases")!;
  list.replaceChildren();
  for (const slice of ["sealed", "development"] as const) {
    const group = el("div", "case-group");
    group.append(el("p", "group-label", slice === "sealed" ? "Seeds, Cancer and Mfeat (sealed cohort data sets)" : "Iris development slice, before the seal"));
    for (const c of cases.filter((x) => x.slice === slice)) {
      const row = el("label", "case-row");
      row.dataset.case = c.id;
      const input = el("input");
      input.type = "radio";
      input.name = "case";
      input.value = c.id;
      input.checked = c.id === selected;
      input.addEventListener("change", () => { selected = c.id; update(true); });
      const text = el("span", "case-text");
      text.append(el("span", "case-id", c.id), el("span", "case-desc", `${c.union} union, ${c.storage}`));
      row.append(input, text, el("span", "fig case-count", `${c.violations} of ${c.deaths}`));
      group.append(row);
    }
    list.append(group);
  }

  // Compare picker
  const select = document.querySelector<HTMLSelectElement>("#compare")!;
  select.replaceChildren(new Option("No comparison", ""), ...cases.map((c) => new Option(`${c.id} (${caseName(c)})`, c.id)));
  select.value = compare;
  select.addEventListener("change", () => { compare = select.value; update(true); });

  function sheetFor(c: Case): void {
    document.querySelector("#sheet-title")!.textContent = `Run: ${caseName(c)}`;
    document.querySelector("#sheet-bar")!.replaceChildren(deathBar(c));
    const dl = document.querySelector<HTMLElement>("#sheet")!;
    dl.replaceChildren();
    pair(dl, "Data set", c.dataset);
    pair(dl, "Slice", c.slice === "sealed" ? "sealed cohort data set" : "development slice (Iris, before the seal)");
    pair(dl, "Union", c.union === "released" ? "released UnionFind.union" : "corrected size update");
    pair(dl, "Layout storage", c.storage);
    const v = el("dd", "fig-cell");
    v.id = "sheet-violations";
    v.textContent = `${c.violations} of ${c.deaths}`;
    dl.append(el("dt", undefined, "Death times off by more than 1e-5"), v);
    pair(dl, "Hull truncations", c.truncations ?? "not recorded in this run");
    pair(dl, "Largest relative deviation", c.max_rel_dev ?? "not stated in the claims for this run");
    pair(dl, "Result file", c.source);
    pair(dl, "Claims", c.claim_ids.join(", "));
  }

  function compareFor(a: Case, b: Case | undefined): void {
    const out = document.querySelector<HTMLElement>("#compare-out")!;
    if (!b) { out.replaceChildren(el("p", "muted", "Choose a run to put beside the selected one.")); return; }
    const table = el("table", "cmp");
    const head = el("tr");
    head.append(el("th", undefined, "Field"), el("th", undefined, a.id), el("th", undefined, b.id));
    const thead = el("thead"); thead.append(head);
    const body = el("tbody");
    const rows: [string, string, string][] = [
      ["Union", a.union, b.union],
      ["Storage", a.storage, b.storage],
      ["Off by more than 1e-5", `${a.violations} of ${a.deaths}`, `${b.violations} of ${b.deaths}`],
      ["Hull truncations", a.truncations ?? "not recorded", b.truncations ?? "not recorded"],
    ];
    for (const [k, x, y] of rows) {
      const tr = el("tr");
      tr.append(el("th", undefined, k), el("td", "fig", x), el("td", "fig", y));
      body.append(tr);
    }
    table.append(thead, body);
    const region = el("div", "scroll-region");
    region.setAttribute("role", "region");
    region.setAttribute("aria-label", "Comparison table");
    region.tabIndex = 0;
    region.append(table);
    const note = a.dataset === b.dataset ? "Same data set, so the counts share a denominator." : "Different data sets: compare shares, not raw counts.";
    out.replaceChildren(region, el("p", "muted", note));
  }

  function update(announce = false): void {
    const c = byId.get(selected)!;
    for (const input of list.querySelectorAll<HTMLInputElement>("input[name=case]")) input.checked = input.value === selected;
    sheetFor(c);
    const other = compare ? byId.get(compare) : undefined;
    compareFor(c, other);
    const status = document.querySelector("#case-status")!;
    if (announce) {
      status.textContent = other
        ? `${caseName(c)}: ${c.violations} of ${c.deaths} outside tolerance. ${caseName(other)}: ${other.violations} of ${other.deaths}.`
        : `${caseName(c)}: ${c.violations} of ${c.deaths} outside tolerance.`;
    } else {
      status.textContent = "";
    }
    writePrefs(PREFS_KEY, { selected, compare });
  }

  // Chart: the 12 sealed runs, bar = share of death times off by more than the tolerance
  const chart = document.querySelector<HTMLElement>("#chart-rows")!;
  chart.replaceChildren();
  for (const c of cases.filter((x) => x.slice === "sealed")) {
    const row = el("div", "chart-row");
    row.append(el("span", "chart-label", `${c.dataset}, ${c.union}, ${c.storage}`));
    const track = el("span", "chart-track");
    const fill = el("span", "chart-fill");
    fill.style.width = `${(100 * Number(c.violations)) / Number(c.deaths)}%`;
    track.append(fill);
    row.append(track, el("span", "fig chart-value", `${c.violations} of ${c.deaths}`));
    chart.append(row);
  }

  // Walk-through over the 4 variants of the selected data set
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const ds = () => selected.split("-")[0];
  const playback = new Playback(VARIANTS.length, 1200, (i) => { selected = `${ds()}-${VARIANTS[i]}`; update(); },
    (s) => { playState.textContent = s; play.textContent = s === "playing" ? "Pause" : "Step through variants"; });
  play.hidden = reducedMotion.matches;
  playState.hidden = reducedMotion.matches;
  play.onclick = () => { if (play.textContent === "Pause") playback.pause(); else { playback.reset(); playback.play(); } };

  document.querySelector<HTMLButtonElement>("#export")!.onclick = () => {
    const a = byId.get(selected)!;
    const b = compare ? byId.get(compare) : undefined;
    const ids = [...new Set([...a.claim_ids, ...(b ? b.claim_ids : [])])];
    downloadJson(`case-report-${a.id}${b ? "-vs-" + b.id : ""}.json`, { kind: "case-report", selected: a, compare: b ?? null }, data, ids);
  };

  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.classList.remove("loaded");
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases)) throw new Error("no cases in data");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.classList.add("loaded");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
