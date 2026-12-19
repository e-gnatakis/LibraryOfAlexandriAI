"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const { findDirectedPath } = require("../web/graph-paths.js");

const entities = ["a", "b", "c", "d"].map(id => ({ id, title: id.toUpperCase() }));
const edge = (id, subject, object) => ({
  id, subject, object, predicate: "documents", basis: "test_basis",
  source_urls: ["https://example.org/" + id]
});

test("finds the shortest explicitly directed path and preserves its evidence", () => {
  const direct = edge("direct", "a", "d");
  const path = findDirectedPath(entities, [
    edge("ab", "a", "b"), edge("bc", "b", "c"), direct,
    edge("cd", "c", "d")
  ], "a", "d");

  assert.deepEqual(path.nodes.map(node => node.id), ["a", "d"]);
  assert.deepEqual(path.relations, [direct]);
  assert.equal(path.relations[0].basis, "test_basis");
});

test("does not traverse a recorded relation backwards", () => {
  const path = findDirectedPath(entities, [edge("ba", "b", "a")], "a", "b");
  assert.equal(path, null);
});

test("returns null when no directed path is recorded", () => {
  const path = findDirectedPath(entities, [edge("ab", "a", "b")], "a", "d");
  assert.equal(path, null);
});

test("returns a zero-edge path when both endpoints are the same", () => {
  const path = findDirectedPath(entities, [], "c", "c");
  assert.deepEqual(path.nodes.map(node => node.id), ["c"]);
  assert.deepEqual(path.relations, []);
});

test("rejects unknown endpoints", () => {
  assert.equal(findDirectedPath(entities, [], "missing", "a"), null);
});

test("ignores relations whose endpoints are absent from the entity registry", () => {
  const path = findDirectedPath(entities, [
    edge("dangling", "a", "missing"), edge("ab", "a", "b")
  ], "a", "b");
  assert.deepEqual(path.nodes.map(node => node.id), ["a", "b"]);
  assert.deepEqual(path.relations.map(relation => relation.id), ["ab"]);
});
