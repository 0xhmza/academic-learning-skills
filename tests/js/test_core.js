/* Tests for the string functions of core.js. Run: node tests/js/test_core.js */
const assert = require('assert');
const { load, show } = require('./harness');

const ALS = load(['i18n.js', 'core.js', 'viz.js']).ALS;
const md = (s) => show(ALS.md(s, { inline: true }));

// [input, expected]; ⟦…⟧ marks text that is typeset as maths
const CASES = [
  // explicit delimiters
  ['It crosses 0.5 at $z = 0$.', 'It crosses ⟦0.5⟧ at ⟦z = 0⟧.'],
  ['$ x = 3 $ padded', '⟦x = 3⟧ padded'],
  ['Price: $5 and $10 today', 'Price: $5 and $10 today'],
  ['\\begin{aligned} a &= b \\\\ c &= d \\end{aligned}', '⟦⟦\\begin{aligned} a &= b \\\\ c &= d \\end{aligned}⟧⟧'],
  // Unicode maths without delimiters
  ['The curve σ(z) rises from 0 to 1.', 'The curve ⟦\\sigma (z)⟧ rises from ⟦0⟧ to ⟦1⟧.'],
  ['We get x₁ + x₂ ≤ 5 here', 'We get ⟦x_{1} + x_{2} \\le  5⟧ here'],
  ['Cost is O(n²) in the worst case', 'Cost is ⟦O(n^{2})⟧ in the worst case'],
  ['(x₁, x₂) ∈ ℝ²', '⟦(x_{1}, x_{2}) \\in  \\mathbb{R}^{2}⟧'],
  ['∂L/∂w is the gradient', '⟦\\partial L/\\partial w⟧ is the gradient'],
  ['wᵀx + b > 0', '⟦w^{T}x + b > 0⟧'],
  ['ŷ = 0.9 predicted', '⟦\\hat{y} = 0.9⟧ predicted'],
  ['sin(x) ≈ x for small x', '⟦\\operatorname{sin}(x) \\approx  x⟧ for small x'],
  ['H₂O and CO₂ are molecules', '⟦\\mathrm{H_{2}O}⟧ and ⟦\\mathrm{CO_{2}}⟧ are molecules'],
  // plain-text equations and powers
  ['so f(3) = 6 and x = 3', 'so ⟦f(3) = 6⟧ and ⟦x = 3⟧'],
  ['f(x) = x^2, so f(3) = 9', '⟦f(x) = x^2⟧, so ⟦f(3) = 9⟧'],
  ['E = mc^2 and e^{-x}', '⟦E = mc^2⟧ and ⟦e^{-x}⟧'],
  ['p < 0.05 means significant', '⟦p < 0.05⟧ means significant'],
  ['T(n) = 2T(n/2) + n', '⟦T(n) = 2T(n/2) + n⟧'],
  ['**x = 3** is bold', '<strong>⟦x = 3⟧</strong> is bold'],
  ['Der Wert n = 10 und 3,5 Punkte', 'Der Wert ⟦n = 10⟧ und ⟦3{,}5⟧ Punkte'],
  ['a 50% chance with $p$', 'a ⟦50\\%⟧ chance with ⟦p⟧'],
  ["تساوي المشتقة f'(x) = 2x عند 3", "تساوي المشتقة ⟦f'(x) = 2x⟧ عند ⟦3⟧"],
  // ordinary text must stay untouched
  ['Lecture 3 covers this in 1905.', 'Lecture 3 covers this in 1905.'],
  ['no maths here, 3 apples and 4.5 pears', 'no maths here, 3 apples and 4.5 pears'],
  ['Use my_var and snake_case here', 'Use my_var and snake_case here'],
  ['I = me, said the author', 'I = me, said the author'],
  ['The λόγος of Heraclitus', 'The λόγος of Heraclitus'],
  ['Section 2.1 (see L3 s.12)', 'Section 2.1 (see L3 s.12)'],
  ['Größe und Maß', 'Größe und Maß'],
  ['1. First item\n2. Second with $a$ and 7', '1. First item<br>2. Second with ⟦a⟧ and ⟦7⟧'],
  ['Use `x = 3` in code', 'Use <code>x = 3</code> in code'],
];

let failed = 0;
for (const [input, want] of CASES) {
  const got = md(input);
  if (got !== want) { failed++; console.log('FAIL', JSON.stringify(input), '\n   got ', got, '\n   want', want); }
}

assert.strictEqual(ALS.tex('$$x^2$$'), 'x^2');
assert.strictEqual(ALS.tex('$a$'), 'a');
assert.strictEqual(ALS.tex('\\[ q \\]'), 'q');
assert.strictEqual(ALS.tex('a+b'), 'a+b');

// automatic maths can be switched off per file
ALS.autoMathOn = false;
assert.strictEqual(md('x = 3 and σ'), 'x = 3 and σ');
ALS.autoMathOn = true;

// raw HTML is always escaped
assert.ok(ALS.md('<img src=x onerror=alert(1)>').indexOf('<img') < 0);

// i18n: every language answers, placeholders are filled, unknown keys fall back to English
ALS.lang = 'ar';
assert.notStrictEqual(ALS.t('Show answer'), 'Show answer');
assert.ok(ALS.t('Card {0} of {1}', 2, 9).indexOf('2') > -1);
assert.strictEqual(ALS.t('no such key {0}', 'x'), 'no such key x');
ALS.lang = 'en';
assert.strictEqual(ALS.t('Card {0} of {1}', 2, 9), 'Card 2 of 9');

if (failed) { console.log(failed + ' of ' + CASES.length + ' maths cases failed'); process.exit(1); }

// viz.js: foreignObject wraps mixed text+math in <span> so flex never eats spaces (e.g. "Token $x_i$")
const flow = ALS.viz.flow({
  nodes: [{ id: 'x', label: 'Token $x_i$' }, { id: 'q', label: 'Query $q_i$' }],
  edges: ['x>q: $W_Q$']
});
assert.ok(flow.svg.indexOf('<span>Token <span class="als-math"') > -1, 'space before math must be preserved inside span');
assert.ok(flow.svg.indexOf('ls-node-in') > -1, 'flow nodes get dedicated entrance animation');
assert.ok(flow.svg.indexOf('ls-draw-linear') > -1, 'flow arrows draw linearly');

// viz.js: plot axes draw bottom-to-top / left-to-right, curves get linear -inf..+inf sweep clipPath, points pop in
const plot = ALS.viz.plot({
  x: [-6, 6], y: [0, 1],
  curves: [{ id: 'sig', fn: 'sigmoid(x)', label: 'Weight $\\alpha(x)$' }],
  points: [{ at: [0, 0.5], label: 'Scaled $(0, 0.5)$' }]
});
assert.ok(plot.svg.indexOf('data-ls-sweep="als-clip-') > -1, 'plot curves get linear horizontal sweep clip');
assert.ok(plot.svg.indexOf('class="ls-sweep-rect"') > -1, 'plot defs contain sweep clip rect');
assert.ok(plot.svg.indexOf('ls-draw-linear') > -1, 'plot axes draw linearly');
assert.ok(plot.svg.indexOf('ls-pop') > -1, 'plot points get pop-in animation');
assert.ok(plot.svg.indexOf('<span>Weight <span class="als-math"') > -1, 'plot legend preserves space before math');

// viz.js: bars grow upward from baseline
const bars = ALS.viz.bars({ labels: ['A', 'B'], values: [10, 20] });
assert.ok(bars.svg.indexOf('ls-grow-y') > -1, 'bars get grow-upward animation');
assert.ok(bars.svg.indexOf('ls-draw-linear') > -1, 'bars baseline draws linearly');

// viz.js: grid supports rowLabels, colLabels, and theme-token heat shading (accent for +, bad for -)
const grid = ALS.viz.grid({
  label: 'Weights $A$',
  rowLabels: ['animal', 'it'],
  colLabels: ['animal', 'it'],
  heat: true,
  cells: [[0.8, -0.2], [0.77, 0.23]]
});
assert.ok(grid.svg.indexOf('>animal<') > -1, 'grid renders row/col labels');
assert.ok(grid.svg.indexOf('d-solid-accent d-heat') > -1, 'grid heat tints positive values with accent token');
assert.ok(grid.svg.indexOf('d-solid-bad d-heat') > -1, 'grid heat tints negative values with bad token');
assert.ok(grid.svg.indexOf('id="r2c1"') > -1, 'grid preserves cell ids when labels/heat are enabled');
assert.strictEqual(JSON.stringify(grid.auto), JSON.stringify([['row1'], ['row2']]), 'single grid auto-steps row by row');

// viz.js: multi-grid wraps operators in groups and auto-steps grid-by-grid
const multiGrid = ALS.viz.grid({
  grids: [
    { id: 'A', cells: [[1, 2]] },
    { id: 'B', op: '$\\times$', cells: [[3], [4]] }
  ]
});
assert.ok(multiGrid.svg.indexOf('id="_op1"') > -1, 'multi-grid wraps operator in steppable group');
assert.strictEqual(JSON.stringify(multiGrid.auto), JSON.stringify([['A'], ['_op1', 'B']]), 'multi-grid auto-steps grid by grid with operator');

// viz.js: flow supports semantic node fills (good, accent2, bad) and auto-curves multi-hop skip edges around blockers
const skipFlow = ALS.viz.flow({
  nodes: [
    { id: 'x', label: 'Input $X$', at: [0, 0] },
    { id: 'm', label: 'Block', style: 'accent2', at: [1, 0] },
    { id: 'z', label: 'Output $Z$', style: 'good', at: [2, 0] }
  ],
  edges: ['x>m', 'm>z', 'x>z: residual']
});
assert.ok(skipFlow.svg.indexOf('d-fill-accent2') > -1, 'flow renders accent2 node fill');
assert.ok(skipFlow.svg.indexOf('d-fill-good') > -1, 'flow renders good node fill');
assert.ok(skipFlow.svg.indexOf('Q') > -1, 'flow auto-curves multi-hop skip edge past intermediate blocker');

console.log('ok: ' + CASES.length + ' maths cases, tex(), escaping, i18n, viz.js spacing, grid labels/heat & flow styles');
