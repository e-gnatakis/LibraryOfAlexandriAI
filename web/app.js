const FILES = {
  repositories: "../registry/repositories.json",
  entities: "../registry/entities.json",
  relations: "../registry/relations.json",
  discoveries: "../registry/discoveries.json",
};
const CANONICAL_EMPTY_SHA256 = "c6fb299ba3b5878911cf6e6bea01a9425db286b48a47547e8467c4a979383f0a";
const AUXILIARY_SHA256 = "d644578b79afa823ce1ef5810250029a6daa2dc46a4a492ffedb520e162cbcb5";
const PALMER_AUXILIARY_SHA256 = "4a2fc7c210b0a6d878de516b8adddb891323ba01e87990c8c22d85fbf1555870";
const state = {
  repositories: [],
  entities: [],
  relations: [],
  discoveries: [],
  verification_records: [],
  canonicalAvailable: false,
  auxiliary: null,
  palmerAuxiliary: null,
  records: [],
  selectedId: null,
  query: "",
  filter: "all",
};
const $ = (s) => document.querySelector(s);
const esc = (v) =>
  String(v ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      })[c],
  );

function safeUrl(v) {
  try {
    const u = new URL(v);
    return ["https:", "http:"].includes(u.protocol) ? u.href : null;
  } catch {
    return null;
  }
}

function collect(v, path = "", out = []) {
  if (Array.isArray(v)) v.forEach((x) => collect(x, path, out));
  else if (v && typeof v === "object")
    Object.entries(v).forEach(([k, x]) =>
      collect(x, path ? path + "." + k : k, out),
    );
  else if (v !== null && v !== undefined)
    out.push({
      path,
      value: String(v),
    });
  return out;
}

function makeRecords() {
  const mirrors = new Map(
    state.entities
      .filter((e) => e.type === "repository")
      .map((e) => [e.canonical_url, e]),
  );
  const claims = new Map(
    state.entities
      .filter((e) => e.type === "claim")
      .map((e) => [e.discovery_id, e]),
  );
  const row = (record, type, sourceKind, node) => ({
    id: record.id,
    title: record.title,
    record,
    type,
    sourceKind,
    node,
  });
  return [
    ...state.repositories.map((r) =>
      row(r, "repository", "repository-record", mirrors.get(r.canonical_url)),
    ),
    ...state.entities
      .filter((e) => e.type !== "repository")
      .map((e) => row(e, e.type, "entity", e)),
    ...state.discoveries.map((d) =>
      row(d, "discovery", "discovery", claims.get(d.id)),
    ),
  ];
}

function findRecord(id) {
  return (
    state.records.find((item) => item.id === id) ||
    state.records.find(
      (item) => item.type === "repository" && item.node?.id === id,
    )
  );
}

function match(item, q) {
  q = q.trim().toLowerCase();
  if (!q) return {score:1,matched_fields:[]};
  const fields = collect(item.record);
  if (item.type === "repository") collect(item.node, "entity", fields);
  const matched_fields=[...new Set(fields.filter(f=>f.value.toLowerCase().includes(q)).map(f=>f.path))].sort();
  if (!matched_fields.length) return {score:0,matched_fields};
  const id = item.id.toLowerCase(),
    title = item.title.toLowerCase(),
    url = String(item.record.canonical_url || "").toLowerCase();
  if (
    q === id ||
    q === url ||
    (item.type === "repository" && q === item.node?.id.toLowerCase())
  )
    return {score:100,matched_fields};
  if (q === title) return {score:90,matched_fields};
  if (title.includes(q)) return {score:70,matched_fields};
  if (id.includes(q) || url.includes(q)) return {score:60,matched_fields};
  return {score:20,matched_fields};
}

function summary(item) {
  const r = item.record;
  if (r.assessment?.author_claim === "comparison_target")
    return r.assessment.details.comparison_status + " · " + r.scope;
  return (
    r.claim ||
    r.description ||
    r.scope ||
    (Array.isArray(r.areas) ? r.areas.join(" · ") : "")
  );
}

function matchingRows() {
  return state.records
    .filter((x) => state.filter === "all" || x.type === state.filter)
    .map((item) => ({ item, ...match(item, state.query) }))
    .filter((x) => x.score)
    .sort(
      (a, b) =>
        b.score - a.score ||
        a.item.title.localeCompare(b.item.title) ||
        a.item.id.localeCompare(b.item.id),
    );
}

function renderResults() {
  const rows = matchingRows();

  $("#result-count").textContent =
    rows.length + (state.query ? " matching records" : " records available");
  $("#results-list").innerHTML = rows.length
    ? rows
        .map(
          ({ item, matched_fields }) =>
            '<button class="result-item" type="button" data-record-id="' +
            esc(item.id) +
            '" aria-pressed="' +
            (state.selectedId === item.id) +
            '"><span class="result-meta"><span class="type-tag">' +
            (item.sourceKind === "entity"
              ? esc(item.type) + " · entity"
              : esc(item.type)) +
            '</span><span class="record-id">' +
            esc(item.id) +
            "</span></span><strong>" +
            esc(item.title) +
            "</strong>" +
            (summary(item)
              ? '<span class="result-summary">' + esc(summary(item)) + "</span>"
              : "") +
            (matched_fields.length
              ? '<span class="result-match"><span class="match-label">Matched fields: </span>' +
                matched_fields.map(p=>'<code>'+esc(p)+'</code>').join(', ')+'</span>'
              : "") +
            "</button>",
        )
        .join("")
    : '<div class="no-results">No matching records. Try a broader term, a stable ID, or an arXiv identifier.</div>';
}

function link(url, label) {
  const u = safeUrl(url);
  return u
    ? '<a href="' +
        esc(u) +
        '" target="_blank" rel="noopener noreferrer">' +
        esc(label || u) +
        "</a>"
    : "";
}

function section(title, body) {
  return (
    '<section class="detail-section"><h3>' +
    esc(title) +
    "</h3>" +
    body +
    "</section>"
  );
}

function list(items) {
  return Array.isArray(items) && items.length
    ? "<ul>" + items.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>"
    : "<p>Not recorded.</p>";
}

function kv(obj) {
  if (!obj || typeof obj !== "object") return "";
  return (
    '<div class="kv-grid">' +
    Object.entries(obj)
      .map(
        ([k, v]) =>
          '<div class="kv"><span>' +
          esc(k.replaceAll("_", " ")) +
          "</span><strong>" +
          esc(typeof v === "object" ? JSON.stringify(v) : v) +
          "</strong></div>",
      )
      .join("") +
    "</div>"
  );
}

function entityId(item) {
  return item.node?.id;
}

function navigation(item) {
  const id = entityId(item);
  if (!id) return "";
  const buttons = [];
  if (item.type === "discovery") {
    buttons.push(
      '<button type="button" data-entity-id="' +
        esc(id) +
        '">Open claim · ' +
        esc(id) +
        "</button>",
    );
  }
  if (item.type === "claim" && item.record.discovery_id) {
    buttons.push(
      '<button type="button" data-entity-id="' +
        esc(item.record.discovery_id) +
        '">Open discovery and evidence</button>',
    );
  }
  buttons.push(
    '<a href="./graph.html?entity=' +
      encodeURIComponent(id) +
      '">Open in graph</a>',
  );
  return '<div class="relation-nav">' + buttons.join("") + "</div>";
}

function relationsHtml(item) {
  const id = entityId(item);
  if (!id) return "";
  const rels = state.relations.filter(
    (r) => r.subject === id || r.object === id,
  );
  if (!rels.length)
    return section(
      "Sourced relationships",
      "<p>No relationships are recorded for this entity yet.</p>",
    );
  const byId = new Map(state.entities.map((e) => [e.id, e]));
  return section(
    "Sourced relationships",
    rels
      .map((r) => {
        const s = byId.get(r.subject),
          o = byId.get(r.object);
        return (
          '<div class="relation-item"><strong>' +
          esc(s?.title || r.subject) +
          " — " +
          esc(r.predicate) +
          " → " +
          esc(o?.title || r.object) +
          "</strong><p>" +
          esc(r.basis) +
          (r.notes ? " · " + esc(r.notes) : "") +
          "</p>" +
          (r.source_urls || []).map((u) => link(u)).join(" ") +
          '<div class="relation-nav">' +
          (s
            ? '<button type="button" data-entity-id="' +
              esc(s.id) +
              '">Open subject</button>'
            : "") +
          (o
            ? '<button type="button" data-entity-id="' +
              esc(o.id) +
              '">Open object</button>'
            : "") +
          "</div></div>"
        );
      })
      .join(""),
  );
}

function locatorHtml(locator) {
  if (!locator) return "<p>No pinpoint locator recorded.</p>";
  switch (locator.type) {
    case "TextQuoteSelector":
      return (
        "<blockquote>" +
        esc(locator.prefix) +
        "<mark>" +
        esc(locator.exact) +
        "</mark>" +
        esc(locator.suffix) +
        "</blockquote>"
      );
    case "TextPositionSelector":
      return (
        "<p>Text positions " +
        esc(locator.start) +
        " to " +
        esc(locator.end) +
        " (exclusive)</p>"
      );
    case "FragmentSelector":
    case "XPathSelector":
      return (
        "<p>" +
        esc(locator.type) +
        " <code>" +
        esc(locator.value) +
        "</code></p>"
      );
    default:
      return "<p>Unsupported locator type.</p>";
  }
}

function evidenceHtml(items) {
  if (!Array.isArray(items) || !items.length)
    return "<p>No evidence records are attached.</p>";
  return items
    .map((e) => {
      const archive = e.archive_url
        ? " · " + link(e.archive_url, "Archived checksums")
        : "";
      return (
        '<div class="evidence-item"><strong>' +
        esc(e.type) +
        " · " +
        esc(e.id) +
        "</strong>" +
        "<p>" +
        esc(e.supports) +
        "</p>" +
        locatorHtml(e.locator) +
        (e.source_date ? "<p>Source date " + esc(e.source_date) + "</p>" : "") +
        link(e.url, "Open source ↗") +
        archive +
        "</div>"
      );
    })
    .join("");
}

function repositoryHtml(r) {
  const l = r.license || {},
    parts = Array.isArray(l.components) ? l.components : [];
  const lic =
    '<div class="kv-grid"><div class="kv"><span>License status</span><strong>' +
    esc(l.status || "unknown") +
    '</strong></div><div class="kv"><span>Resource type</span><strong>' +
    esc(r.resource_type || "Not recorded") +
    "</strong></div></div>" +
    (l.note ? "<p>" + esc(l.note) + "</p>" : "") +
    parts
      .map(
        (p) =>
          '<div class="evidence-item"><strong>' +
          esc(p.scope) +
          " · " +
          esc(p.spdx) +
          "</strong>" +
          link(p.source_url, "License source ↗") +
          "</div>",
      )
      .join("");
  return (
    section(
      "Description",
      "<p>" + esc(r.description || "Not recorded.") + "</p>",
    ) +
    section("Research areas", list(r.areas)) +
    section("License", lic) +
    section(
      "Source links",
      (r.source_urls || []).map((u) => link(u)).join("<br>") ||
        "<p>Not recorded.</p>",
    ) +
    section(
      "Review notes",
      "<p>" + esc(r.review_notes || "Not recorded.") + "</p>",
    )
  );
}

async function checkedJsonSnapshot(raw, pin) {
  if (!globalThis.crypto?.subtle) throw new Error("Snapshot hash unavailable");
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw)))
    .map(v=>v.toString(16).padStart(2,"0")).join("");
  if (hash!==pin) throw new Error("Snapshot digest mismatch");
  return JSON.parse(new TextDecoder().decode(raw));
}

async function readCanonicalSnapshot(raw) {
  const snapshot = await checkedJsonSnapshot(raw,CANONICAL_EMPTY_SHA256);
  if (snapshot.schema_version !== "0.1" || !Array.isArray(snapshot.verification_records)
      || snapshot.verification_records.length !== 0)
    throw new Error("Only the reviewed empty canonical snapshot is supported");
  return snapshot.verification_records;
}

function canonicalHtml(discoveryId) {
  if (!state.canonicalAvailable || !Array.isArray(state.verification_records) || state.verification_records.length!==0)
    return section("Canonical verification registry", "<p>Canonical registry unavailable; no count inferred.</p>");
  const entity = state.entities.find(e => e.type === "claim" && e.discovery_id === discoveryId);
  if (!entity) return section("Canonical verification registry", "<p>No resolved claim identity; no per-claim count inferred.</p>");
  return section("Canonical verification registry", '<p><strong>0 canonical verification records for this claim</strong> · '+
    "0 in the verified empty local snapshot. Nonempty or changed snapshots are unsupported and shown as unavailable. "+
    "This records admission only; a zero count is not a failed scientific claim.</p>");
}

function fixedLocalLink(path, label) {
  return '<a href="' + esc(path) + '">' + esc(label) + '</a>';
}

function palmerAuxiliaryHtml(discoveryId) {
  const d=state.palmerAuxiliary;
  if (!d || d.discovery_id!==discoveryId)
    return section("Auxiliary arithmetic evidence","<p>Palmer auxiliary evidence snapshot unavailable; no result inferred.</p>");
  const data='<p>'+esc(d.citation)+' · '+link("https://doi.org/10.1371/journal.pone.0090081",d.doi)+
    ' · author-distributed CC0 raw field observations, pinned package revision <code>'+esc(d.source_commit)+'</code>.</p>'+
    '<p>'+esc(d.complete_rows)+'/'+esc(d.source_rows)+' complete observations; '+esc(d.excluded_rows)+' excluded for missing sex or mass.</p>'+
    '<p>'+fixedLocalLink("../data/palmer-penguins/penguins_raw.csv","Raw sample CSV")+' · SHA-256 <code>'+esc(d.source_sha256)+'</code></p>'+
    '<p>'+fixedLocalLink("../data/palmer-penguins/README.md","Source attribution and calculation method")+'</p>';
  const arithmetic='<p>Complete-case male minus female mean mass, calculated from integer sums and group sizes.</p>'+
    d.species.map(g=>'<div class="aux-case"><h4>'+esc(g.species)+'</h4><p>Male: '+esc(g.male.sum_g)+' g / '+esc(g.male.n)+
      ' observations; female: '+esc(g.female.sum_g)+' g / '+esc(g.female.n)+' observations.</p><p><strong>'+
      esc(g.male_minus_female_mean_g)+' g</strong> · '+esc(g.excluded_rows)+' excluded.</p></div>').join("")+
    '<p>'+fixedLocalLink("../data/palmer-penguins/result.json","Calculation JSON")+' · SHA-256 <code>'+esc(d.result_sha256)+'</code></p>';
  const labels={"adelie-accepted":"Adelie arithmetic check","chinstrap-accepted":"Chinstrap arithmetic check",
    "gentoo-accepted":"Gentoo arithmetic check","gentoo-synthetic-negative":"Synthetic Gentoo off-by-1/3538 g control"};
  const cases=d.cases.map(c=>{
    const negative=c.case==="gentoo-synthetic-negative", witness=c.counterexample;
    return '<div class="aux-case"><h4>'+esc(labels[c.case])+'</h4><p><strong>'+esc(c.status)+'</strong> · '+
      esc(c.counts.satisfying)+'/'+esc(c.counts.applicable)+' applicable assignments satisfied.</p>'+
      (negative?'<p>Deliberately false equality; not negative evidence against the observed sample contrast.</p>':'<p>Finite singleton arithmetic assertion, not a population test.</p>')+
      (witness?'<p>Counterexample: calculated difference '+esc(witness.conclusion_lhs.num)+'/'+esc(witness.conclusion_lhs.den)+' g.</p>':'')+
      '<p><code>'+esc(c.record_id)+'</code></p><p>'+
      fixedLocalLink("../experiments/rational-palmer/archive/"+c.case+"/record.json","Portable CVR")+' · '+
      fixedLocalLink("../experiments/rational-palmer/archive/"+c.case+"/report.json","Recorded report")+'</p></div>';
  }).join("");
  return section("Published Palmer sample data",data)+section("Library-derived sample arithmetic",arithmetic)+
    section("Auxiliary evidence · archived rational checks",
      '<p>Noncanonical evidence for observed sample mean arithmetic only. Not a population or causal conclusion, independent field replication, or scientific proof. This display does not rerun AXIOM.</p>'+
      cases+'<p>'+fixedLocalLink("../experiments/rational-palmer/archive/manifest.json","Archive manifest")+
      ' · SHA-256 <code>'+esc(d.descriptor.manifest_sha256)+'</code></p><p>'+
      fixedLocalLink("../experiments/rational-palmer/replay.json","Archived replay")+' · '+
      fixedLocalLink("../experiments/rational-palmer/README.md","Independent replay instructions")+'</p>');
}

function auxiliaryHtml(discoveryId) {
  if (discoveryId === "palmer-penguin-sample-body-mass") return palmerAuxiliaryHtml(discoveryId);
  if (discoveryId !== "noaa-marine-co2-decade-contrast") return "";
  const d=state.auxiliary;
  if (!d || d.discovery_id!==discoveryId)
    return section("Auxiliary arithmetic evidence", "<p>Auxiliary evidence snapshot unavailable; no result inferred.</p>");
  const sources=[
    ["../data/noaa-co2/co2_annmean_gl.csv","Annual source CSV",d.source_sha256["co2_annmean_gl.csv"]],
    ["../data/noaa-co2/co2_mm_gl.csv","Monthly source CSV",d.source_sha256["co2_mm_gl.csv"]]
  ];
  const data = '<p>' + esc(d.citation) + ' · ' + link("https://doi.org/10.15138/9N0H-ZH07",d.doi) +
    ' · ' + esc(d.license) + ' · source files created ' + esc(d.source_file_creation_date) + '</p>' +
    '<p>Published marine-surface annual and monthly means, not original measurements.</p>' +
    sources.map(([path,label,pin])=>'<p>'+fixedLocalLink(path,label)+' · SHA-256 <code>'+esc(pin)+'</code></p>').join("") +
    '<p>'+fixedLocalLink("../data/noaa-co2/README.md","Source attribution and method")+'</p>';
  const arithmetic = '<p>Equal weights over ten published annual means per decade.</p><div class="aux-grid">' +
    d.periods.map((period,i)=>'<div><span>'+esc(period)+'</span><strong>'+esc(d.annual.means_ppm[i])+' ppm</strong></div>').join("") +
    '<div><span>Later − earlier</span><strong>'+esc(d.annual.difference_ppm)+' ppm</strong></div></div>' +
    '<p>Separate monthly aggregation: '+esc(d.monthly_difference_ppm)+' ppm; not exact equality or NOAA aggregation proof.</p><p>'+
    fixedLocalLink("../data/noaa-co2/result.json","Calculation JSON")+' · SHA-256 <code>'+esc(d.result_sha256)+'</code></p>';
  const cases=d.cases.map(c=>{
    const negative=c.case==="negative";
    const witness=c.counterexample;
    return '<div class="aux-case"><h4>'+(negative?"Synthetic off-by-one control":"Derived arithmetic check")+
      '</h4><p><strong>'+esc(c.status)+'</strong> · '+esc(c.counts.satisfying)+'/'+esc(c.counts.applicable)+
      ' applicable assignments satisfied.</p>'+
      (negative?'<p>Deliberately false equality; not negative evidence against the original NOAA scientific claim.</p>':'<p>Fixed singleton finite assertion; not a general proof.</p>')+
      (witness?'<p>Counterexample: early '+esc(witness.assignment.early)+', later '+esc(witness.assignment.later)+
      '; calculated difference '+esc(witness.conclusion_lhs)+' millippm.</p>':'')+
      '<p><code>'+esc(c.record_id)+'</code></p>'+
      '<p>'+fixedLocalLink("../experiments/finite-noaa/archive/"+(negative?"negative":"accepted")+"/record.json","Portable CVR")+
      ' · '+fixedLocalLink("../experiments/finite-noaa/archive/"+(negative?"negative":"accepted")+"/report.json","Recorded report")+'</p></div>';
  }).join("");
  return section("Published NOAA data",data)+section("Library-derived arithmetic",arithmetic)+
    section("Auxiliary evidence · archived finite checks",
      '<p>Noncanonical evidence for derived arithmetic only. This display does not rerun raw measurements or AXIOM and cannot establish scientific truth.</p>'+
      cases+'<p>'+fixedLocalLink("../experiments/finite-noaa/archive/manifest.json","Archive manifest")+
      ' · SHA-256 <code>'+esc(d.descriptor.manifest_sha256)+'</code></p><p>'+
      fixedLocalLink("../experiments/finite-noaa/replay.json","Archived replay")+' · '+
      fixedLocalLink("../experiments/finite-noaa/README.md","Independent replay instructions")+'</p>');
}

function discoveryHtml(r) {
  const { details, ...assessment } = r.assessment;
  return (
    (assessment.author_claim === "comparison_target"
      ? section(
          "Equality test · " + details.comparison_status,
          "<p>Tested statement</p><p>" + esc(r.claim) + "</p>" +
            "<p>This result concerns the archived outputs only.</p>",
        )
      : section("Claim", "<p>" + esc(r.claim) + "</p>")) +
    section("Scope", "<p>" + esc(r.scope || "Not recorded.") + "</p>") +
    section("Claim comparison", '<p><a href="./claim-comparison.html?claim=' + encodeURIComponent(r.id) + '">Compare this claim with another ↗</a></p>') +
    canonicalHtml(r.id) +
    auxiliaryHtml(r.id) +
    (["noaa-marine-co2-decade-contrast","palmer-penguin-sample-body-mass"].includes(r.id)
      ? section("Archived workflow context",'<p>Separate archived numerical checks and routing controls; no new scientific dependency.</p><p><a href="./workflows.html">Inspect mixed workflow archive</a></p>') : "") +
    section("Research areas", list(r.areas)) +
    section("Evidence", evidenceHtml(r.evidence)) +
    section("Assessment dimensions", kv(assessment) + kv(details)) +
    section("Limitations", list(r.limitations)) +
    section(
      "Status history",
      (r.status_history || [])
        .map(
          (e) =>
            '<div class="evidence-item"><strong>' +
            esc(e.date) +
            " · " +
            esc(e.record_status) +
            "</strong><p>" +
            esc(e.note) +
            "</p></div>",
        )
        .join("") || "<p>Not recorded.</p>",
    )
  );
}

function entityHtml(r) {
  if (r.type === "claim" && r.discovery_id) {
    const discovery=state.discoveries.find(d=>d.id===r.discovery_id);
    if (discovery) return discoveryHtml(discovery);
  }
  let out = "";
  if (r.description)
    out += section("Description", "<p>" + esc(r.description) + "</p>");
  if (r.areas) out += section("Research areas", list(r.areas));
  if (r.publication_status || r.record_status)
    out += section(
      "Record metadata",
      kv({
        publication_status: r.publication_status || "not recorded",
        record_status: r.record_status || "not recorded",
      }),
    );
  if (r.canonical_url)
    out += section("Canonical source", link(r.canonical_url));
  if (r.license || r.external_ids || r.source_sha256 || r.sha256)
    out += section("Source provenance", kv({
      ...(r.license ? {license:r.license} : {}),
      ...(r.external_ids || {}),
      ...(r.source_sha256 || {}),
      ...(r.sha256 ? {sha256:r.sha256} : {}),
    }));
  return (
    out ||
    section(
      "Record",
      "<p>This entity is registered as a knowledge-graph node. More descriptive metadata has not yet been added.</p>",
    )
  );
}

function select(item, focus = false) {
  if (!item) return;
  state.selectedId = item.id;
  renderResults();
  const r = item.record,
    url = r.canonical_url,
    statusRecord = item.type === "claim" && r.discovery_id ?
      state.discoveries.find(d=>d.id===r.discovery_id) || r : r,
    status = [
      statusRecord.publication_status ? "Publication: " + statusRecord.publication_status : null,
      statusRecord.record_status ? "Record: " + statusRecord.record_status : null,
    ].filter(Boolean);
  let body =
    item.sourceKind === "repository-record"
      ? repositoryHtml(r)
      : item.sourceKind === "discovery"
        ? discoveryHtml(r)
        : entityHtml(r);
  $("#detail-content").className = "";
  $("#detail-content").innerHTML =
    '<div class="detail-head"><span class="type-tag">' +
    esc(item.type) +
    "</span><h2>" +
    esc(item.title) +
    '</h2><div class="detail-id">' +
    esc(item.id) +
    "</div>" +
    (url
      ? '<div class="detail-source">' +
        link(url, "Open canonical source ↗") +
        "</div>"
      : "") +
    (status.length
      ? '<div class="status-row">' +
        status
          .map((x) => '<span class="status-chip">' + esc(x) + "</span>")
          .join("") +
        "</div>"
      : "") +
    "</div>" +
    navigation(item) +
    body +
    relationsHtml(item);
  if (focus) {
    $("#detail-content").focus({ preventScroll: true });
    $("#detail-content").scrollIntoView({ block: "start" });
  }
}
async function load() {
  try {
    const pairs = await Promise.all(
      Object.entries(FILES).map(async ([name, url]) => {
        const res = await fetch(url);
        if (!res.ok)
          throw new Error(
            "Could not load " + url + " (HTTP " + res.status + ").",
          );
        return [name, await res.json()];
      }),
    );
    pairs.forEach(([name, data]) => (state[name] = data[name] || []));
    await Promise.all([
      fetch("../registry/verification-records.json").then(async res=>{
        if (!res.ok) throw new Error("Canonical registry unavailable");
        state.verification_records=await readCanonicalSnapshot(await res.arrayBuffer());
        state.canonicalAvailable=true;
      }).catch(()=>{state.verification_records=[];state.canonicalAvailable=false;}),
      fetch("./auxiliary-review.json").then(async res=>{
        if (!res.ok || !globalThis.crypto?.subtle) throw new Error("Auxiliary snapshot unavailable");
        state.auxiliary=await checkedJsonSnapshot(await res.arrayBuffer(),AUXILIARY_SHA256);
      }).catch(()=>{state.auxiliary=null;}),
      fetch("./palmer-auxiliary-review.json").then(async res=>{
        if (!res.ok || !globalThis.crypto?.subtle) throw new Error("Palmer auxiliary snapshot unavailable");
        state.palmerAuxiliary=await checkedJsonSnapshot(await res.arrayBuffer(),PALMER_AUXILIARY_SHA256);
      }).catch(()=>{state.palmerAuxiliary=null;}),
    ]);
    state.records = makeRecords();
    const requested = new URLSearchParams(location.search).get("record");
    if (requested && findRecord(requested)) select(findRecord(requested), true);
    else refreshResults();
  } catch (e) {
    $("#load-error").hidden = false;
    $("#load-error").textContent =
      e.message +
      " Start the safe local Explorer from the repository root with: python -B scripts/safe_explorer.py --port 8767";
    $("#results-list").innerHTML = "";
    $("#result-count").textContent = "Registry unavailable";
  }
}
function refreshResults() {
  const rows = matchingRows();
  if (rows.some((row) => row.item.id === state.selectedId))
    return renderResults();
  if (rows.length) return select(rows[0].item);
  state.selectedId = null;
  renderResults();
  $("#detail-content").textContent = "No matching record selected.";
}

function start() {
  $(".skip-link").addEventListener("click", e=>{e.preventDefault();$("#search-input").focus();});
  $("#search-input").addEventListener("input", (e) => {
    state.query = e.target.value;
    refreshResults();
  });
  $("#type-filter").addEventListener("change", (e) => {
    state.filter = e.target.value;
    refreshResults();
  });
  $("#clear-search").addEventListener("click", () => {
    $("#search-input").value = "";
    state.query = "";
    refreshResults();
    $("#search-input").focus();
  });
  $("#results-list").addEventListener("click", (e) => {
    const button = e.target.closest("[data-record-id]");
    if (button) select(findRecord(button.dataset.recordId), true);
  });
  $("#detail-content").addEventListener("click", (e) => {
    const button = e.target.closest("[data-entity-id]");
    if (!button) return;
    const target = findRecord(button.dataset.entityId);
    if (!target) return;
    if (!matchingRows().some((row) => row.item === target)) {
      state.query = $("#search-input").value = "";
      state.filter = $("#type-filter").value = "all";
    }
    select(target, true);
  });
  load();
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    state,
    makeRecords,
    matchingRows,
    entityId,
    findRecord,
    relationsHtml,
    navigation,
    locatorHtml,
    evidenceHtml,
    discoveryHtml,
    entityHtml,
    readCanonicalSnapshot,
  };
} else {
  start();
}
