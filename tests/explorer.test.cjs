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
