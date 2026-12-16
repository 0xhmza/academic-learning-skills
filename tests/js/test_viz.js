/* Tests for viz.js sizing, grid title layout, and flow auto-wrapping. Run: node tests/js/test_viz.js */
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const { load, ROOT } = require('./harness');

const ALS = load(['core.js', 'viz.js']).ALS;
const V = ALS.viz;

function viewBox(svg) {
  const m = svg.match(/viewBox="([^"]+)"/);
  assert.ok(m, 'SVG must have a viewBox');
  const parts = m[1].trim().split(/[\s,]+/).map(Number);
  assert.strictEqual(parts.length, 4, 'viewBox must have 4 numbers');
  return { x: parts[0], y: parts[1], w: parts[2], h: parts[3] };
}

// (a) 2x2 labelled grid: larger 56-unit cells, viewBox contains title and centres it
const jointSpec = {
  layout: 'grid',
  label: 'Joint distribution $P(X=x, Y=y)$',
  rowLabels: ['$X=0$', '$X=1$'],
  colLabels: ['$Y=0$', '$Y=1$'],
  heat: true,
  cells: [[0.4, 0.1], [0.1, 0.4]]
};
const joint = V.grid(jointSpec);
const jointVb = viewBox(joint.svg);
// Title plainLen is 30 -> textW = 228; with 16px padding on each side, viewBox width must be >= 260
assert.ok(jointVb.w >= 260, 'viewBox width (' + jointVb.w + ') must contain the grid title');
const cellRects = joint.svg.match(/<rect class="d-fill"[^>]+>/g) || [];
assert.strictEqual(cellRects.length, 4, '2x2 grid must draw 4 cell rects');
for (const r of cellRects) {
  assert.ok(r.indexOf('width="56"') > -1 && r.indexOf('height="56"') > -1, 'small single grid must use 56-unit cells: ' + r);
}
// Title foreignObject is centred horizontally in the viewBox
const titleFo = joint.svg.match(/<foreignObject x="([^"]+)"[^>]*width="([^"]+)"[^>]*>[^]*?Joint distribution/);
assert.ok(titleFo, 'grid title should render via foreignObject');
const titleCenter = parseFloat(titleFo[1]) + parseFloat(titleFo[2]) / 2;
assert.ok(Math.abs(titleCenter - jointVb.w / 2) < 0.2, 'grid title must be centred over viewBox: ' + titleCenter + ' vs ' + (jointVb.w / 2));
// Ids and auto steps are unchanged
assert.ok(joint.svg.indexOf('id="r1c1"') > -1 && joint.svg.indexOf('id="r2c2"') > -1);
assert.strictEqual(JSON.stringify(joint.auto), JSON.stringify([['row1'], ['row2']]));

// (b) 3-grid layout keeps 40-unit cells (and single 4x4 grid also keeps 40-unit cells)
const threeGrid = V.grid({
  grids: [
    { id: 'in', label: 'input', cells: [[1, 2, 0], [0, 1, 3], [2, 1, 0]] },
    { id: 'k', label: 'kernel', op: '∗', cells: [[1, 0], [0, 1]] },
    { id: 'out', label: 'output', op: '=', cells: [[2, 5], [1, 1]] }
  ]
});
const multiRects = threeGrid.svg.match(/<rect class="d-fill"[^>]+>/g) || [];
assert.strictEqual(multiRects.length, 17);
for (const r of multiRects) {
  assert.ok(r.indexOf('width="40"') > -1 && r.indexOf('height="40"') > -1, '3-grid layout must keep 40-unit cells: ' + r);
}
const fourByFour = V.grid({
  cells: [[1, 2, 3, 4], [5, 6, 7, 8], [9, 1, 2, 3], [4, 5, 6, 7]]
});
for (const r of (fourByFour.svg.match(/<rect class="d-fill"[^>]+>/g) || [])) {
  assert.ok(r.indexOf('height="40"') > -1, '4x4 grid must keep 40-unit cells: ' + r);
}

// (c) 10-node linear flow with labels wraps to <= 800 wide; 3-node flow is unchanged; manual `at` is not wrapped
const linNodes = [];
const linEdges = [];
for (let i = 1; i <= 10; i++) {
  linNodes.push('n' + i + ': Stage ' + i);
  if (i > 1) linEdges.push('n' + (i - 1) + '>n' + i + ': step ' + (i - 1));
}
const linFlow = V.flow({ nodes: linNodes, edges: linEdges });
const linVb = viewBox(linFlow.svg);
assert.ok(linVb.w <= 800, '10-node linear flow must wrap to <= 800 wide, got ' + linVb.w);
assert.ok(linVb.h > 150, '10-node wrapped flow must span multiple rows, got height ' + linVb.h);
assert.strictEqual(linFlow.auto.length, 10, 'wrapped flow keeps one auto step per node');
for (let i = 1; i < 10; i++) {
  const eid = 'n' + i + '&gt;n' + (i + 1);
  assert.ok(linFlow.svg.indexOf('id="' + eid + '"') > -1, 'wrapped flow keeps edge id ' + eid);
  assert.ok(linFlow.svg.indexOf('>step ' + i + '<') > -1, 'wrapped flow keeps edge label step ' + i);
}
// Balanced 3 rows [4, 3, 3] => wrap edges n4>n5 and n7>n8 are drawn as <path> elbows
assert.ok(/id="n4&gt;n5"><path /.test(linFlow.svg), 'n4>n5 should be drawn as a wrap path');
assert.ok(/id="n7&gt;n8"><path /.test(linFlow.svg), 'n7>n8 should be drawn as a wrap path');

// Manual `at` positions opt out of auto-wrapping
const manualNodes = [];
const manualEdges = [];
for (let i = 0; i < 6; i++) {
  manualNodes.push({ id: 'm' + i, label: 'Manual ' + i, at: [i, 0] });
  if (i > 0) manualEdges.push('m' + (i - 1) + '>m' + i + ': e' + i);
}
const manualVb = viewBox(V.flow({ nodes: manualNodes, edges: manualEdges }).svg);
assert.ok(manualVb.w > 800, 'manually positioned flow must not auto-wrap, got ' + manualVb.w);

// 3-node flow is unchanged from today
const threeFlow = V.flow({
  nodes: ['x: Input $x$', { id: 'h', label: 'Hidden $h$', sub: 'ReLU', style: 'accent' }, 'y: Output $\\hat y$'],
  edges: ['x>h: $W_1$', 'h>y: $W_2$']
});
const threeVb = viewBox(threeFlow.svg);
assert.strictEqual(threeVb.w, 488.8, '3-node flow width must stay 488.8');
assert.strictEqual(threeVb.h, 94, '3-node flow height must stay 94');
assert.ok(/id="x&gt;h"><line /.test(threeFlow.svg), '3-node flow keeps straight line edge x>h');
assert.ok(/id="h&gt;y"><line /.test(threeFlow.svg), '3-node flow keeps straight line edge h>y');

// (d) Every generated figure in examples/*/lesson*.json and shared/starters/lesson.json has natural width <= 805
const lessonFiles = [path.join(ROOT, 'shared', 'starters', 'lesson.json')];
for (const entry of fs.readdirSync(path.join(ROOT, 'examples'))) {
  const dir = path.join(ROOT, 'examples', entry);
  if (entry === 'showcase' || !fs.statSync(dir).isDirectory()) continue;
  for (const name of fs.readdirSync(dir)) {
    if (name.startsWith('lesson') && name.endsWith('.json')) {
      lessonFiles.push(path.join(dir, name));
    }
  }
}
let checked = 0;
for (const file of lessonFiles) {
  const data = JSON.parse(fs.readFileSync(file, 'utf8'));
  (data.slides || []).forEach((s, idx) => {
    if (!V.kinds.includes(s.layout)) return;
    const out = V[s.layout](s);
    const vb = viewBox(out.svg);
    const rel = path.relative(ROOT, file);
    assert.ok(vb.w <= 805, rel + ' slide ' + idx + ' (' + s.layout + ') is ' + vb.w + ' wide (max 805)');
    checked++;
  });
}
assert.ok(checked >= 8, 'expected at least 8 generated figures across starter and examples, checked ' + checked);

console.log('ok: viz sizing, grid titles, flow auto-wrap, and ' + checked + ' example/starter figures <= 805 wide');
