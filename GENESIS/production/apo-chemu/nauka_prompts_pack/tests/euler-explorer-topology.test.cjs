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

const edgeKey = (a, b) => [a, b].sort((x, y) => x - y).join(':');
const cross = (a, b, c) =>
  (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
const onSegment = (a, b, p) =>
  Math.min(a[0], b[0]) <= p[0] && p[0] <= Math.max(a[0], b[0]) &&
  Math.min(a[1], b[1]) <= p[1] && p[1] <= Math.max(a[1], b[1]);
function segmentsIntersect(a, b, c, d) {
  const abC = cross(a, b, c), abD = cross(a, b, d);
  const cdA = cross(c, d, a), cdB = cross(c, d, b);
  if (((abC > 0 && abD < 0) || (abC < 0 && abD > 0)) &&
      ((cdA > 0 && cdB < 0) || (cdA < 0 && cdB > 0))) return true;
  return (abC === 0 && onSegment(a, b, c)) ||
    (abD === 0 && onSegment(a, b, d)) ||
    (cdA === 0 && onSegment(c, d, a)) ||
    (cdB === 0 && onSegment(c, d, b));
}

test('all displayed solids are closed, connected polyhedra with Euler characteristic 2', () => {
  for (const [name, solid] of Object.entries(shapes)) {
    assert.equal(solid.vertices.length, solid.V, name + ': vertex count');
    assert.equal(solid.edges.length, solid.E, name + ': edge count');
    assert.equal(solid.faces.length, solid.F, name + ': face count');
    assert.equal(solid.V - solid.E + solid.F, 2, name + ': Euler characteristic');
    assert.ok(solid.vertices.every(p => Array.isArray(p) && p.length === 2 &&
      p.every(Number.isFinite)), name + ': finite 2D vertex coordinates');

    const edges = new Set();
    const adjacency = Array.from({ length: solid.V }, () => []);
    for (const [a, b] of solid.edges) {
      assert.ok(Number.isInteger(a) && Number.isInteger(b), name + ': integer edge indices');
      assert.ok(a >= 0 && b >= 0 && a < solid.V && b < solid.V && a !== b,
        name + ': valid edge endpoints');
      assert.notDeepEqual(solid.vertices[a], solid.vertices[b],
        name + ': projected edge must not collapse to a point');
      const key = edgeKey(a, b);
      assert.ok(!edges.has(key), name + ': no duplicate edges');
      edges.add(key);
      adjacency[a].push(b);
      adjacency[b].push(a);
    }

    const reached = new Set([0]);
    const queue = [0];
    while (queue.length) {
      for (const next of adjacency[queue.shift()]) {
        if (!reached.has(next)) { reached.add(next); queue.push(next); }
      }
    }
    assert.equal(reached.size, solid.V, name + ': edge graph is connected');

    const faceKeys = new Set();
    const incidence = new Map([...edges].map(key => [key, 0]));
    for (const face of solid.faces) {
      assert.ok(Array.isArray(face) && face.length >= 3, name + ': face has at least three vertices');
      for (const index of face) {
        assert.ok(Number.isInteger(index) && index >= 0 && index < solid.V,
          name + ': face vertex index is valid before coordinate access');
      }
      assert.equal(new Set(face).size, face.length, name + ': face has no repeated vertices');
      const faceKey = [...face].sort((a, b) => a - b).join(':');
      assert.ok(!faceKeys.has(faceKey), name + ': no duplicate faces');
      faceKeys.add(faceKey);

      const points = face.map(index => solid.vertices[index]);
      let twiceArea = 0;
      for (let i = 0; i < points.length; i++) {
        const [x1, y1] = points[i];
        const [x2, y2] = points[(i + 1) % points.length];
        twiceArea += x1 * y2 - x2 * y1;
        const key = edgeKey(face[i], face[(i + 1) % face.length]);
        assert.ok(incidence.has(key), name + ': every face boundary is a declared edge');
        incidence.set(key, incidence.get(key) + 1);
      }
      assert.notEqual(twiceArea, 0, name + ': projected face has non-zero area');

      for (let i = 0; i < points.length; i++) {
        const a = points[i], b = points[(i + 1) % points.length];
        for (let j = i + 1; j < points.length; j++) {
          if (j === i || j === (i + 1) % points.length ||
              (j + 1) % points.length === i) continue;
          assert.equal(segmentsIntersect(a, b, points[j], points[(j + 1) % points.length]),
            false, name + ': face boundary is not self-intersecting');
        }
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
  assert.match(html, /role="progressbar"/, "counting progress must be announced to assistive technology");
  assert.match(html, /setAttribute\("aria-valuenow",String\(progress\)\)/, "progress value must stay synchronized");
  assert.match(html, /button:focus-visible/);
  assert.match(html, /prefers-reduced-motion:\s*reduce/);
  assert.match(html, /Плоская схема проекции/);
  assert.match(html, /не интерактивная 3D-модель/);
  assert.doesNotMatch(html, /<script\s+src=/i, 'screen must remain self-contained');
});


test('screen interactions update counts, equation, shape and reset state', () => {
  const elements = new Map();
  const makeElement = id => ({
    id, textContent: '', innerHTML: '', style: {}, attributes: {},
    listeners: {}, hidden: false, dataset: {},
    parentElement: { attributes: {}, setAttribute(k, v) { this.attributes[k] = v; } },
    setAttribute(k, v) { this.attributes[k] = v; },
    getAttribute(k) { return this.attributes[k] ?? null; },
    addEventListener(k, fn) { this.listeners[k] = fn; },
    click() { this.listeners.click?.(); }
  });
  const ids = ['vertices','edges','faces','solid','vCount','eCount','fCount',
    'vEq','eEq','fEq','answer','progress','message','faceToggle','reset',
    'rule','showRule'];
  ids.forEach(id => elements.set(id, makeElement(id)));
  elements.get('faceToggle').attributes['aria-pressed'] = 'true';
  const shapeButtons = ['cube','tetra','prism','octa'].map(shape => {
    const el = makeElement('shape-' + shape); el.dataset.shape = shape;
    el.attributes['aria-pressed'] = String(shape === 'cube'); return el;
  });
  const countButtons = ['V','E','F'].map(key => {
    const el = makeElement('count-' + key); el.dataset.count = key; return el;
  });
  const document = {
    getElementById(id) { return elements.get(id); },
    querySelectorAll(selector) {
      if (selector === '[data-shape]') return shapeButtons;
      if (selector === '[data-count]') return countButtons;
      return [];
    }
  };
  const script = html.match(/<script>([\s\S]*?)<\/script>/i);
  assert.ok(script, 'inline interaction script exists');
  vm.runInNewContext(script[1], { document });
  assert.equal(elements.get('vCount').textContent, '0 / 8');
  countButtons[0].click(); countButtons[1].click(); countButtons[2].click();
  assert.equal(elements.get('vCount').textContent, '1 / 8');
  assert.equal(elements.get('eCount').textContent, '1 / 12');
  assert.equal(elements.get('fCount').textContent, '1 / 6');
  for (let i = 1; i < 8; i++) countButtons[0].click();
  for (let i = 1; i < 12; i++) countButtons[1].click();
  for (let i = 1; i < 6; i++) countButtons[2].click();
  assert.equal(elements.get('answer').textContent, '2');
  shapeButtons[1].click();
  assert.equal(elements.get('vCount').textContent, '0 / 4');
  assert.equal(elements.get('answer').textContent, '?');
  countButtons[0].click(); countButtons[1].click(); countButtons[2].click();
  assert.equal(elements.get('message').textContent.includes('из 14'), true);
  elements.get('reset').click();
  assert.equal(elements.get('vCount').textContent, '0 / 4');
  elements.get('faceToggle').click();
  assert.equal(elements.get('faceToggle').getAttribute('aria-pressed'), 'false');
  assert.equal(elements.get('faces').style.opacity, '0');
});
