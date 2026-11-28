// PlotAtlas: how accepted ML papers plot their results. Unit: one plot panel.
const FIGS = "https://huggingface.co/datasets/fredzzp/atlas-figures/resolve/main/figs/";
const ATLAS = {
  key: "plot", name: "PlotAtlas", repo: "https://github.com/pengzhangzhi/PlotAtlas", masonry: true,
  nav: [["browse", "./", "Plots"], ["taxonomy", "taxonomy.html", "Messages"], ["patterns", "patterns.html", "Templates"], ["use", "use.html", "Use it with an agent"]],
  facets: ["message", "family", "modifier", "chart", "devices", "venue"],
  unit: ["figure", "figures"], unitAll: "plot panels", pageSize: 36,
  groupBy: r => r.paper + "/" + r.fig,          // one card per figure; the best-matching panel speaks for it
  searchHint: "Describe what your plot should show",
  searchText: r => [r.title, r.takeaway, r.pattern_name, r.spec, r.x, r.y, r.encoding, (r.message || []).map(a => label("message", a)).join(" ")].join(" "),
  rank: (a, b) => (b.img ? 1 : 0) - (a.img ? 1 : 0) || TIER[a.tier] - TIER[b.tier],
  prompt: `I have experimental results and need a figure for my paper.
My results and what they should show: {{a path to your data or results, and the point the plot should make}}

Use PlotAtlas: clone https://github.com/pengzhangzhi/PlotAtlas and follow its SKILL.md.
Show me how accepted papers plotted the same kind of message, recommend a design, then write editable
matplotlib code that plots my actual data, render it, and check it.`,
  promptNote: `<a href="patterns.html">The 20 plot templates it builds from</a>`,
  card: r => {
    const ar = r.ar ? Math.min(Math.max(r.ar, 0.6), 5) : 0;
    const fig = r.img ? `<span class="plate"${ar ? ` style="aspect-ratio:${ar}"` : ""}><img loading="lazy" src="${FIGS}${r.paper}/fig${r.fig}.webp" alt="Figure ${r.fig} of ${esc(r.title)}"></span>`
      : `<span class="plate none">${esc(r.spec || r.pattern_name)}<small>No image: the paper's license does not allow hosting it.</small></span>`;
    return `<a class="entry" href="plot.html?id=${encodeURIComponent(r.paper)}#${r.anchor}">${fig}
      <span class="cap"><b>${esc((r.message || []).slice(0, 1).map(m => label("message", m)).join(""))}.</b> ${esc(r.takeaway)}</span>
      <span class="src"><span class="ti">${esc(r.pattern_name)}${r.panel ? ` · panel ${esc(r.panel)}` : ""} · Figure ${r.fig}</span>${esc(r.title)}, ${esc(venueLine(r))}</span></a>`;
  },
  detail(el, m, id) {
    document.title = `Plots: ${m.title} · PlotAtlas`;
    el.innerHTML = `<a class="back" href="./">All plots</a>
      <h1>${esc(m.title)}</h1><p class="by">${esc((m.authors || []).join(", "))}. ${esc(venueLine(m))}.</p>
      ${(m.figures || []).map(f => `<section class="exp" id="f${f.n}">
        <h3>Figure ${f.n}${f.experiment ? ` <span class="kicker" style="display:inline">· <a href="${SITE.experiment}experiment.html?id=${m.id}#${f.experiment}">experiment ${esc(f.experiment)}</a></span>` : ""}</h3>
        <p class="muted">${esc(f.layout || "")}</p>
        ${m.host && f.crop ? `<figure class="figure"><div class="plate"><img loading="lazy" src="${FIGS}${m.id}/fig${f.n}.png" alt="Figure ${f.n}"></div><figcaption>Reproduced from the paper under ${esc((m.img || "").toUpperCase())}. © the authors.</figcaption></figure>`
          : `<p class="muted">The image is not hosted (license). Figure ${f.n} is in the <a href="${esc(m.links?.pdf)}">PDF</a>.</p>`}
        ${f.caption ? `<p class="read" style="margin-top:10px">Figure ${f.n}: ${esc(f.caption)} <span class="quote">Quoted from the paper.</span></p>` : ""}
        ${(f.panels || []).map(p => `<div class="exp" id="f${f.n}${p.label}" style="padding:18px 0">
          <span class="kicker">${p.label ? `Panel ${esc(p.label)} · ` : ""}${(p.message || []).map(x => `<a href="./?message=${x}">${esc(label("message", x))}</a>`).join(" + ")}${(p.modifier || []).length ? " · " + p.modifier.map(x => esc(label("modifier", x))).join(", ") : ""}</span>
          <p class="big" style="margin-top:6px">${esc(p.takeaway_visual)}</p>
          ${p.takeaway_stated_quote ? `<p style="margin-top:6px">${quote({ text: p.takeaway_stated_quote, verified: true })}</p>` : ""}
          <div class="grid2"><dl class="kv2"><dt>x</dt><dd>${esc(p.x?.label)} (${esc(p.x?.scale)})</dd><dt>y</dt><dd>${esc(p.y?.label)} (${esc(p.y?.scale)})</dd>
            <dt>Encoding</dt><dd>${esc(p.encoding)}</dd><dt>Chart</dt><dd>${(p.chart || []).map(c => pill("chart", c)).join("")}</dd></dl>
            <dl class="kv2"><dt>Devices</dt><dd>${(p.devices || []).map(c => pill("devices", c)).join("") || "none"}</dd><dt>Series</dt><dd>${esc((p.series || []).join(", "))}</dd>
            <dt>Data needed</dt><dd>${esc(p.data_requirements)}</dd></dl></div>
          <div class="assess"><h4>Reusable pattern (written by the atlas, not the authors): ${esc(p.pattern_name)}</h4><p><code>${esc(p.pattern_spec)}</code></p>
            <p>${esc(p.critique)}</p>${p.plotkit ? `<p>Template: <a href="patterns.html#${p.plotkit}"><code>plotkit.${p.plotkit}</code></a></p>` : ""}</div>
        </div>`).join("")}
      </section>`).join("")}
      <aside class="facts" style="margin-top:40px"><h2>Paper</h2><ul>${paperLinks(m.links)}</ul><h2>Elsewhere in the Atlas family</h2><ul>${familyLinks(m, "plot")}</ul></aside>`;
    if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
  },
};

async function patternsPage() {
  const [data] = await Promise.all([loadIndex(), loadTax()]);
  const P = await (await fetch("patterns.json")).json();
  document.getElementById("patterns").innerHTML = P.map(p => {
    const n = data.filter(r => (r.message || [])[0] && p.messages.includes(r.message[0])).length;
    return `<section class="exp" id="${p.fn}"><h3><code>plotkit.${p.fn}</code></h3>
      <p class="big" style="margin-top:6px">${esc(p.doc)}</p>
      <div class="tpl-pair"><div class="plate"><img loading="lazy" src="patterns/${p.fn}.png" alt="Example of ${p.fn} with synthetic data"></div>
      <div class="codebox"><pre><code>${esc(p.example)}</code></pre></div></div>
      <p style="margin-top:10px">For messages: ${p.messages.map(m => `<a href="./?message=${m}">${esc(label("message", m))}</a>`).join(", ")} · ${num(n)} examples in the atlas.</p></section>`;
  }).join("");
}
