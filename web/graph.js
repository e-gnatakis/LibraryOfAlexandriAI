const state = {
  entities: [],
  relations: [],
  selected: null,
  query: "",
  type: "all",
  pathResult: null,
};
const $ = (s) => document.querySelector(s);
const esc = (v) =>
  String(v ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const findDirectedPath = window.LibraryGraphPaths.findDirectedPath;
function safeUrl(value) {
  try {
    const url = new URL(value);
    return ["https:", "http:"].includes(url.protocol) ? url.href : null;
  } catch {
    return null;
  }
}
const palette = {
  paper: "#2563eb",
  claim: "#d97706",
  repository: "#0f766e",
  artifact: "#7c3aed",
  dataset: "#be185d",
  review: "#64748b",
  person: "#475569",
  default: "#475569",
};
function layout(nodes, edges) {
  const n = nodes.length,
    pos = new Map();
  nodes.forEach((d, i) => {
    const a = (2 * Math.PI * i) / Math.max(1, n);
    pos.set(d.id, {
      x: 500 + 330 * Math.cos(a),
      y: 350 + 245 * Math.sin(a),
      vx: 0,
      vy: 0,
    });
  });
  const links = edges.filter((e) => pos.has(e.subject) && pos.has(e.object));
  for (let step = 0; step < 360; step++) {
    const forces = new Map(nodes.map((d) => [d.id, { x: 0, y: 0 }]));
    for (let i = 0; i < n; i++)
      for (let j = i + 1; j < n; j++) {
        const a = pos.get(nodes[i].id),
          b = pos.get(nodes[j].id),
          dx = a.x - b.x,
          dy = a.y - b.y,
          dist = Math.max(1, Math.hypot(dx, dy)),
          f = 1500 / (dist * dist);
        forces.get(nodes[i].id).x += (dx / dist) * f;
        forces.get(nodes[i].id).y += (dy / dist) * f;
        forces.get(nodes[j].id).x -= (dx / dist) * f;
        forces.get(nodes[j].id).y -= (dy / dist) * f;
      }
    for (const e of links) {
      const a = pos.get(e.subject),
        b = pos.get(e.object),
        dx = b.x - a.x,
        dy = b.y - a.y,
        dist = Math.max(1, Math.hypot(dx, dy)),
        f = (dist - 150) * 0.012;
      forces.get(e.subject).x += (dx / dist) * f;
      forces.get(e.subject).y += (dy / dist) * f;
      forces.get(e.object).x -= (dx / dist) * f;
      forces.get(e.object).y -= (dy / dist) * f;
    }
    for (const d of nodes) {
      const p = pos.get(d.id),
        f = forces.get(d.id);
      f.x += (500 - p.x) * 0.002;
      f.y += (350 - p.y) * 0.002;
      p.vx = (p.vx + f.x) * 0.82;
      p.vy = (p.vy + f.y) * 0.82;
      p.x = Math.max(48, Math.min(952, p.x + p.vx));
      p.y = Math.max(48, Math.min(652, p.y + p.vy));
    }
  }
  return pos;
}
function visible() {
  return state.entities.filter(
    (e) =>
      (state.type === "all" || e.type === state.type) &&
      (!state.query ||
        [e.title, e.id, e.type, (e.areas || []).join(" ")]
          .join(" ")
          .toLowerCase()
          .includes(state.query)),
  );
}
function render() {
  const nodes = visible(),
    ids = new Set(nodes.map((n) => n.id)),
    edges = state.relations.filter(
      (e) => ids.has(e.subject) && ids.has(e.object),
    ),
    pos = layout(nodes, edges),
    svg = $("#graph");
  // Filtering can remove a selected entity. Normalize before deriving any
  // picker, neighbours, node or edge markup, not after replacing the SVG.
  const selectedWasHidden = state.selected !== null && !ids.has(state.selected);
  if (selectedWasHidden) state.selected = null;
  const picker = $("#entity-picker");
  const previous = picker.value;
  picker.replaceChildren(new Option("Choose an entity…", ""));
  for (const n of [...nodes].sort((a,b)=>a.title.localeCompare(b.title)||a.id.localeCompare(b.id)))
    picker.add(new Option(n.title+" · "+n.id,n.id));
  picker.value = ids.has(state.selected) ? state.selected : !selectedWasHidden && ids.has(previous) ? previous : "";
  $("#inspect-entity").disabled = !picker.value;
  const neighbors = new Set(),
    pathNodeIds = new Set(),
    pathRelationIds = new Set();
  if (state.selected) {
    neighbors.add(state.selected);
    edges.forEach((e) => {
      if (e.subject === state.selected) neighbors.add(e.object);
      if (e.object === state.selected) neighbors.add(e.subject);
    });
  }
  if (
    state.pathResult &&
    !state.pathResult.notFound &&
    !state.pathResult.invalid
  ) {
    state.pathResult.nodes.forEach((n) => pathNodeIds.add(n.id));
    state.pathResult.relations.forEach((r) => pathRelationIds.add(r.id));
  }
  const edgeMarkup = edges
    .map((e) => {
      const a = pos.get(e.subject),
        b = pos.get(e.object),
        active =
          !state.selected ||
          (neighbors.has(e.subject) && neighbors.has(e.object)),
        onPath = pathRelationIds.has(e.id),
        mx = (a.x + b.x) / 2,
        my = (a.y + b.y) / 2;
      return (
        '<g class="edge-group ' +
        (active ? "connected" : "dimmed") +
        (onPath ? " path-edge" : "") +
        '"><line class="edge" x1="' +
        a.x +
        '" y1="' +
        a.y +
        '" x2="' +
        b.x +
        '" y2="' +
        b.y +
        '" marker-end="url(#arrow)"><title>' +
        esc(e.predicate) +
        '</title></line><text class="edge-label" x="' +
        mx +
        '" y="' +
        (my - 5) +
        '">' +
        esc(e.predicate || "related") +
        "</text></g>"
      );
    })
    .join("");
  const nodeMarkup = nodes
    .map((n) => {
      const p = pos.get(n.id),
        r = state.selected === n.id ? 11 : 8,
        cls =
          (state.selected === n.id
            ? "selected"
            : state.selected
              ? neighbors.has(n.id)
                ? "connected"
                : "dimmed"
              : "") + (pathNodeIds.has(n.id) ? " path-node" : "");
      return (
        '<g class="node ' +
        cls +
        '" transform="translate(' +
        p.x +
        " " +
        p.y +
        ')" tabindex="0" role="button" aria-label="Open ' +
        esc(n.title) +
        '" data-node="' +
        esc(n.id) +
        '"><circle r="' +
        r +
        '" fill="' +
        (palette[n.type] || palette.default) +
        '"></circle><text x="13" y="4">' +
        esc(n.title.length > 25 ? n.title.slice(0, 23) + "…" : n.title) +
        "</text></g>"
      );
    })
    .join("");
  svg.innerHTML =
    '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#8293a8"></path></marker></defs><g class="edges">' +
    edgeMarkup +
    '</g><g class="nodes">' +
    nodeMarkup +
    "</g>";
  $("#graph-count").textContent =
    nodes.length +
    " entities · " +
    edges.length +
    " sourced relations" +
    (state.selected && ids.has(state.selected) ? " · 1-hop focus" : "") +
    (pathRelationIds.size ? " · " + pathRelationIds.size + " path steps" : "");
  $("#empty").hidden = nodes.length > 0;
  if (state.selected && ids.has(state.selected)) showDetails(state.selected);
  else if (!ids.has(state.selected)) {
    $("#details").innerHTML =
      '<h2 id="inspector-heading" tabindex="-1">Selected graph entity</h2><p class="muted">Select a node to inspect its evidence trail and connected records.</p>';
  }
}
function showDetails(id) {
  const e = state.entities.find((x) => x.id === id);
  if (!e) return;
  state.selected = id;
  const rels = state.relations.filter(
    (r) => r.subject === id || r.object === id,
  );
  const related = rels
    .map((r) => {
      const outgoing = r.subject === id,
        other = state.entities.find(
          (x) => x.id === (outgoing ? r.object : r.subject),
        );
      const urls = (r.source_urls || [])
        .map((u) => {
          const safe = safeUrl(u);
          return safe
            ? '<a href="' +
                esc(safe) +
                '" target="_blank" rel="noopener noreferrer">Source ↗</a>'
            : "";
        })
        .filter(Boolean)
        .join(" ");
      return (
        '<li><span class="predicate">' +
        (outgoing ? "→ " : "← ") +
        esc(r.predicate) +
        '</span> <button class="related" data-node="' +
        esc(other?.id || "") +
        '">' +
        esc(other?.title || "Unknown endpoint") +
        "</button><p>" +
        esc(r.basis || "Basis not recorded") +
        "</p>" +
        (r.notes ? "<p>" + esc(r.notes) + "</p>" : "") +
        urls +
        "</li>"
      );
    })
    .join("");
  const canonical = safeUrl(e.canonical_url);
  const metadata = [
    e.record_status
      ? "<p><strong>Record status:</strong> " + esc(e.record_status) + "</p>"
      : "",
    e.publication_status
      ? "<p><strong>Publication status:</strong> " +
        esc(e.publication_status) +
        "</p>"
      : "",
  ].join("");
  $("#details").innerHTML =
    '<p class="eyebrow">' +
    esc(e.type || "entity") +
    '</p><h2 id="inspector-heading" tabindex="-1">' +
    esc(e.title) +
    "</h2><code>" +
    esc(e.id) +
    "</code>" +
    (e.description ? "<p>" + esc(e.description) + "</p>" : "") +
    '<p class="muted">' +
    esc((e.areas || []).join(" · ") || "Research areas not recorded") +
    "</p>" +
    metadata +
    (e.id === "claim-noaa-marine-co2-decade-contrast"
      ? '<p><strong>Auxiliary evidence:</strong> archived arithmetic check and synthetic negative control are available in the linked Explorer record. Not canonical admission or proof of original measurements.</p>'
      : "") +
    (e.license ? "<p><strong>License:</strong> " + esc(e.license) + "</p>" : "") +
    (e.external_ids?.doi ? "<p><strong>DOI:</strong> " + esc(e.external_ids.doi) + "</p>" : "") +
    (canonical
      ? '<p><a href="' +
        esc(canonical) +
        '" target="_blank" rel="noopener noreferrer">Canonical source ↗</a></p>'
      : "") +
    "<h3>Registered relationships (" +
    rels.length +
    ")</h3>" +
    (rels.length
      ? '<ul class="relation-list">' + related + "</ul>"
      : '<p class="muted">No sourced relationships recorded.</p>');
  const explorer = document.createElement("a");
  explorer.href =
    "./index.html?record=" + encodeURIComponent(e.discovery_id || e.id);
  explorer.textContent = e.discovery_id
    ? "Inspect evidence and limitations"
    : "Inspect catalogue record";
  $("#details").append(explorer);
  const impact=document.createElement("a");
  impact.href="./source-impact.html?kind=entity&value="+encodeURIComponent(e.id);
  impact.textContent="Discover source impact";
  const paragraph=document.createElement("p");paragraph.append(impact);$("#details").append(paragraph);
  const back=document.createElement("button");back.type="button";back.className="related";back.textContent="Back to matching entity picker";back.addEventListener("click",()=>$("#entity-picker").focus());$("#details").append(back);
}
function renderPathResult() {
  const panel = $("#path-result"),
    result = state.pathResult;
  if (!result) {
    panel.hidden = true;
    panel.innerHTML = "";
    $("#clear-path").disabled = true;
    $("#path-announcement").textContent="No path selected.";
    return;
  }
  panel.hidden = false;
  $("#clear-path").disabled = false;
  if (result.invalid) {
    $("#path-announcement").textContent="Choose both a starting entity and a destination.";
    panel.innerHTML =
      '<p class="muted">Choose both a starting entity and a destination.</p>';
    return;
  }
  if (result.notFound) {
    $("#path-announcement").textContent="No recorded directed path found.";
    const start = state.entities.find((e) => e.id === result.startId),
      end = state.entities.find((e) => e.id === result.endId);
    panel.innerHTML =
      "<p><strong>No recorded directed path found.</strong></p><p>No sequence of currently registered subject → object relationships connects <strong>" +
      esc(start?.title || result.startId) +
      "</strong> to <strong>" +
      esc(end?.title || result.endId) +
      "</strong>. This means no path is recorded in this registry; it does not establish that no scientific relationship exists.</p>";
    return;
  }
  const nodes = result.nodes,
    relations = result.relations;
  $("#path-announcement").textContent="Recorded directed path: "+relations.length+" sourced steps.";
  const route = nodes
    .map(
      (node, index) =>
        '<li><button class="path-node-link" type="button" data-node="' +
        esc(node.id) +
        '">' +
        esc(node.title) +
        '</button><span class="path-id">' +
        esc(node.id) +
        "</span></li>",
    )
    .join("");
  const steps = relations
    .map((relation, index) => {
      const from = nodes[index],
        to = nodes[index + 1],
        sources = (relation.source_urls || [])
          .map((url) => {
            const safe = safeUrl(url);
            return safe
              ? '<a href="' +
                  esc(safe) +
                  '" target="_blank" rel="noopener noreferrer">Source ↗</a>'
              : "";
          })
          .filter(Boolean)
          .join(" ");
      return (
        "<li><p><strong>" +
        esc(from.title) +
        '</strong> <span class="predicate">— ' +
        esc(relation.predicate) +
        " →</span> <strong>" +
        esc(to.title) +
        '</strong></p><p><span class="muted">Basis:</span> ' +
        esc(relation.basis || "Not recorded") +
        "</p>" +
        (relation.notes ? "<p>" + esc(relation.notes) + "</p>" : "") +
        '<div class="path-sources">' +
        sources +
        "</div></li>"
      );
    })
    .join("");
  panel.innerHTML =
    '<div class="path-summary"><strong>Recorded path found</strong><span>' +
    relations.length +
    " relationship step" +
    (relations.length === 1 ? "" : "s") +
    '</span></div><div class="path-columns"><div><h3>Route</h3><ol class="path-route">' +
    route +
    '</ol></div><div><h3>Evidence for each relationship</h3><ol class="path-steps">' +
    steps +
    '</ol></div></div><p class="muted path-footnote">This is the shortest path in the current registry, not a proof of the scientific claims represented by its nodes.</p>';
}
function populateEntitySelectors() {
  const options = state.entities
    .slice()
    .sort((a, b) => a.title.localeCompare(b.title))
    .map(
      (e) =>
        '<option value="' +
        esc(e.id) +
        '">' +
        esc(e.title) +
        " · " +
        esc(e.type) +
        "</option>",
    )
    .join("");
  $("#path-start").innerHTML =
    '<option value="">Choose a starting entity…</option>' + options;
  $("#path-end").innerHTML =
    '<option value="">Choose a destination entity…</option>' + options;
}
async function load() {
  try {
    const [a, b] = await Promise.all([
      fetch("../registry/entities.json"),
      fetch("../registry/relations.json"),
    ]);
    if (!a.ok || !b.ok) throw Error("Registry files could not be loaded.");
    const x = await a.json(),
      y = await b.json();
    state.entities = x.entities || [];
    state.relations = y.relations || [];
    $("#type-filter").innerHTML =
      '<option value="all">All entity types</option>' +
      [...new Set(state.entities.map((e) => e.type).filter(Boolean))]
        .sort()
        .map((t) => '<option value="' + esc(t) + '">' + esc(t) + "</option>")
        .join("");
    const requested = new URLSearchParams(location.search).get("entity");
    if (state.entities.some((e) => e.id === requested))
      state.selected = requested;
    populateEntitySelectors();
    renderPathResult();
    render();
  } catch (e) {
    $("#error").hidden = false;
    $("#error").textContent =
      e.message +
      " Run the pinned local Explorer from the repository root: python -B scripts/safe_explorer.py --port 8767, then open http://127.0.0.1:8767/web/.";
  }
}
$("#search").addEventListener("input", (e) => {
  state.query = e.target.value.trim().toLowerCase();
  render();
});
$("#type-filter").addEventListener("change", (e) => {
  state.type = e.target.value;
  render();
});
$("#find-path").addEventListener("click", () => {
  const startId = $("#path-start").value,
    endId = $("#path-end").value;
  if (!startId || !endId) {
    state.pathResult = { invalid: true };
    renderPathResult();
    return;
  }
  const result = findDirectedPath(
    state.entities,
    state.relations,
    startId,
    endId,
  );
  state.pathResult = result || { notFound: true, startId, endId };
  state.selected = null;
  if (result) {
    state.query = "";
    state.type = "all";
    $("#search").value = "";
    $("#type-filter").value = "all";
  }
  renderPathResult();
  render();
});
$("#clear-path").addEventListener("click", () => {
  state.pathResult = null;
  state.selected = null;
  renderPathResult();
  render();
  $("#find-path").focus();
});
// DOM re-render replaces the clicked control or SVG node. Open a visible
// textual inspector heading explicitly, rather than letting focus fall to body.
function openEntity(id) {
  if (!state.entities.some(e=>e.id===id)) return;
  if (!visible().some(e=>e.id===id)) {
    // Following an explicit relationship or route may leave the current filter.
    state.query="";state.type="all";$("#search").value="";$("#type-filter").value="all";
  }
  state.selected=id;
  render();
  $("#inspector-heading").focus();
}
$("#entity-picker").addEventListener("change",()=>{$("#inspect-entity").disabled=!$("#entity-picker").value;});
$("#inspect-entity").addEventListener("click",()=>openEntity($("#entity-picker").value));
$("#graph").addEventListener("click", (e) => {
  const g = e.target.closest("[data-node]");
  if (g) openEntity(g.dataset.node);
});
$("#graph").addEventListener("keydown", (e) => {
  const g = e.target.closest("[data-node]");
  if (g && (e.key === "Enter" || e.key === " ")) {
    e.preventDefault();
    openEntity(g.dataset.node);
  }
});
$("#details").addEventListener("click", (e) => {
  const b = e.target.closest("[data-node]");
  if (b) openEntity(b.dataset.node);
});
$("#path-result").addEventListener("click", (e) => {
  const b = e.target.closest("[data-node]");
  if (b) openEntity(b.dataset.node);
});
load();
