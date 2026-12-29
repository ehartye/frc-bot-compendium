import { matches } from './filters.mjs';

const form = document.querySelector(".finder");
const hits = document.querySelector(".hits"), status = document.querySelector("#matches");
const more = document.querySelector("#more"), tray = document.querySelector("#pins");
const pins = new Map();
let index, revision = 0, results = [];
const esc = value => String(value).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const link = e => `<a class="t" href="${e.season}/${e.team}/#${esc(e.id.split("/")[1])}">${esc(e.name)}</a>`;
const stop = new Set("a an the of to and or in for without with while from at on by how it its is".split(" "));
async function load(name) {
  const response = await fetch(`data/${name}.json`);
  if (!response.ok) throw new Error("Unavailable");
  return response.json();
}

// Use the homepage's loose word matching, with exact constraints applied independently.
function rank({rows, pieces}, f) {
  const text = f.q.toLowerCase().replace(/\s+/g, " ");
  const words = [...new Set(text.match(/[a-z0-9]+/g) || [])].filter(w => !stop.has(w));
  const patterns = words.map(word => {
    const suffix = ["ing", "ed", "es", "s", "e"].find(s => word.endsWith(s) && word.length - s.length >= 3);
    const stem = suffix ? word.slice(0, -suffix.length) : word;
    return new RegExp(`\\b${stem}(?:s|es|ed|ing|e|er|ers|ning|ming)?\\b`);
  });
  const weights = patterns.map(r => Math.log(1 + rows.length / (1 + rows.filter(e => r.test(e.words)).length)));
  function score(e) {
    if (!patterns.length) return 1;
    let total = 0, n = 0;
    patterns.forEach((r, i) => {
      if (!r.test(e.words)) return;
      n++;
      total += weights[i] * (r.test(e.title) ? 4 : r.test(e.goal) ? 3 : 1);
    });
    return total * n * (patterns.length > 1 && e.words.includes(text) ? 3 : 1);
  }
  return rows.filter(e => matches(e, f, pieces)).map(e => [score(e), e])
    .filter(([n]) => n > 0).sort(([x,a], [y,b]) => y - x || (b.costCount || 0) - (a.costCount || 0))
    .map(([, e]) => e);
}

async function run() {
  const requested = ++revision;
  const f = Object.fromEntries(new FormData(form));
  f.q = f.q.trim();
  f.function = f.fn;
  f.type = f.kind;
  hits.replaceChildren();
  more.hidden = true;
  status.textContent = "";
  for (const group of form.querySelectorAll("details")) {
    group.classList.toggle("chosen", [...group.querySelectorAll("select,input")].some(el => el.value));
  }
  if (!form.checkValidity() || (f.high && +f.high < +f.low)) {
    status.textContent = "Use nonnegative dimensions, with the minimum at or below the maximum.";
    return;
  }
  if (!Object.values(f).some(Boolean)) return;
  if (!f.dimension && (f.low || f.high)) {
    status.textContent = "Choose a dimension to use the millimetre range.";
    return;
  }
  status.textContent = "Finding examples…";
  index ??= load("search").then(data => {
    for (const e of data.rows) {
      e.title = e.title.toLowerCase();
      e.goal = e.goal.toLowerCase();
      e.words = [e.title, e.goal, e.text, e.type, e.problem, e.pattern, e.failure, e.condition, e.metric, e.pieces].join(" ").toLowerCase();
    }
    return data;
  }).catch(error => { index = undefined; throw error; });
  let data;
  try { data = await index; }
  catch {
    if (requested === revision) status.innerHTML = 'Search is unavailable. <a href="types/">Browse design types</a>.';
    return;
  }
  if (requested !== revision) return;
  results = rank(data, f);
  status.textContent = results.length ? `${results.length} matching example${results.length === 1 ? "" : "s"}`
    : "No example matches. Try fewer words or broader filters.";
  appendResults(data);
}

function appendResults(data) {
  const start = hits.children.length;
  for (const e of results.slice(start, start + 12)) {
    const item = document.createElement("li");
    item.className = "sheet";
    item.innerHTML = `${link(e)} <span class="muted">${e.team} ${esc(e.robot)}, ${e.season}</span>
      ${e.grade ? `<span class="tag">${e.grade} · ${esc(data.grades[e.grade])}</span>` : ""}
      <p>${esc(e.preview || "")} ${e.by ? `<span class="tag">${esc(data.say[e.by])}</span>` : ""}</p>`;
    if (e.kind === "mechanism") {
      const button = document.createElement("button");
      button.className = "pin";
      button.dataset.id = e.id;
      button.setAttribute("aria-label", `Pin ${e.name}, team ${e.team}, ${e.season}`);
      button.onclick = () => {
        if (pins.has(e.id)) pins.delete(e.id);
        else pins.set(e.id, e);
        drawPins();
      };
      item.prepend(button);
    }
    hits.append(item);
  }
  drawPins();
  more.hidden = hits.children.length >= results.length;
  if (start) hits.children[start].querySelector("a").focus();
}
more.onclick = async () => appendResults(await index);
form.addEventListener("input", run);
form.addEventListener("reset", () => queueMicrotask(run));
form.addEventListener("submit", event => { event.preventDefault(); run(); });
run();

function drawPins(focus = false) {
  tray.hidden = !pins.size;
  tray.innerHTML = [...pins.values()].map(e =>
    `<button data-remove="${esc(e.id)}" aria-label="Unpin ${esc(e.name)}, team ${e.team}, ${e.season}">${e.season} · ${e.team} · ${esc(e.name)} ×</button>`
  ).join("") + `<button id="compare">Compare (${pins.size}/3)</button>`;
  const buttons = hits.querySelectorAll(".pin");
  for (const button of buttons) {
    const selected = pins.has(button.dataset.id);
    button.setAttribute("aria-pressed", selected);
    button.textContent = selected ? "Unpin" : "Pin";
    button.disabled = !selected && pins.size === 3;
  }
  if (focus) (pins.size ? tray.querySelector("button") : form.elements.q).focus();
}

tray.onclick = event => {
  if (event.target.dataset.remove) {
    pins.delete(event.target.dataset.remove);
    drawPins(true);
  }
  if (event.target.id === "compare") compare();
};

const dialog = document.createElement("dialog");
dialog.className = "sheet comparison";
dialog.setAttribute("aria-labelledby", "comparison-title");
dialog.innerHTML = `<header><h2 id="comparison-title">Compare mechanisms</h2><button autofocus>Close</button></header>
  <p>Grades describe the evidence. A failure mode can be a risk a team designed around. Open a fact to check.</p>
  <div class="scroll" tabindex="0" role="region" aria-label="Mechanisms side by side"></div>`;
document.body.append(dialog);
dialog.querySelector("button").onclick = () => dialog.close();
const panel = dialog.querySelector(".scroll");
let request = 0;
async function compare() {
  const current = ++request;
  const chosen = [...pins.values()];
  panel.textContent = "Loading evidence…";
  dialog.showModal();
  try {
    const data = await index;
    const years = [...new Set(chosen.map(e => e.season))];
    const records = (await Promise.all(years.map(load))).flat();
    const items = chosen.map(pin => records.find(e => e.id === pin.id));
    if (current !== request) return;
    panel.innerHTML = comparison(items, data);
    panel.scrollLeft = dialog.scrollTop = 0;
  } catch {
    if (current === request) panel.textContent = "Evidence unavailable. Close and try again.";
  }
}

function comparison(items, data) {
  const unknown = '<span class="muted">Unknown</span>';
  const title = id => esc(id.replace(/[-_]/g, " "));
  const claim = c => `<p>${esc(c.text)} <span class="tag">${esc(data.say[c.basis])}</span> ${c.sources.map((url, i) =>
    `<a target="_blank" rel="noopener noreferrer" href="${esc(url)}">Source ${i + 1}</a>`).join(" ")}</p>`;
  const proof = facts => `<details><summary>Check ${facts.length === 1 ? "fact" : "facts"}</summary>${facts.map(claim).join("")}</details>`;
  function column(e) {
    const eng = e.engineering, ev = eng.evidence;
    const facts = e.claims.filter(c => c.part === "fact");
    const refs = indexes => proof(indexes.map(i => facts[i]));
    const tags = group => (eng[group] || []).map(t =>
      `<p>${esc(data.labels[group][t.id])}</p>${refs(t.facts)}`).join("");
    const claims = part => e.claims.filter(c => c.part === part).map(claim).join("");
    const pieces = e.pieces.map(p => {
      const dims = Object.entries(p.physical?.dimensions_mm || {}).map(([k,v]) => `${title(k)} ${v} mm`);
      return `<p><strong>${esc(p.id)}</strong> · ${esc(p.size)}<br>${dims.join(", ") || unknown}
        <br>Material · ${esc(p.physical?.material || "Unknown")} · <a target="_blank" rel="noopener noreferrer" href="${esc(data.manuals[e.season])}">Manual</a></p>`;
    }).join("");
    return {
      "Problem": tags("problems"),
      "Team goal": claims("solves"),
      "Game piece": pieces,
      "Conditions": tags("conditions"),
      "Design principle": e.design_types.map(t => esc(t.name) + proof(t.evidence)).join(""),
      "Pattern": tags("patterns"),
      "Failure mode": tags("failures"),
      "Tradeoff": claims("cost"),
      "Evidence": ev && `<strong>${ev.grade} · ${esc(data.grades[ev.grade])}</strong><p>${esc(ev.reason)}</p>${refs(ev.facts)}`,
      "All facts": claims("fact"),
    };
  }
  const cols = items.map(column);
  const metrics = [...new Set(items.flatMap(e => (e.engineering.metrics || []).map(m => m.id)))];
  const row = (label, values) => `<tr><th scope="row">${label}</th>${values.map(v => `<td>${v || unknown}</td>`).join("")}</tr>`;
  const measurements = metrics.map(id => row(title(id), items.map(e => {
    const facts = e.claims.filter(c => c.part === "fact");
    return (e.engineering.metrics || []).filter(m => m.id === id).map(m => claim(facts[m.fact])).join("");
  }))).join("") || row("Metrics", items.map(() => unknown));
  return `<table><thead><tr><th scope="col">Mechanism</th>${items.map(e =>
    `<th scope="col"><span class="type-team">${e.team}</span> ${e.season} · ${esc(e.game)}<br>${link(e)}</th>`).join("")}</tr></thead>
    <tbody>${Object.keys(cols[0]).map(label => (label === "Conditions" ? measurements : "") +
      row(label, cols.map(col => col[label]))).join("")}</tbody></table>`;
}
