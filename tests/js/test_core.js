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
  // ions and units stay upright text with their spacing
  ['a Na⁺ channel opens', 'a Na⁺ channel opens'],
  ['the Na⁺ m gate and the K⁺ n gate', 'the Na⁺ m gate and the K⁺ n gate'],
  ['Ca²⁺ and Cl⁻ ions, SO₄²⁻ too', 'Ca²⁺ and Cl⁻ ions, SO₄²⁻ too'],
  ['Membrane area per cm² of tissue', 'Membrane area per cm² of tissue'],
  ['speed in m/s² and volume in mm³', 'speed in m/s² and volume in mm³'],
  ['rests near −70 mV, then +40 mV', 'rests near −70 mV, then +40 mV'], // a unit stays with its number
  ['x² −1 is negative', '⟦x^{2} -1⟧ is negative'],
  ['a rate of 5 s⁻¹ here', 'a rate of 5 s⁻¹ here'],
  ['force in kg·m/s²', 'force in kg·m/s²'],
  ['with x² + 1 the curve', 'with ⟦x^{2} + 1⟧ the curve'],
  ['area 4 m² when x = 2', 'area ⟦4⟧ m² when ⟦x = 2⟧'],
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
  // an article before a number, and dot-separated tags, are words
  ['A 255 × 255 colour image', 'A ⟦255 \\times  255⟧ colour image'],
  ['Tags: B-LOC · O · O · O', 'Tags: B-LOC · O · O · O'],
  ['so w · x + b > 0 holds', 'so ⟦w \\cdot  x + b > 0⟧ holds'],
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
assert.ok(flow.svg.indexOf('<span dir="auto">Token <span class="als-math"') > -1, 'space before math must be preserved inside span');
// the label box is laid out left to right (anchors keep their place in a right-to-left page); the text picks its own direction
assert.ok(flow.svg.indexOf('dir="ltr" class="d-fo') > -1, 'label boxes are dir="ltr"');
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
assert.ok(plot.svg.indexOf('<span dir="auto">Weight <span class="als-math"') > -1, 'plot legend preserves space before math');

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

// Right-to-left pages: left-to-right runs are isolated (ions, signed numbers with units, Latin words)
ALS.rtl = true;
const arMd = ALS.md('تشرح لماذا يستقر غشاء الراحة قرب −70 mV', { inline: true });
assert.ok(arMd.indexOf('<bdi dir="ltr">−70 mV</bdi>') > -1, 'signed number and unit form one isolated run with a no-break space: ' + arMd);
const ions = ALS.md('تقرأ تياري Na⁺ وK⁺ في النبضة', { inline: true });
assert.ok(ions.indexOf('<bdi dir="ltr">Na⁺</bdi>') > -1 && ions.indexOf('<bdi dir="ltr">K⁺</bdi>') > -1, 'each ion is isolated: ' + ions);
const plus = ALS.md('يرتفع الجهد إلى +67 mV', { inline: true });
assert.ok(plus.indexOf('<bdi dir="ltr">+67 mV</bdi>') > -1, 'a plus sign stays with its number: ' + plus);
const mathAr = ALS.md('المعطيات $RT/F = 26.7$ و `x = 1` هنا', { inline: true });
assert.ok(!/<span class="als-math[^>]*>[^<]*<bdi/.test(mathAr) && !/<code>[^<]*<bdi/.test(mathAr), 'maths and code are left alone: ' + mathAr);
const given = ALS.md('المعطيات $c = 5$ mM، $z = +1$ والجهد', { inline: true });
assert.ok(/<bdi dir="ltr"><span class="als-math"[^>]*>c = 5<\/span> mM<\/bdi>/.test(given), 'a unit after inline maths joins it: ' + given);
assert.ok(ALS.bidiText('جهد Na⁺ قرب −70 mV') === 'جهد ⁦Na⁺⁩ قرب ⁦−70 mV⁩', 'SVG labels get Unicode isolates');
assert.strictEqual(ALS.bidiText('Na⁺ channels open'), 'Na⁺ channels open', 'a label without right-to-left text is unchanged');
const arSvg = ALS.viz.bars({ layout: 'bars', values: [1, 2], labels: ['قناة Na⁺', 'قناة K⁺'] }).svg;
assert.ok(arSvg.indexOf('⁦Na⁺⁩') > -1, 'drawing labels on right-to-left pages isolate ions');
const sig = ALS.md('حجم الضربة $\\sigma = 6$ mL تقريبًا', { inline: true });
assert.ok(/<bdi dir="ltr"><span class="als-math"[^>]*>\\sigma = 6<\/span>\u00a0mL<\/bdi>/.test(sig) || /<bdi dir="ltr"><span class="als-math"[^>]*>\\sigma = 6<\/span> mL<\/bdi>/.test(sig), 'maths and its unit are one left-to-right run: ' + sig);
assert.strictEqual(ALS.md('+67 mV', { inline: true }), '<bdi dir="ltr">+67\u00a0mV</bdi>', 'a cell with no Arabic is one isolate');
assert.strictEqual(ALS.md('Cl⁻', { inline: true }), '<bdi dir="ltr">Cl⁻</bdi>', 'an ion alone keeps its charge on the right');
assert.strictEqual(ALS.md('0.0001', { inline: true }), '0.0001', 'plain numbers need no isolate');
ALS.rtl = false;
assert.ok(ALS.md('Na⁺ at −70 mV', { inline: true }).indexOf('<bdi') < 0, 'left-to-right pages are unchanged');

// Latin + Greek names stay upright text; Greek maths still typesets
['Aα fibres conduct fastest', 'the Aδ fibre', 'TNFα rises'].forEach(function (t) {
  assert.ok(ALS.md(t, { inline: true }).indexOf('als-math') < 0, 'name stays upright: ' + t);
});
assert.ok(ALS.md('the logistic σ(z) here', { inline: true }).indexOf('als-math') > -1, 'σ(z) is still maths');

// a number keeps its unit on one line; other words and references are left alone
assert.strictEqual(ALS.glueUnits('at 37 °C and 5 % and 3 more'), 'at 37\u00a0°C and 5\u00a0% and 3 more');
assert.strictEqual(ALS.glueUnits('see L3 s.12'), 'see L3 s.12');
assert.ok(ALS.glueUnits('<code>x = 5 m</code>').indexOf('\u00a0') < 0, 'code is untouched');

// a number grouped with spaces is one number: narrow no-break spaces (one run, never wrapped)
assert.strictEqual(ALS.glueUnits('about 20 000 cells, 1 500 000 Hz, 3 more'), 'about 20 000 cells, 1 500 000 Hz, 3 more');
assert.strictEqual(ALS.glueUnits('in 2024 50 runs'), 'in 2024 50 runs', 'a year and a small number are not grouped');
// an ion in guillemets or quotes stays upright text; the punctuation is never pulled into maths
['يدخل «Na⁺» إلى الخلية', 'the „K⁺“ current', 'the (Ca²⁺) wave'].forEach(function (t) {
  assert.ok(ALS.md(t, { inline: true }).indexOf('als-math') < 0, 'ion stays text: ' + t);
});
ALS.rtl = true;
assert.strictEqual(ALS.md('20 000', { inline: true }), '20 000', 'a grouped number on a right-to-left page keeps its order');
assert.ok(ALS.md('و+67 mV', { inline: true }).indexOf('و <bdi') === 0, 'a thin space after a one-letter Arabic prefix');
ALS.rtl = false;

// Arabic counted nouns: 3 to 10 take the plural
ALS.lang = 'ar';
assert.strictEqual(ALS._arPlural('5 دقيقة'), '5 دقائق');
assert.strictEqual(ALS._arPlural('25 دقيقة'), '25 دقيقة');
assert.strictEqual(ALS._arPlural('استراحة مدتها 10 دقيقة.'), 'استراحة مدتها 10 دقائق.');
assert.strictEqual(ALS.t('Focus time is over. Take a {0}-minute break.', 5).indexOf('5 دقائق') > -1, true);
ALS.lang = 'en';

console.log('ok: ' + CASES.length + ' maths cases, tex(), escaping, i18n, viz.js spacing, grid labels/heat & flow styles, bidi runs, Greek names, unit glue, Arabic plurals');
