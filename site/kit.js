// Atlas kit: shared front-end for the Atlas family (StoryAtlas, ExperimentAtlas, PlotAtlas).
// Each site sets window.ATLAS = {key, name, repo, nav, facets, card, detail, ...} in atlas.js, then calls a page function.
const FAMILY = [
  ["fig1", "Fig1 Atlas", "https://pengzhangzhi.github.io/Fig1-Atlas/", "Figure 1s"],
  ["story", "StoryAtlas", "https://pengzhangzhi.github.io/StoryAtlas/", "how papers frame their work"],
  ["experiment", "ExperimentAtlas", "https://pengzhangzhi.github.io/ExperimentAtlas/", "how claims are tested"],
  ["plot", "PlotAtlas", "https://pengzhangzhi.github.io/PlotAtlas/", "how results are plotted"],
];
const SITE = Object.fromEntries(FAMILY.map(([k, , u]) => [k, u]));
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const num = n => Number(n).toLocaleString("en-US");
const node = html => { const t = document.createElement("template"); t.innerHTML = html.trim(); return t.content.firstElementChild; };
const TIER = { oral: 0, spotlight: 1, poster: 2 };
const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
const venueLine = r => r.tier && r.tier !== "poster" ? `${r.venue}, ${r.tier}` : r.venue;
const label = (axis, v) => { const t = ATLAS.tax?.axes?.[axis]?.labels?.[v]; return t?.name || (typeof v === "string" ? v.replace(/^other:/, "").replace(/-/g, " ") : v); };
const pill = (axis, v, href) => `<a class="tag" href="${href ?? `./?${axis}=${encodeURIComponent(v)}`}">${esc(label(axis, v))}</a>`;

let INDEX = null, TAX = null;
async function loadIndex() { if (!INDEX) INDEX = await (await fetch("index.json")).json(); return INDEX; }
async function loadTax() { if (!TAX) TAX = await (await fetch("taxonomy.json")).json(); ATLAS.tax = TAX; return TAX; }

function chrome(active) {
  const A = ATLAS;
  document.getElementById("top").outerHTML = `<header class="top"><div class="brandbox"><a class="brand" href="./">${A.name}</a>
    <details class="family"><summary aria-label="The Atlas family">Atlas family</summary><ul>${FAMILY.map(([k, n, u, d]) =>
      `<li${k === A.key ? ' class="here"' : ""}><a href="${u}">${n}</a> <span>${d}</span></li>`).join("")}</ul></details></div>
    <nav aria-label="Main">${A.nav.map(([k, h, t]) => `<a href="${h}"${k === active ? ' aria-current="page"' : ""}>${t}</a>`).join("")}<a href="${A.repo}">GitHub</a></nav></header>`;
  document.getElementById("foot").outerHTML = `<footer class="foot"><p>${A.name} is part of the Atlas family, built from accepted ICLR, ICML and NeurIPS 2026 papers.
    Quoted text is the authors'; it is marked as a quote and was checked against the paper. Everything else (labels, templates, critiques) is written by a model and can be wrong.
    Images are shown only for papers under an open license.</p>
    <p>Authors: to remove an entry, <a href="${A.repo}/issues">open an issue</a>. Non-commercial project.</p></footer>`;
}

function promptBox(el, text, labelText = "Paste into Claude Code or Codex", note = "") {
  const shown = esc(text).replace(/\{\{(.+?)\}\}/g, '<span class="ph">$1</span>');
  const plain = text.replace(/\{\{(.+?)\}\}/g, "<$1>");
  el.innerHTML = `<div class="lbl"><span>${labelText}</span><button class="btn" type="button">Copy prompt</button></div><pre>${shown}</pre>${note ? `<p class="note">${note}</p>` : ""}`;
  const btn = el.querySelector("button"), pre = el.querySelector("pre");
  btn.onclick = async () => {
    try { await navigator.clipboard.writeText(plain); }
    catch { const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); try { document.execCommand("copy"); } catch {} }
    btn.textContent = "Copied"; btn.classList.add("done"); setTimeout(() => { btn.textContent = "Copy prompt"; btn.classList.remove("done"); }, 1600);
  };
}

const quote = q => q && q.text ? (q.verified ? `<q class="src">${esc(q.text)}</q>` : `<span class="unver">${esc(q.text)} <small>(not found verbatim in the paper)</small></span>`) : "";

// ---------- search: keyword (BM25) now, meaning (embeddings, in the browser) when the model is ready ----------
const tok = s => (s || "").toLowerCase().match(/[a-z0-9]+(?:-[a-z0-9]+)*/g) || [];
function bm25(data, textOf) {
  const docs = data.map(r => tok(textOf(r))), df = new Map(), N = docs.length;
  const avg = docs.reduce((a, d) => a + d.length, 0) / Math.max(N, 1);
  docs.forEach(d => new Set(d).forEach(w => df.set(w, (df.get(w) || 0) + 1)));
  const tf = docs.map(d => { const m = new Map(); d.forEach(w => m.set(w, (m.get(w) || 0) + 1)); return m; });
  return q => { const qs = [...new Set(tok(q))]; return tf.map((m, i) => { let s = 0;
    for (const w of qs) { const f = m.get(w) || [...m.keys()].filter(k => w.length > 3 && k.startsWith(w)).reduce((a, k) => a + m.get(k), 0); if (!f) continue;
      const idf = Math.log(1 + (N - (df.get(w) || 1) + 0.5) / ((df.get(w) || 1) + 0.5)); s += idf * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * docs[i].length / avg)); }
    return s; }); };
}
let EMB = null;   // {model, vecs: Int8Array, dim, scale}
async function semantic() {
  if (EMB) return EMB;
  EMB = (async () => {
    const meta = await (await fetch("vectors.json")).json();
    const buf = new Int8Array(await (await fetch("vectors.bin")).arrayBuffer());
    const { pipeline, env } = await import("https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.0.2");
    env.allowLocalModels = false;
    const model = await pipeline("feature-extraction", meta.model, { quantized: true });
    return { model, vecs: buf, dim: meta.dim, prefix: meta.query_prefix || "", ids: meta.ids };
  })();
  return EMB;
}
async function semanticScores(q, n) {
  const E = await semantic();
  const out = await E.model(E.prefix + q, { pooling: "cls", normalize: true });
  const v = out.data, d = E.dim, s = new Float32Array(n);
  for (let i = 0; i < n; i++) { let t = 0; const o = i * d; for (let j = 0; j < d; j++) t += v[j] * E.vecs[o + j]; s[i] = t / 127; }
  return s;
}

// ---------- browse page ----------
async function browse() {
  const A = ATLAS, grid = document.getElementById("grid"), status = document.getElementById("status"), rail = document.getElementById("rail"), more = document.getElementById("more");
  let data;
  try { [data] = await Promise.all([loadIndex(), loadTax()]); } catch { status.textContent = "The index did not load. Reload the page to try again."; return; }
  document.querySelectorAll("[data-count]").forEach(e => e.textContent = num(data.length));
  if (A.onLoad) A.onLoad(data);
  const facetVals = r => ax => [].concat(r[ax] ?? []);
  const count = {}; for (const ax of A.facets) { count[ax] = {}; for (const r of data) facetVals(r)(ax).forEach(v => count[ax][v] = (count[ax][v] || 0) + 1); }
  const tx = TAX.axes;
  const facetHtml = (ax, i) => {
    const order = tx[ax] ? Object.keys(tx[ax].labels).filter(k => count[ax][k]) : Object.keys(count[ax]).sort((a, b) => count[ax][b] - count[ax][a]);
    const extra = Object.keys(count[ax]).filter(k => !order.includes(k)).sort((a, b) => count[ax][b] - count[ax][a]);
    const all = order.concat(extra).slice(0, 40);
    if (i === 0) return `<h2 class="rolehead">${esc(tx[ax]?.title || ax)}</h2><div class="roles"><button class="rolebtn" type="button" data-ax="${ax}" data-v=""><span class="nm">All</span><span class="n">${num(data.length)}</span></button>
      ${all.map(k => `<button class="rolebtn" type="button" data-ax="${ax}" data-v="${esc(k)}"><span class="nm">${esc(label(ax, k))}</span><span class="n">${num(count[ax][k])}</span>${tx[ax]?.labels?.[k]?.def ? `<span class="df">${esc(tx[ax].labels[k].def)}</span>` : ""}</button>`).join("")}</div>`;
    return `<h2>${esc(tx[ax]?.title || ax)}</h2>${all.map(k => `<label class="check"><input type="checkbox" data-f="${ax}" value="${esc(k)}">${esc(label(ax, k))}<span class="n">${num(count[ax][k])}</span></label>`).join("")}`;
  };
  rail.innerHTML = `<input type="search" id="q" placeholder="${esc(A.searchHint)}" aria-label="${esc(A.searchHint)}">
    <p class="semnote" id="semnote">Keyword search. Search by meaning starts when the model has loaded.</p>
    ${facetHtml(A.facets[0], 0)}<details id="flt"><summary>More filters</summary>${A.facets.slice(1).map(facetHtml).join("")}</details>`;
  const flt = document.getElementById("flt"), q = document.getElementById("q"), semnote = document.getElementById("semnote");
  if (matchMedia("(min-width: 901px)").matches) flt.open = true;
  const P = new URLSearchParams(location.search), main = A.facets[0];
  let pick = P.get(main) || ""; q.value = P.get("q") || "";
  for (const ax of A.facets.slice(1)) { const want = new Set((P.get(ax) || "").split(",").filter(Boolean)); rail.querySelectorAll(`input[data-f="${ax}"]`).forEach(i => i.checked = want.has(i.value)); }
  const kw = bm25(data, A.searchText);
  data.forEach(r => r._k = hash(r.id));
  let hits = [], shown = 0, sem = null, semQ = "", semReady = false;
  const page = () => { const next = hits.slice(shown, shown + A.pageSize); shown += next.length; next.forEach(r => grid.append(node(A.card(r)))); more.hidden = shown >= hits.length; };
  const apply = () => {
    const sel = {}; rail.querySelectorAll("input[data-f]:checked").forEach(i => (sel[i.dataset.f] ||= new Set()).add(i.value));
    const qq = q.value.trim(); let score = null;
    if (qq) { const k = kw(qq), mx = Math.max(...k, 1e-9); score = k.map(x => x / mx);
      if (sem && semQ === qq) score = score.map((x, i) => 0.35 * x + Math.max(0, (sem[i] - 0.45) / 0.4)); }
    const cut = score ? Math.max(0.05, 0.3 * Math.max(...score)) : 0;   // keep matches within reach of the best one
    hits = data.map((r, i) => [r, score ? score[i] : 0]).filter(([r, s]) => (!pick || facetVals(r)(main).includes(pick))
      && Object.entries(sel).every(([ax, set]) => facetVals(r)(ax).some(v => set.has(v))) && (!score || s >= cut));
    hits.sort((a, b) => b[1] - a[1] || (A.rank ? A.rank(a[0], b[0]) : 0) || a[0]._k - b[0]._k); hits = hits.map(x => x[0]);
    let nAll = hits.length;
    if (A.groupBy) { const seen = new Set(); hits = hits.filter(r => { const g = A.groupBy(r); if (seen.has(g)) return false; seen.add(g); return true; }); }
    rail.querySelectorAll(".rolebtn").forEach(b => b.setAttribute("aria-pressed", b.dataset.v === pick));
    const U = new URLSearchParams(); if (pick) U.set(main, pick); if (qq) U.set("q", qq); for (const k in sel) U.set(k, [...sel[k]].join(","));
    const qs = U.toString(); history.replaceState(null, "", qs ? "?" + qs : location.pathname);
    status.innerHTML = hits.length ? `${num(hits.length)} ${hits.length === 1 ? A.unit[0] : A.unit[1]}${A.groupBy && nAll !== hits.length ? ` (${num(nAll)} ${A.unitAll})` : ""}${pick ? ` · ${esc(label(main, pick))}` : ""}${qs ? `<button type="button" id="clear">Clear</button>` : ""}`
      : `Nothing matches. Try other words or fewer filters.<button type="button" id="clear">Clear</button>`;
    grid.textContent = ""; shown = 0; page();
  };
  let t; q.addEventListener("input", () => { clearTimeout(t); t = setTimeout(async () => { apply(); const qq = q.value.trim(); if (!qq) return;
    try { if (!semReady) semnote.textContent = "Loading the search-by-meaning model (about 30 MB, once)…";
      const s = await semanticScores(qq, data.length); semReady = true; semnote.textContent = "Searching by meaning and keywords.";
      if (q.value.trim() === qq) { sem = s; semQ = qq; apply(); } } catch (e) { semnote.textContent = "Keyword search only (the meaning model could not load)."; } }, 220); });
  rail.addEventListener("change", e => { if (e.target.matches("input[type=checkbox]")) apply(); });
  rail.addEventListener("click", e => { const b = e.target.closest(".rolebtn"); if (b) { pick = b.dataset.v; apply(); } });
  status.addEventListener("click", e => { if (e.target.id === "clear") { pick = ""; q.value = ""; rail.querySelectorAll("input[type=checkbox]").forEach(i => i.checked = false); apply(); } });
  more.onclick = page;
  apply();
  if (q.value.trim()) q.dispatchEvent(new Event("input"));
}

// ---------- taxonomy page ----------
async function taxonomyPage() {
  const [data, tax] = await Promise.all([loadIndex(), loadTax()]);
  const el = document.getElementById("tax");
  el.innerHTML = (ATLAS.taxOrder || Object.keys(tax.axes)).map(ax => { const a = tax.axes[ax]; if (!a) return "";
    const c = {}; data.forEach(r => [].concat(r[ax] ?? []).forEach(v => c[v] = (c[v] || 0) + 1));
    return `<section class="axis" id="${ax}"><h2>${esc(a.title)}</h2><p class="argues">${esc(a.q)}</p><dl class="labels">${Object.entries(a.labels).map(([k, l]) =>
      `<dt><a href="./?${ax}=${encodeURIComponent(k)}">${esc(l.name || k)}</a> <span class="n">${num(c[k] || 0)}</span></dt><dd>${esc(l.def || "")}${l.example ? `<br><span class="ex">Example: ${esc(l.example)}</span>` : ""}</dd>`).join("")}</dl></section>`; }).join("");
}

// ---------- detail page helpers ----------
async function detail() {
  const id = new URLSearchParams(location.search).get("id") || "", el = document.getElementById("detail");
  await loadTax();
  const pid = id.split("/")[0];
  let rec;
  try { rec = await (await fetch(`p/${encodeURIComponent(pid)}.json`)).json(); } catch {}
  if (!rec) { el.innerHTML = `<p>Nothing with the id <code>${esc(id)}</code>. <a href="./">Back</a>.</p>`; return; }
  ATLAS.detail(el, rec, id);
}
const paperLinks = L => [["arxiv", "arXiv"], ["openreview", "OpenReview"], ["pdf", "PDF"]].filter(([k]) => L?.[k]).map(([k, t]) => `<li><a href="${esc(L[k])}" target="_blank" rel="noopener">${t}</a></li>`).join("");
const familyLinks = (rec, here) => {
  const x = [];
  if (here !== "fig1" && rec.fig1) x.push(`<li><a href="${SITE.fig1}paper.html?id=${rec.id}">Figure 1 in Fig1 Atlas</a></li>`);
  if (here !== "story") x.push(`<li><a href="${SITE.story}story.html?id=${rec.id}">The paper's story in StoryAtlas</a></li>`);
  if (here !== "experiment" && rec.n_experiments) x.push(`<li><a href="${SITE.experiment}experiment.html?id=${rec.id}">${rec.n_experiments} experiments in ExperimentAtlas</a></li>`);
  if (here !== "plot" && rec.n_panels) x.push(`<li><a href="${SITE.plot}plot.html?id=${rec.id}">${rec.n_panels} plots in PlotAtlas</a></li>`);
  return x.join("");
};
