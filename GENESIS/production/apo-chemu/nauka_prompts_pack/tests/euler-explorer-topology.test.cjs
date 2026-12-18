const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const htmlPath = path.join(__dirname, '..', 'screens', 'euler-explorer.html');
const html = fs.readFileSync(htmlPath, 'utf8');
const match = html.match(/const shapes=(\{[\s\S]*?\n\});\nlet current=/);
assert.ok(match, 'embedded polyhedron dataset must be present');
const shapes = vm.runInNewContext('(' + match[1] + ')');

test('all displayed solids are closed polyhedra with Euler characteristic 2', () => {
  for (const [name, solid] of Object.entries(shapes)) {
    assert.equal(solid.vertices.length, solid.V, name + ': vertex count');
    assert.equal(solid.edges.length, solid.E, name + ': edge count');
    assert.equal(solid.faces.length, solid.F, name + ': face count');
    assert.equal(solid.V - solid.E + solid.F, 2, name + ': Euler characteristic');

    const edgeKey = (a, b) => [a, b].sort((x, y) => x - y).join(':');
    const edges = new Set(solid.edges.map(([a, b]) => {
      assert.ok(Number.isInteger(a) && Number.isInteger(b), name + ': integer edge indices');
      assert.ok(a >= 0 && b >= 0 && a < solid.V && b < solid.V && a !== b, name + ': valid edge endpoints');
      return edgeKey(a, b);
    }));
    assert.equal(edges.size, solid.E, name + ': no duplicate edges');

    const incidence = new Map([...edges].map(key => [key, 0]));
    for (const face of solid.faces) {
      assert.ok(face.length >= 3, name + ': face has at least three vertices');
      assert.equal(new Set(face).size, face.length, name + ': face has no repeated vertices');
      for (let i = 0; i < face.length; i++) {
        const a = face[i], b = face[(i + 1) % face.length];
        assert.ok(a >= 0 && b >= 0 && a < solid.V && b < solid.V, name + ': valid face vertex');
        const key = edgeKey(a, b);
        assert.ok(incidence.has(key), name + ': every face boundary is a declared edge');
        incidence.set(key, incidence.get(key) + 1);
      }
    }
    for (const [edge, count] of incidence) {
      assert.equal(count, 2, name + ': each edge belongs to exactly two faces (' + edge + ')');
    }
  }
});

test('screen keeps keyboard and assistive-technology affordances', () => {
  assert.match(html, /aria-label="Выбор многогранника"/);
  assert.match(html, /aria-live="polite"/);
  assert.match(html, /button:focus-visible/);
  assert.match(html, /prefers-reduced-motion:\s*reduce/);
  assert.doesNotMatch(html, /<script\s+src=/i, 'screen must remain self-contained');
});
