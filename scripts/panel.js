// The two indicators share this navigation. The aggregate CSV is embedded at build time.
(() => {
  "use strict";
  const host = document.getElementById("reporting-panel");
  const data = window.reporterComparisons;
  if (!host || !Array.isArray(data) || data.length !== 72) return;
  const choices = ["MRSA", "ECOLI"];
  const names = { MRSA: "MRSA", ECOLI: "Resistant E. coli" };
  const start = 2016, end = 2024;
  const index = new Map(data.map(row => [row.indicator + row.year_a + row.year_b, row]));
  for (const indicator of choices) {
    for (let a = start; a < end; a++) for (let b = a + 1; b <= end; b++) {
      if (!index.has(indicator + a + b)) return;
    }
  }
  const percent = (v) => Number(v).toFixed(2) + "%";
  const points = (v) => (v > 0 ? "+" : "") + Number(v).toFixed(3).replace("-", "−");
  const arrow = (v) => v > 0 ? "↑" : v < 0 ? "↓" : "=";
  const verb = (v) => v > 0 ? "rose" : v < 0 ? "fell" : "did not change";
  const groupNames = {
    available: "All available",
    paired: "Same reporters",
    joint: "Both indicators",
    continuous: "Every year"
  };
  const create = (tag, text, cls) => {
    const node = document.createElement(tag);
    node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  host.innerHTML = [
    '<div class="panel-controls">',
    '<label>Indicator<select id="panel-indicator"><option value="MRSA">MRSA</option>',
    '<option value="ECOLI">Resistant E. coli</option></select></label>',
    '<label>Year pair<select id="panel-period"></select></label>',
    '</div>',
    '<p id="panel-summary" role="status" aria-atomic="true"></p>',
    '<table class="panel-values"><caption>Mean percentage by reporting group. Change in percentage points.</caption>',
    '<thead><tr><th scope="col">Reporters</th><th scope="col" id="panel-a"></th>',
    '<th scope="col" id="panel-b"></th><th scope="col">Change</th></tr></thead>',
    '<tbody></tbody></table>',
    '<p class="panel-explain">Each count is the number of countries or territories in that mean. Changes use unrounded values.</p>',
    '<details class="panel-omit"><summary>Omit one matched reporter at a time</summary>',
    '<p id="panel-omissions"></p></details>',
    '<h3>How often does the direction change?</h3>',
    '<p class="panel-help" id="panel-pattern"></p>',
    '<p class="panel-help" id="panel-help">Read each cell from left to right. The first arrow uses all available reporters, the second uses the same reporters. Arrows pointing in opposite directions mark a reversal.</p>',
    '<div class="panel-compass"><span>Start year ↓</span><span>End year →</span></div>',
    '<div id="panel-grid" role="group" aria-label="Compare years" aria-describedby="panel-help"></div>',
    '<p id="panel-choice"></p>',
    '<p class="panel-help">Choose a year pair above or select a cell. Use arrow keys to move between cells. Press Enter to select.</p>',
    '<div class="panel-bottom"><a id="panel-link">Link to this selection</a>',
    '<button type="button" id="panel-reset">Reset example</button></div>'
  ].join("");
  const get = (id) => document.getElementById("panel-" + id);
  const indicator = get("indicator"), period = get("period"), grid = get("grid");
  const cells = new Map();
  grid.append(create("span", ""));
  for (let year = start + 1; year <= end; year++) {
    const label = create("span", "", "panel-year");
    label.append(create("span", String(year), "panel-long"));
    label.append(create("span", "’" + String(year).slice(2), "panel-short"));
    grid.append(label);
  }

  for (let a = start; a < end; a++) {
    grid.append(create("span", a, "panel-year"));
    for (let b = start + 1; b <= end; b++) {
      if (b <= a) {
        grid.append(create("span", ""));
        continue;
      }
      const key = a + "-" + b;
      period.add(new Option(a + " → " + b, key));
      const cell = document.createElement("button");
      cell.type = "button";
      cell.dataset.years = key;
      cells.set(key, cell);
      cell.addEventListener("click", () => {
        period.value = key;
        draw();
      });
      cell.addEventListener("keydown", (e) => {
        const moves = {
          ArrowLeft: [a, b - 1], ArrowRight: [a, b + 1],
          ArrowUp: [a - 1, b], ArrowDown: [a + 1, b],
          Home: [a, a + 1], End: [a, end]
        };
        if (!Object.hasOwn(moves, e.key)) return;
        e.preventDefault();
        const target = cells.get(moves[e.key].join("-"));
        if (target) target.focus();
      });
      grid.append(cell);
    }
  }

  function populate(r) {
    get("a").textContent = r.year_a;
    get("b").textContent = r.year_b;
    const body = host.querySelector("tbody");
    body.replaceChildren();
    for (const [key, title] of Object.entries(groupNames)) {
      const line = document.createElement("tr");
      line.dataset.group = key;
      const th = create("th", title);
      th.scope = "row";
      line.append(th);
      for (const year of ["a", "b"]) {
        const cell = create("td", percent(r[key + "_" + year]));
        const n = r["n_" + (key === "available" ? year : key)];
        cell.append(create("small", "n = " + n));
        line.append(cell);
      }
      line.append(create("td", points(r[key + "_change"])));
      body.append(line);
    }
    const name = names[r.indicator];
    const summary = get("summary");
    summary.replaceChildren(
      create("strong", name + ", " + r.year_a + "–" + r.year_b + ". "),
      "The mean " + verb(r.available_change) + " across all available reporters and " +
      verb(r.paired_change) + " among the " + r.n_paired + " present in both years."
    );
    const jump = create("a", "See the calculations");
    jump.href = "#panel-summary";
    get("choice").replaceChildren(
      create("strong", r.year_a + "–" + r.year_b + "   "),
      "All " + points(r.available_change) + " · Matched " + points(r.paired_change) +
      " percentage points. ", jump
    );
    get("omissions").textContent = "Across " + r.n_paired + " omissions, the mean change ranged from " +
      points(r.omitted_min) + " to " + points(r.omitted_max) + " percentage points. Increases occurred in " +
      r.omitted_up + " comparisons and decreases in " + r.omitted_down +
      ". This range shows sensitivity to membership and has no confidence level.";
    const url = new URL(location.href);
    url.searchParams.set("indicator", r.indicator);
    url.searchParams.set("years", r.year_a + "-" + r.year_b);
    url.hash = "reporting-panel";
    get("link").href = url.href;
  }

  function draw() {
    let opposite = 0;
    for (const [key, cell] of cells) {
      const r = index.get(indicator.value + key.replace("-", ""));
      const selected = period.value === key;
      cell.tabIndex = selected ? 0 : -1;
      cell.setAttribute("aria-pressed", String(selected));
      const label = r.year_a + " to " + r.year_b + ". All reporters " +
        verb(r.available_change) + ", matched reporters " + verb(r.paired_change) + ".";
      cell.setAttribute("aria-label", label);
      cell.title = label;
      const flip = r.opposite_means === "1";
      if (flip) opposite++;
      cell.classList.toggle("panel-opposite", flip);
      cell.textContent = arrow(r.available_change) + arrow(r.paired_change);
      if (selected) populate(r);
    }
    get("pattern").textContent = "For " + names[indicator.value] + ", " + opposite +
      " of 36 year pairs show opposite directions.";
  }

  function reset() {
    indicator.value = "MRSA";
    period.value = "2016-2024";
    host.querySelector("details").open = false;
    draw();
  }

  indicator.addEventListener("change", draw);
  period.addEventListener("change", draw);
  get("reset").addEventListener("click", () => {
    reset();
    indicator.focus();
  });
  const params = new URLSearchParams(location.search);
  if (choices.includes(params.get("indicator")) && cells.has(params.get("years"))) {
    indicator.value = params.get("indicator");
    period.value = params.get("years");
    draw();
  } else {
    reset();
    if (params.has("indicator") || params.has("years")) {
      host.prepend(create("p", "The link did not specify a valid pair. Showing the 2016–2024 MRSA example.", "panel-help"));
    }
  }
})();
