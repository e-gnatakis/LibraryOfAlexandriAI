(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.LibraryGraphPaths = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  // Finds one shortest path using only explicitly recorded subject -> object edges.
  // Relation order in the registry provides deterministic tie-breaking.
  function findDirectedPath(entities, relations, startId, endId) {
    const byId = new Map(entities.map(entity => [entity.id, entity]));
    if (!byId.has(startId) || !byId.has(endId)) return null;
    if (startId === endId) return { nodes: [byId.get(startId)], relations: [] };

    const outgoing = new Map();
    for (const relation of relations) {
      if (!byId.has(relation.subject) || !byId.has(relation.object)) continue;
      if (!outgoing.has(relation.subject)) outgoing.set(relation.subject, []);
      outgoing.get(relation.subject).push(relation);
    }

    const queue = [startId];
    const visited = new Set([startId]);
    const previous = new Map();

    for (let cursor = 0; cursor < queue.length; cursor += 1) {
      const current = queue[cursor];
      for (const relation of outgoing.get(current) || []) {
        const next = relation.object;
        if (visited.has(next)) continue;
        visited.add(next);
        previous.set(next, { from: current, relation });
        if (next === endId) {
          const pathNodes = [endId];
          const pathRelations = [];
          let step = endId;
          while (step !== startId) {
            const entry = previous.get(step);
            if (!entry) return null;
            pathRelations.push(entry.relation);
            step = entry.from;
            pathNodes.push(step);
          }
          pathNodes.reverse();
          pathRelations.reverse();
          return {
            nodes: pathNodes.map(id => byId.get(id)),
            relations: pathRelations
          };
        }
        queue.push(next);
      }
    }
    return null;
  }

  return { findDirectedPath };
});
