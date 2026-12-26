const { test } = require("node:test");
const assert = require("node:assert/strict");
const app = require("../web/app.js");
const {
  state,
  findRecord,
  entityId,
  matchingRows,
  relationsHtml,
  navigation,
  locatorHtml,
} = app;
for (const name of ["repositories", "entities", "relations", "discoveries"]) {
  state[name] = require("../registry/" + name + ".json")[name];
}
state.records = app.makeRecords();

test("each repository appears once and either ID opens the same record", () => {
  const repos = state.records.filter((item) => item.type === "repository");
  assert.equal(repos.length, state.repositories.length);
  for (const repo of repos) {
    assert.equal(findRecord(repo.node.id), repo);
    state.query = repo.node.id;
    assert.equal(matchingRows()[0].item, repo);
  }
  state.query = "";
});

test("discovery links follow explicit claim keys and actual sourced edges", () => {
  for (const d of state.discoveries) {
    const claim = state.entities.find(
      (e) => e.type === "claim" && e.discovery_id === d.id,
    );
    const item = findRecord(d.id);
    assert.equal(entityId(item), claim.id);
    assert.ok(navigation(item).includes(claim.id));
    assert.ok(navigation(findRecord(claim.id)).includes(d.id));
    const edges = state.relations.filter((r) =>
      [r.subject, r.object].includes(claim.id),
    );
    const html = relationsHtml(item);
    assert.equal(
      (html.match(/class="relation-item"/g) || []).length,
      edges.length,
    );
    for (const edge of edges) {
      assert.ok(html.includes(edge.predicate));
      assert.ok(findRecord(edge.subject) && findRecord(edge.object));
    }
    const quotes = d.evidence.filter(
      (e) => e.locator?.type === "TextQuoteSelector",
    );
    assert.equal(
      (app.discoveryHtml(d).match(/<mark>/g) || []).length,
      quotes.length,
    );
  }
});

test("full result count survives catalogues larger than 80", () => {
  const original = state.records;
  try {
    state.records = [...original, ...original, ...original];
    assert.ok(state.records.length > 80);
    assert.equal(matchingRows().length, state.records.length);
  } finally {
    state.records = original;
  }
});

test("pinpoints display escaped text and distinguish missing evidence", () => {
  assert.match(locatorHtml(), /No pinpoint/);
  assert.match(
    locatorHtml({
      type: "TextQuoteSelector",
      prefix: "<",
      exact: "&",
      suffix: ">",
    }),
    /&lt;<mark>&amp;<\/mark>&gt;/,
  );
  assert.match(
    locatorHtml({ type: "TextPositionSelector", start: 1, end: 3 }),
    /1 to 3/,
  );
  for (const type of ["FragmentSelector", "XPathSelector"]) {
    assert.match(locatorHtml({ type, value: "<img>" }), /&lt;img&gt;/);
  }
  assert.doesNotMatch(
    app.evidenceHtml([{ url: "javascript:alert(1)" }]),
    /href=/,
  );
});

test("NOAA auxiliary arithmetic panel distinguishes data, archived outcomes and canonical status", () => {
  state.auxiliary = require("../web/auxiliary-review.json");
  state.verification_records = [];
  state.canonicalAvailable = true;
  const d = state.discoveries.find(x => x.id === "noaa-marine-co2-decade-contrast");
  const html = app.discoveryHtml(d);
  assert.match(html, /Published NOAA data/);
  assert.match(html, /53\.878 ppm/);
  assert.match(html, /ACCEPTED.*1\/1 applicable/s);
  assert.match(html, /REJECTED.*0\/1 applicable/s);
  assert.match(html, /Synthetic off-by-one control/);
  assert.match(html, /0 canonical verification records for this claim/);
  assert.match(html, /does not rerun raw measurements or AXIOM/);
  assert.match(html, /10\.15138\/9N0H-ZH07/);
  assert.match(html, /53b0a543c56719575a3f7ee018e7a7c11e52181da1c20db69ec83d83efab2033/);
  assert.match(app.entityHtml(state.entities.find(x=>x.id==="dataset-noaa-global-co2")), /CC0-1.0/);
  assert.match(app.entityHtml(state.entities.find(x=>x.id==="artifact-noaa-global-co2-pinned")), /7b40c6d4/);
  assert.doesNotMatch(app.discoveryHtml(state.discoveries[0]), /Synthetic off-by-one control/);
  state.auxiliary=null;
  state.canonicalAvailable=false;
  assert.match(app.discoveryHtml(d), /Auxiliary evidence snapshot unavailable/);
  assert.match(app.discoveryHtml(d), /Canonical registry unavailable/);
});

test("canonical explorer accepts only exact reviewed empty bytes, rejects repinned-looking partial records", async () => {
  const fs = require("node:fs");
  const raw = fs.readFileSync(require("node:path").join(__dirname, "../registry/verification-records.json"));
  const fake = Buffer.from(JSON.stringify({schema_version:"0.1",last_updated:"2026-12-19",
    verification_records:[{claim:{reference:{kind:"library_entity",value:"claim-noaa-marine-co2-decade-contrast"}}}]}));
  state.canonicalAvailable=true;
  state.verification_records=JSON.parse(fake).verification_records;
  const d=state.discoveries.find(x=>x.id==="noaa-marine-co2-decade-contrast");
  assert.match(app.discoveryHtml(d), /Canonical registry unavailable/);
  assert.doesNotMatch(app.discoveryHtml(d), /1 canonical verification records/);
  assert.deepEqual(await app.readCanonicalSnapshot(raw), []);
  await assert.rejects(app.readCanonicalSnapshot(fake));
  await assert.rejects(app.readCanonicalSnapshot(Buffer.concat([raw,Buffer.from("\n")])));
  state.canonicalAvailable=false;
  state.verification_records=[];
});

test("Palmer auxiliary panel separates exact observed means, three checks, synthetic control and unavailable state", () => {
  state.palmerAuxiliary=require("../web/palmer-auxiliary-review.json");
  state.verification_records=[];state.canonicalAvailable=true;
  const d=state.discoveries.find(x=>x.id==="palmer-penguin-sample-body-mass");
  const html=app.discoveryHtml(d);
  assert.match(html,/333\/344 complete observations; 11 excluded/);
  assert.match(html,/49250\/73 g/);
  assert.match(html,/7000\/17 g/);
  assert.match(html,/2848425\/3538 g/);
  assert.equal((html.match(/<strong>ACCEPTED<\/strong>/g)||[]).length,3);
  assert.equal((html.match(/<strong>REJECTED<\/strong>/g)||[]).length,1);
  assert.match(html,/Synthetic Gentoo off-by-1\/3538 g control/);
  assert.match(html,/0 canonical verification records for this claim/);
  assert.match(html,/Not a population or causal conclusion/);
  assert.match(html,/39068b7c1102c417e7974b079d4a0eea615d7ed3b923f53cdb9e447ff4fb2f9e/);
  assert.doesNotMatch(app.discoveryHtml(state.discoveries[0]),/Synthetic Gentoo/);
  state.palmerAuxiliary=null;
  assert.match(app.discoveryHtml(d),/Palmer auxiliary evidence snapshot unavailable/);
  assert.doesNotMatch(app.discoveryHtml(d),/Synthetic Gentoo/);
  state.canonicalAvailable=false;
});
