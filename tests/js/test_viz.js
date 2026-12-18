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

// 3-node flow: width unchanged; a node with a sub-label is 60 tall (sub-labels are 14px, no longer 12px)
const threeFlow = V.flow({
  nodes: ['x: Input $x$', { id: 'h', label: 'Hidden $h$', sub: 'ReLU', style: 'accent' }, 'y: Output $\\hat y$'],
  edges: ['x>h: $W_1$', 'h>y: $W_2$']
});
const threeVb = viewBox(threeFlow.svg);
assert.strictEqual(threeVb.w, 488.8, '3-node flow width must stay 488.8');
assert.strictEqual(threeVb.h, 96, '3-node flow height must be 96');
assert.ok(/id="x&gt;h"><line /.test(threeFlow.svg), '3-node flow keeps straight line edge x>h');
assert.ok(/id="h&gt;y"><line /.test(threeFlow.svg), '3-node flow keeps straight line edge h>y');

// (d) Every generated figure in examples/*/lesson*.json and shared/starters/lesson.json has natural width <= 805
// (e) plot areas: drawn under the curves, one step each after the curves, named in the text alternative
const areaSpec = {
  layout: 'plot', x: [0, 3], y: [0, 9],
  curves: [{ id: 'f', fn: 'x^2', label: '$x^2$' }, { id: 'g', fn: 'x+1', label: 'line' }],
  areas: [{ curve: 'f', from: 0, to: 2, label: 'integral' }, { curve: 'g', base: 'f', from: 0, to: 1, tone: 'accent2' }]
};
const areaPlot = V.plot(areaSpec);
assert.strictEqual((areaPlot.svg.match(/class="d-area d-area-accent"/g) || []).length, 1, 'first area takes the accent tone');
assert.strictEqual((areaPlot.svg.match(/class="d-area d-area-accent2"/g) || []).length, 1, 'tone is honoured');
assert.ok(areaPlot.svg.indexOf('id="a1"') > -1 && areaPlot.svg.indexOf('id="a2"') > -1, 'areas get ids a1, a2');
assert.ok(areaPlot.svg.indexOf('id="a1"') < areaPlot.svg.indexOf('id="f"'), 'areas are painted before (under) the curves');
const autoIds = areaPlot.auto.map(function (st) { return st.join(','); });
assert.ok(autoIds.indexOf('a1') > autoIds.indexOf('f') && autoIds.indexOf('a2') === autoIds.indexOf('a1') + 1, 'each area is its own step after the curves: ' + autoIds.join(' | '));
const areaDesc = V.describe(areaSpec);
assert.ok(/Shaded areas: integral, under x\^2|Shaded areas: integral, under/.test(areaDesc) && /between line and x\^2|between line and/.test(areaDesc), 'text alternative names the areas: ' + areaDesc);

// (e2) area labels: inside a big region, above a thin tail with a leader, never on the axis or the tick labels
const tail = V.plot({ layout: 'plot', x: [-3, 3], y: [0, 0.45], curves: [{ fn: 'exp(-x^2/2)/sqrt(2*pi)', label: 'density' }],
  areas: [{ from: 1.96, to: 3, label: 'upper tail 2.5%' }, { from: -1, to: 1, label: 'middle 68%' }] });
function areaLabelAt(svg, id) {
  const g = svg.match(new RegExp('<g id="' + id + '"[^]*?</g></g>'))[0];
  const t = g.match(/<text[^>]*x="([^"]+)" y="([^"]+)"/);
  return { x: +t[1], y: +t[2], leader: /class="d-muted"/.test(g) };
}
const axisY = +tail.svg.match(/<line class="d-line ls-draw-linear"[^>]*y1="([^"]+)"/)[1];
const tl = areaLabelAt(tail.svg, 'a1'), ml = areaLabelAt(tail.svg, 'a2');
assert.ok(tl.leader, 'a label that does not fit its thin region gets a leader');
assert.ok(tl.y < axisY - 40, 'thin-tail label sits well above the axis and its tick labels: ' + tl.y + ' vs axis ' + axisY);
assert.ok(!ml.leader && ml.y < axisY - 20, 'a label that fits stays inside its region, off the axis');
const yTicks = [...tail.svg.matchAll(/<text class="d-text-muted d-tick d-num" x="([^"]+)" y="([^"]+)" text-anchor="end"/g)].map(function (m) { return { x: +m[1], y: +m[2] }; });
assert.ok(yTicks.length >= 3, 'found the y tick labels');
yTicks.forEach(function (t) {
  const w = 'middle 68%'.length * 7.6;
  assert.ok(!(Math.abs(t.y - ml.y) < 16 && ml.x - w / 2 < t.x + 2), 'area label clear of tick label at y=' + t.y);
});

// (f) flow: "at" rows honoured even for a node alone in its column; a labelled edge inside a column gets room
const tri = V.flow({ layout: 'flow', nodes: [{ id: 'c', label: 'Closed', at: [0, 0.5] }, { id: 'o', label: 'Open', at: [1, 0] }, { id: 'i', label: 'Inactivated', at: [1, 1] }], edges: ['c>o: depolarise', 'o>i: ~1 ms', 'i>c: repolarise'] });
function boxY(svg, id) { const m = svg.match(new RegExp('id="' + id + '"[^]*?<rect[^>]*?y="([^"]+)"[^>]*?height="([^"]+)"')); assert.ok(m, 'node ' + id + ' drawn'); return [parseFloat(m[1]), parseFloat(m[1]) + parseFloat(m[2])]; }
const yc = boxY(tri.svg, 'c'), yo = boxY(tri.svg, 'o'), yi = boxY(tri.svg, 'i');
assert.ok(yo[0] < yc[0] && yc[0] < yi[0], 'rows 0, 0.5 and 1 keep their order: ' + [yo, yc, yi]);
assert.ok(yi[0] - yo[1] >= 40, 'a labelled edge between rows leaves a label height: gap ' + (yi[0] - yo[1]));

// (g) flow shape "cycle": nodes on a circle, so the first node is centred on top
const cyc = V.flow({ layout: 'flow', shape: 'cycle', nodes: ['a: One', 'b: Two', 'c: Three', 'd: Four'], edges: ['a>b', 'b>c', 'c>d', 'd>a'] });
const cvb = viewBox(cyc.svg);
const ya = boxY(cyc.svg, 'a'), yc2 = boxY(cyc.svg, 'c'), yb = boxY(cyc.svg, 'b');
assert.ok(ya[0] < yb[0] && yb[0] < yc2[0], 'cycle runs clockwise from the top');
assert.ok(cvb.w <= 805, 'cycle fits the figure width');

// (g2) labelled cycles never wrap into rows (the wrap test used to run first), and their edge labels stay apart
function edgeLabels(svg) {
  const out = [], re = /<g id="([^"]*?&gt;[^"]*?)">[^]*?<text[^>]*?x="([^"]+)" y="([^"]+)"[^>]*>([^<]+)<\/text>/g;
  let m;
  while ((m = re.exec(svg))) out.push({ id: m[1], x: +m[2], y: +m[3], w: m[4].length * 7.5, text: m[4] });
  return out;
}
[
  { shape: 'cycle', nodes: ['g: Blood glucose', 'b: β-cells', 'i: Insulin', { id: 't', label: 'Glucose uptake', sub: 'liver, muscle', style: 'accent' }],
    edges: ['g>b: rise detected', 'b>i: secrete', 'i>t: stimulates', 't>g: lowers'] },
  { shape: 'cycle', nodes: ['a: Prophase', 'b: Metaphase', 'c: Anaphase', 'd: Telophase', 'e: Cytokinesis'],
    edges: ['a>b: chromosomes align', 'b>c: sisters part', 'c>d: poles reached', 'd>e: membrane pinches', 'e>a: next division'] }
].forEach(function (spec) {
  const out = V.flow(Object.assign({ layout: 'flow' }, spec));
  const vb = viewBox(out.svg), n = spec.nodes.length;
  assert.ok(vb.w <= 805, n + '-node cycle fits the figure width: ' + vb.w);
  const ys = spec.nodes.map(function (x) { return boxY(out.svg, typeof x === 'string' ? x.split(':')[0] : x.id)[0]; });
  assert.ok(ys[0] < Math.min.apply(null, ys.slice(1)), n + '-node cycle starts at the top, not wrapped into rows: ' + ys);
  const labs = edgeLabels(out.svg);
  assert.strictEqual(labs.length, n, n + '-node cycle draws every edge label');
  for (let a = 0; a < labs.length; a++) for (let b = a + 1; b < labs.length; b++) {
    const A = labs[a], B = labs[b];
    const sep = Math.abs(A.x - B.x) > (A.w + B.w) / 2 || Math.abs(A.y - B.y) > 16;
    assert.ok(sep, n + '-node cycle: labels "' + A.text + '" and "' + B.text + '" overlap');
  }
});

// (h) flow back edge over two boxes is routed below the row, and the viewBox grows to hold its label
const loop = V.flow({ layout: 'flow', nodes: ['s: Start', 'g: Slope', 'u: Update', 't: Stop?'], edges: ['s>g', 'g>u', 'u>t', 't>g: no'] });
const lvb = viewBox(loop.svg);
const backPath = loop.svg.match(/id="t&gt;g"><path[^>]*?\sd="([^"]+)"/);
assert.ok(backPath, 'back edge drawn');
const ys = backPath[1].match(/-?\d+(\.\d+)?/g).map(Number).filter(function (_, k) { return k % 2 === 1; });
const rowBottom = boxY(loop.svg, 'g')[1];
assert.ok(Math.max.apply(null, ys) > rowBottom + 10, 'back edge passes below the row of boxes');
assert.ok(lvb.y + lvb.h >= Math.max.apply(null, ys) + 14, 'viewBox holds the routed edge and its label');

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

// (h) no edge passes through a box that is not one of its ends (a back edge once ran through "K⁺ efflux")
function edgeCrossings(svg) {
  const boxes = {}, bad = [];
  svg.replace(/<g id="([^">]+)" class="ls-node-in"><(rect|circle) [^>]*?(?:x="([-\d.]+)" y="([-\d.]+)" width="([-\d.]+)" height="([-\d.]+)"|cx="([-\d.]+)" cy="([-\d.]+)" r="([-\d.]+)")/g,
    (m, id, tag, x, y, w, h, cx, cy, r) => {
      boxes[id] = tag === 'rect' ? { x0: +x, y0: +y, x1: +x + +w, y1: +y + +h } : { x0: cx - r, y0: cy - r, x1: +cx + +r, y1: +cy + +r };
    });
  svg.replace(/<g id="([^"]+)&gt;([^"]+)">(.*?)<\/g>/g, (m, from, to, body) => {
    const pts = [];
    const ln = body.match(/<line [^>]*x1="([-\d.]+)" y1="([-\d.]+)" x2="([-\d.]+)" y2="([-\d.]+)"/);
    if (ln) for (let k = 0; k <= 40; k++) { const t = k / 40; pts.push([+ln[1] + (ln[3] - ln[1]) * t, +ln[2] + (ln[4] - ln[2]) * t]); }
    const d = body.match(/<path [^>]*d="([^"]+)"/);
    if (d) {
      const tok = d[1].match(/[MLQ]|-?[\d.]+/g); let cur = null, i = 0;
      while (i < tok.length) {
        const c = tok[i++];
        if (c === 'M') { cur = [+tok[i++], +tok[i++]]; }
        else if (c === 'L') { const nx = [+tok[i++], +tok[i++]]; for (let k = 1; k <= 20; k++) pts.push([cur[0] + (nx[0] - cur[0]) * k / 20, cur[1] + (nx[1] - cur[1]) * k / 20]); cur = nx; }
        else if (c === 'Q') { const q = [+tok[i++], +tok[i++]], nx = [+tok[i++], +tok[i++]]; for (let k = 1; k <= 30; k++) { const t = k / 30, u = 1 - t; pts.push([u * u * cur[0] + 2 * u * t * q[0] + t * t * nx[0], u * u * cur[1] + 2 * u * t * q[1] + t * t * nx[1]]); } cur = nx; }
      }
    }
    Object.keys(boxes).forEach((id) => {
      if (id === from || id === to) return;
      const bx = boxes[id];
      if (pts.some(([x, y]) => x > bx.x0 + 2 && x < bx.x1 - 2 && y > bx.y0 + 2 && y < bx.y1 - 2)) bad.push(from + '>' + to + ' through ' + id);
    });
  });
  return bad;
}
[
  { nodes: ['s: Stimulus', 'd: Depolarisation', 'n: Na⁺ influx', 'k: K⁺ efflux', 'r: Repolarisation'],
    edges: ['s>d', 'd>n', 'd>k', 'n>d: positive feedback', 'k>r'] },
  { nodes: ['a: Depolarisation', 'k: K⁺ efflux', 'n: Na⁺ influx'], edges: ['a>k', 'k>n', 'n>a'] },
  { dir: 'down', nodes: ['a: Input', 'b: Hidden', 'c: Output', 'x: Side'], edges: ['a>b', 'b>c', 'a>x', 'c>a: loss'] },
].forEach((spec, k) => {
  const f = V.flow(Object.assign({ layout: 'flow' }, spec));
  const bad = edgeCrossings(f.svg);
  assert.deepStrictEqual(bad, [], 'flow ' + (k + 1) + ': an edge crosses a box: ' + bad.join('; '));
});

// (i) a plot legend goes where it covers no label or curve (it once sat on a "2.576" line label)
(function () {
  const spec = { layout: 'plot', x: [-4, 4], y: [0, 0.45], xlabel: 'z',
    curves: [{ fn: 'exp(-x^2/2)/sqrt(2*pi)', label: 'standard normal' }, { fn: 'exp(-x^2/8)/sqrt(8*pi)', label: 'wider normal', dash: true }],
    lines: [{ x: 2.576, label: '2.576' }, { x: -2.576, label: '-2.576' }] };
  const svg = V.plot(spec).svg;
  const boxes = [];
  svg.replace(/<text class="([^"]*)" x="([-\d.]+)" y="([-\d.]+)" text-anchor="(\w+)"[^>]*>(.*?)<\/text>/g, (m, c, x, y, an, t) => {
    const w = t.length * 7.6; x = +x; y = +y; const x0 = an === 'end' ? x - w : an === 'middle' ? x - w / 2 : x;
    boxes.push({ t, c, b: [x0, y - 13, x0 + w, y + 4] });
  });
  const legend = boxes.filter((x) => /normal/.test(x.t)), others = boxes.filter((x) => !/normal/.test(x.t));
  assert.strictEqual(legend.length, 2, 'both legend entries are drawn');
  legend.forEach((l) => others.forEach((o) => {
    const hit = l.b[0] < o.b[2] && l.b[2] > o.b[0] && l.b[1] < o.b[3] && l.b[3] > o.b[1];
    assert.ok(!hit, 'legend "' + l.t + '" covers "' + o.t + '"');
  }));
  // a plot whose every corner is taken keeps its width and puts the legend in a band above
  const busy = V.plot({ layout: 'plot', x: [-3, 3], y: [-3, 9], curves: [{ fn: 'x^2', label: 'square' }, { fn: '2*x-1', label: 'tangent at x = 1' }, { fn: '-2*x-1', label: 'tangent at x = -1' }] });
  assert.ok(/viewBox="0 0 640 /.test(busy.svg), 'the legend never widens the plot');
})();

// (j) two feedback loops that share a node: no edge through a box, no edge label over a box, and an author's
// positive curve bows away from the nearest box
function labelsOverBoxes(svg) {
  const boxes = {}, bad = [];
  svg.replace(/<g id="([^">]+)" class="ls-node-in"><rect [^>]*?x="([-\d.]+)" y="([-\d.]+)" width="([-\d.]+)" height="([-\d.]+)"/g,
    (m, id, x, y, w, h) => { boxes[id] = { x0: +x, y0: +y, x1: +x + +w, y1: +y + +h }; });
  svg.replace(/<g id="([^"]+&gt;[^"]+)">(.*?)<\/g><\/g>/g, (m, id, body) => {
    body.replace(/<text [^>]*x="([-\d.]+)" y="([-\d.]+)"(?: text-anchor="(\w+)")?>([^<]*)<\/text>/g, (t, x, y, anchor, txt) => {
      const w = txt.length * 6.4, x0 = anchor === 'start' ? +x : anchor === 'end' ? x - w : x - w / 2;
      const lb = { x0, x1: x0 + w, y0: y - 11, y1: +y + 3 };
      Object.keys(boxes).forEach((n) => {
        const bx = boxes[n];
        if (lb.x0 < bx.x1 - 1 && lb.x1 > bx.x0 + 1 && lb.y0 < bx.y1 - 1 && lb.y1 > bx.y0 + 1) bad.push('"' + txt + '" over ' + n);
      });
    });
  });
  return bad;
}
(function () {
  const nodes = ['d: Depolarisation', 'nao: Na⁺ channels open', 'nai: Na⁺ influx', 'ko: K⁺ channels open', 'ke: K⁺ efflux', 'r: Repolarisation'];
  const plain = ['d>nao', 'nao>nai', 'nai>d: positive feedback', 'd>ko', 'ko>ke', 'ke>r', 'r>d: negative feedback'];
  const curved = ['d>nao', 'nao>nai', { from: 'nai', to: 'd', label: 'positive feedback', curve: 40 }, 'd>ko', 'ko>ke', 'ke>r', { from: 'r', to: 'd', label: 'negative feedback', curve: 40 }];
  [{ edges: plain }, { edges: plain, dir: 'down' }, { edges: curved },
   { nodes: ['c: Closed', 'o: Open', 'i: Inactivated'], edges: ['c>o: depolarisation opens it', 'o>i: within a millisecond', 'i>c: repolarisation renews the transition'] }].forEach((v, k) => {
    const f = V.flow(Object.assign({ layout: 'flow', nodes }, v));
    assert.deepStrictEqual(edgeCrossings(f.svg), [], 'two loops ' + k + ': no edge through a box');
    assert.deepStrictEqual(labelsOverBoxes(f.svg), [], 'two loops ' + k + ': no edge label over a box');
  });
  // a feedback edge appears one step after its source (where the text turns to it), or with it on the last step
  const steps = V.flow({ layout: 'flow', dir: 'down', nodes: ['s: S', 'c: C', 'f: F', 'b: B', 'o: O'], edges: ['s>c', 'c>f', 'f>b', 'b>o', 'b>f: reuptake'] }).auto;
  assert.strictEqual(JSON.stringify(steps[3]), '["b","f>b"]', 'the loop back is not drawn with its source');
  assert.ok(steps[4].indexOf('b>f') > -1, 'it comes on the next step');
  assert.ok(V.flow({ layout: 'flow', nodes: ['c: C', 'o: O', 'i: I'], edges: ['c>o', 'o>i', 'i>c'] }).auto[2].indexOf('i>c') > -1, 'closing on the last step');
  // a > b > c in a row; a > c with curve 40 must bow away from b (whichever way the author's sign would point)
  [40, -40].forEach((c) => {
    const f = V.flow({ layout: 'flow', nodes: ['a: First', 'b: Second', 'c: Third'], edges: ['a>b', 'b>c', { from: 'a', to: 'c', curve: c }] });
    assert.deepStrictEqual(edgeCrossings(f.svg), [], 'curve ' + c + ' never crosses the middle box');
  });
})();

// (k) pilot fixes: maths in a wrapped edge label stays whole; the flow says which way it runs; layer units grow
// to hold their labels; point labels keep clear of labels placed for earlier points
(function () {
  const f = V.flow({ layout: 'flow', nodes: ['a: Output', 'b: Input'], edges: ['a>b: times the slope $f_{out}(1 - f_{out})$ of the sigmoid'] });
  const texs = (f.svg.match(/data-tex="[^"]*"/g) || []);
  assert.deepStrictEqual(texs, ['data-tex="f_{out}(1 - f_{out})"'], 'one formula, typeset whole: ' + texs.join(' '));
  assert.ok(!/<text[^>]*>[^<]*\$/.test(f.svg), 'no dollar left in plain text');
  assert.ok(/data-dir="right"/.test(f.svg), 'a left-to-right flow says so');
  assert.ok(/data-dir="down"/.test(V.flow({ layout: 'flow', dir: 'down', nodes: ['a: A', 'b: B'], edges: ['a>b'] }).svg), 'a top-to-bottom flow says so');
  const radius = (svg) => Math.max.apply(null, (svg.match(/<circle[^>]* r="([\d.]+)"/g) || []).map((c) => +c.match(/ r="([\d.]+)"/)[1]));
  assert.strictEqual(radius(V.layers({ layout: 'layers', layers: [{ n: 2, nodes: ['$x_1$', '$x_2$'] }, 1] }).svg), 15, 'short labels keep the 15-unit units');
  const big = V.layers({ layout: 'layers', layers: [{ n: 2, nodes: ['$x_1 = 1$', '$x_2 = 0$'] }, 1] }).svg;
  assert.ok(radius(big) >= 28 && radius(big) <= 30, 'a value label grows the units: r=' + radius(big));
  const col = (big.match(/<circle[^>]*cx="[\d.]+" cy="[\d.]+"/g) || []).map((c) => c.match(/cx="([\d.]+)" cy="([\d.]+)"/).slice(1).map(Number));
  const first = col.filter((c) => c[0] === col[0][0]).map((c) => c[1]);
  assert.strictEqual(first.length, 2, 'two units in the first layer');
  assert.ok(first[1] - first[0] >= 2 * radius(big) + 10, 'grown units in a layer do not touch');
  const pl = V.plot({ layout: 'plot', x: [0, 10], y: [0, 10], points: [{ at: [5, 5], label: '$\\lambda = 1$' }, { at: [5.4, 5.2], label: '$\\lambda = 10$' }, { at: [5.2, 4.7], label: 'start' }] }).svg;
  const boxes = [];
  const re = /<g id="p\d"><circle[^>]*\/><g class="ls-fade-in">(?:<foreignObject x="([-\d.]+)" y="([-\d.]+)" width="([\d.]+)"[^>]*>.*?a-(\w+).*?data-tex="([^"]*)"|<text[^>]*x="([-\d.]+)" y="([-\d.]+)"[^>]*text-anchor="(\w+)">([^<]*))/g;
  let m;
  while ((m = re.exec(pl))) {
    // the anchor point of the label and its width as viz.js estimates it
    const fo = m[1] != null, x = fo ? +m[1] + (m[4] === 'end' ? +m[3] : 0) : +m[6], y = fo ? +m[2] + 4 : +m[7];
    const anchor = fo ? (m[4] === 'end' ? 'end' : 'start') : m[8], w = (fo ? m[5].replace(/\\[a-zA-Z]+/g, 'x').replace(/[${}^_\\]/g, '') : m[9]).length * 7.6;
    const x0 = anchor === 'end' ? x - w : x;
    boxes.push([x0, y - 13, x0 + w, y + 4]);
  }
  assert.strictEqual(boxes.length, 3, 'three point labels found');
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const A = boxes[i], B = boxes[j];
    assert.ok(!(A[0] < B[2] - 1 && A[2] > B[0] + 1 && A[1] < B[3] - 1 && A[3] > B[1] + 1), 'point labels ' + i + ' and ' + j + ' do not overlap: ' + JSON.stringify([A, B]));
  }
})();

// (l) course fixes: plot axes leave the tick numbers to the data's side, curves get distinct colours, grid column
// labels get room, numeric strings are drawn as written and shaded
(function () {
  const bell = (extra) => V.plot(Object.assign({ layout: 'plot', x: [-4, 4], y: [-0.1, 0.45], curves: [{ fn: 'exp(-x^2/2)/sqrt(2*pi)', label: 'standard', style: 'accent' }, { fn: 'exp(-x^2/8)/sqrt(8*pi)', label: 'wide' }] }, extra || {})).svg;
  const yAxisX = (svg) => +svg.match(/<line class="d-line ls-draw-linear" stroke-width="1.5" x1="[\d.]+" y1="[\d.]+" x2="[\d.]+" y2="[\d.]+"\/><line class="d-line ls-draw-linear" stroke-width="1.5" x1="([\d.]+)"/)[1];
  assert.strictEqual(yAxisX(bell()), 58, 'a bell curve under the y numbers moves the y axis to the left edge');
  assert.ok(yAxisX(bell({ axes: 'zero' })) > 300, '"axes": "zero" keeps it through 0');
  assert.ok(yAxisX(V.plot({ layout: 'plot', x: [-4, 4], y: [-2, 2], curves: [{ fn: 'x/4' }] }).svg) > 300, 'a curve clear of the numbers keeps the axes through 0');
  const cls = (svg) => (svg.match(/<path class="(d-[a-z0-9]+)" stroke-width="3" stroke-linejoin/g) || []).map((m) => m.match(/class="([^"]+)"/)[1]);
  const c2 = cls(bell());
  assert.strictEqual(new Set(c2).size, 2, 'an accent curve and a default curve get different colours: ' + c2);
  const c3 = cls(V.plot({ layout: 'plot', x: [0, 1], y: [0, 1], curves: [{ fn: 'x', style: 'good' }, { fn: 'x^2', style: 'good' }, { fn: 'x^3' }] }).svg);
  assert.strictEqual(new Set(c3).size, 3, 'a repeated style moves on: ' + c3);
  assert.strictEqual(c3[0], 'd-good', 'the first authored style keeps its colour');
  const g = V.grid({ layout: 'grid', colLabels: ['$m=1$', '$m=2$'], cells: [['0.240', '−0.073'], [0.5, 1]], heat: true }).svg;
  const w = +g.match(/<rect class="d-fill" stroke-width="1.2" x="[\d.]+" y="[\d.]+" width="([\d.]+)"/)[1];
  assert.ok(w >= 48, 'a maths column label gets its typeset width and a gap: ' + w);
  assert.ok(g.indexOf('>0.240<') > -1, 'a numeric string is drawn as written');
  assert.ok(/d-solid-bad d-heat/.test(g), 'a negative numeric string is shaded too');
})();

console.log('ok: viz sizing, grid titles, flow auto-wrap, edges clear of boxes, two loops, edge labels clear of boxes, and ' + checked + ' example/starter figures <= 805 wide');
