"use strict";
const PIN = "b93647c267ee3daee0cfc5649a0a7607e3d11e7886d8fd1f308d24b42f3f2168";
const $ = id => document.getElementById(id);
let snapshot = null;
const el = (tag, text, parent) => {
  const x = document.createElement(tag);
  if (text !== null) x.textContent = text;
  if (parent) parent.append(x);
  return x;
};
function source(parent, url, label) {
  try {
    const u = new URL(url);
    if (u.protocol !== "https:" || u.username || u.password) return;
    const a = el("a", label + " ↗", el("p", null, parent));
    a.href = u.href; a.target = "_blank"; a.rel = "noopener noreferrer";
  } catch { /* No invalid links rendered. */ }
}
function section(parent, title, status) {
  const box = el("article", null, parent); box.className = "detail-section";
  el("h3", title, box); el("p", status, box);
  return box;
}
function paper(row) {
  const first = row.observations[0];
  const box = section($("papers"), first.title, row.status + " · Calculation: " + row.calculation_status);
  el("p", row.identity, box);
  for (const o of row.observations) {
    el("p", o.authors.join(", "), box);
    if (o.title !== first.title) el("p", o.title, box);
    if (o.source) {
      el("p", "Observed UTC: " + o.source.observed_utc, box);
      for (const date of o.date_events) el("p", date.event + ": " + date.value, box);
      source(box, o.source.url, "Metadata source");
      if (o.rights?.declaration) el("p", "Declared rights: " + o.rights.declaration, box);
    } else {
      el("p", "Observed date (UTC): " + o.observed_utc_date, box);
      if (o.submitted_utc) el("p", "Version submitted: " + o.submitted_utc, box);
      if (o.dates) el("p", "Original issue: " + o.dates.original_issue_year + "; online publication: " + o.dates.online_publication_date, box);
      source(box, o.url, "Version metadata");
      for (const s of o.sources || []) source(box, s.url, s.role);
      if (o.article_license) el("p", "Declared rights: " + o.article_license, box);
    }
  }
  el("p", "Peer review and source authentication not established here.", box);
}
function claim(row) {
  const c = row.candidate, box = section($("claims"), c.title, row.review_status + " · Calculation: " + row.calculation_status);
  el("p", c.id, box); el("p", c.claim, box); el("p", "Scope: " + c.scope, box);
  el("h4", "Bibliographic context (navigation only)", box);
  if (!row.bibliographic_context.length) el("p", "No confirmed exact bibliographic identity recorded.", box);
  for (const l of row.bibliographic_context) el("p", l.identity + " — " + l.scope, box);
  el("h4", "Archived reports (not replayed by view)", box);
  for (const r of row.reports) {
    el("p", r.status + ": " + r.recorded_scope, box);
    el("code", r.sha256, box); source(box, r.source_url, r.evidence_id);
  }
  if (c.provenance) el("p", "Recorded provenance: " + c.provenance, box);
  el("h4", "Recorded limitations", box);
  const ul = el("ul", null, box);
  for (const lim of c.limitations) el("li", lim, ul);
  el("h4", "Declared source evidence", box);
  for (const e of c.evidence) {
    source(box, e.url, e.id); el("p", e.supports, box);
  }
}
function render() {
  if (!snapshot) return;
  const query = $("candidate-search").value.toLowerCase();
  const match = row => JSON.stringify(row).toLowerCase().includes(query);
  const papers = snapshot.bibliography.filter(match), ids = new Set(papers.map(p => p.identity));
  const claims = snapshot.claims.filter(c => match(c) || c.bibliographic_context.some(l => ids.has(l.identity)));
  $("papers").replaceChildren(); $("claims").replaceChildren();
  papers.forEach(paper); claims.forEach(claim);
  if (!papers.length) el("p", "No matching bibliographic observations.", $("papers"));
  if (!claims.length) el("p", "No matching claim candidates.", $("claims"));
  $("count").textContent = papers.length + " bibliographic identities; " + claims.length + " claim candidates";
}
async function load() {
  try {
    const response = await fetch("./research-candidates.json", {cache:"no-store"});
    if (!response.ok) throw Error("snapshot unavailable");
    const bytes = await response.arrayBuffer();
    const hash = [...new Uint8Array(await crypto.subtle.digest("SHA-256", bytes))].map(x => x.toString(16).padStart(2,"0")).join("");
    if (hash !== PIN) throw Error("snapshot pin differs");
    const doc = JSON.parse(new TextDecoder().decode(bytes));
    if (doc.format !== "LIBRARY-RESEARCH-CANDIDATE-CATALOG/0.1" || doc.query !== "" ||
        doc.canonical_promotion_authorized !== false || doc.report_replay_performed !== false) throw Error("scope mismatch");
    snapshot = doc; render();
  } catch {
    snapshot = null; $("papers").replaceChildren(); $("claims").replaceChildren();
    $("count").textContent = "Catalog unavailable";
    $("error").hidden = false; $("error").textContent = "Pinned catalog could not be verified. No candidate records displayed.";
  }
}
$("candidate-search").addEventListener("input", render);
$("clear").addEventListener("click", () => { $("candidate-search").value = ""; render(); $("candidate-search").focus(); });
load();
