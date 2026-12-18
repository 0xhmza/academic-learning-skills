/* Tests for the pure UI logic in core.js and viz.js: the single-key shortcut switch (WCAG 2.1.4), Pomodoro phase
   arithmetic and the text alternatives built for drawings. Run: node tests/js/test_ui.js */
const assert = require('assert');
const { load } = require('./harness');

const ALS = load(['i18n.js', 'core.js', 'viz.js']).ALS;
// objects made inside the vm context have other prototypes, so compare them as JSON
const same = (a, b, msg) => assert.strictEqual(JSON.stringify(a), JSON.stringify(b), msg);

// ---------- keyboard: which handler a key event triggers ----------
const hit = () => 'hit';
const map = { n: hit, ' ': hit, ArrowRight: hit, Enter: hit, Home: hit, '?': hit, '1': hit, Escape: hit };
const ev = (key, extra) => Object.assign({ key, target: { tagName: 'BODY', getAttribute() { return null; } } }, extra || {});

assert.strictEqual(ALS.isSingleKey('n'), true);
assert.strictEqual(ALS.isSingleKey('?'), true);
assert.strictEqual(ALS.isSingleKey('1'), true);
assert.strictEqual(ALS.isSingleKey(' '), false, 'Space is not a single-key shortcut');
assert.strictEqual(ALS.isSingleKey('ArrowRight'), false);
assert.strictEqual(ALS.isSingleKey('Enter'), false);

// shortcuts on: letters, digits and punctuation work
assert.ok(ALS.keyAction(ev('n'), map, true));
assert.ok(ALS.keyAction(ev('1'), map, true));
// shortcuts off: printable keys do nothing, navigation keys still work
assert.strictEqual(ALS.keyAction(ev('n'), map, false), null);
assert.strictEqual(ALS.keyAction(ev('?'), map, false), null);
assert.strictEqual(ALS.keyAction(ev('1'), map, false), null);
['ArrowRight', ' ', 'Enter', 'Home', 'Escape'].forEach((k) => assert.ok(ALS.keyAction(ev(k), map, false), k + ' must work with shortcuts off'));
// never in a text field, never with a modifier, never Enter/Space on a focused button or switch
assert.strictEqual(ALS.keyAction(ev('n', { target: { tagName: 'TEXTAREA' } }), map, true), null);
assert.strictEqual(ALS.keyAction(ev('n', { target: { tagName: 'INPUT' } }), map, true), null);
assert.strictEqual(ALS.keyAction(ev('n', { ctrlKey: true }), map, true), null);
assert.strictEqual(ALS.keyAction(ev('Enter', { target: { tagName: 'BUTTON', getAttribute() { return null; } } }), map, true), null);
assert.strictEqual(ALS.keyAction(ev(' ', { target: { tagName: 'DIV', getAttribute(a) { return a === 'role' ? 'switch' : null; } } }), map, true), null);
// the switch is stored for every page; default on
assert.strictEqual(ALS.shortcutsOn(), true);

// ---------- full screen: shared toggle and both button icons ----------
assert.strictEqual(typeof ALS.fullscreen, 'function');
assert.strictEqual(ALS.fullscreenOn(), false);
assert.ok(/<path/.test(ALS.icon('expand')) && /<path/.test(ALS.icon('shrink')), 'full-screen button needs both icons');

// ---------- Pomodoro ----------
const P = ALS.pomo;
let st = P.defaults();
assert.strictEqual(st.on, false, 'off until started');
assert.strictEqual(st.left, 25 * 60);
same(st.lens, { focus: 25, short: 5, long: 15 });
assert.strictEqual(st.sound, false, 'sound off by default');
const t0 = 1000000;
st = P.start(st, t0);
assert.ok(st.on && st.running);
assert.strictEqual(st.end, t0 + 25 * 60 * 1000, 'running state is an end timestamp');
assert.strictEqual(P.remaining(st, t0 + 60 * 1000), 24 * 60);
// pause keeps the remaining seconds, resume sets a new end
const paused = P.pause(st, t0 + 10 * 60 * 1000);
assert.strictEqual(paused.running, false);
assert.strictEqual(paused.left, 15 * 60);
assert.strictEqual(P.remaining(paused, t0 + 99 * 60 * 1000), 15 * 60, 'a paused timer does not run');
const resumed = P.start(paused, t0 + 20 * 60 * 1000);
assert.strictEqual(resumed.end, t0 + 35 * 60 * 1000);
// nothing ends before the end timestamp
assert.strictEqual(P.advance(st, t0 + 25 * 60 * 1000 - 1).ended, null);
// focus ends -> short break, waiting to be started
let r = P.advance(st, t0 + 25 * 60 * 1000);
assert.strictEqual(r.ended, 'focus');
assert.strictEqual(r.state.phase, 'short');
assert.strictEqual(r.state.round, 1);
assert.strictEqual(r.state.running, false);
assert.strictEqual(r.state.left, 5 * 60);
// break ends -> next focus round
r = P.advance(P.start(r.state, 0), 5 * 60 * 1000);
assert.strictEqual(r.ended, 'short');
assert.strictEqual(r.state.phase, 'focus');
assert.strictEqual(r.state.round, 2);
// the fourth focus round is followed by the long break, then round 1 again
same(P.next({ phase: 'focus', round: 4, every: 4 }), { phase: 'long', round: 4 });
same(P.next({ phase: 'focus', round: 3, every: 4 }), { phase: 'short', round: 3 });
same(P.next({ phase: 'long', round: 4, every: 4 }), { phase: 'focus', round: 1 });
same(P.next({ phase: 'short', round: 2, every: 4 }), { phase: 'focus', round: 3 });
// edited lengths are kept through a reset; bad stored values fall back to defaults
const custom = P.clean({ lens: { focus: 50, short: 10, long: 'x' }, phase: 'nonsense', round: 99, running: true });
same(custom.lens, { focus: 50, short: 10, long: 15 });
assert.strictEqual(custom.phase, 'focus');
assert.strictEqual(custom.round, 4);
assert.strictEqual(custom.running, false, 'running without an end timestamp is not running');
assert.strictEqual(P.reset(custom).left, 50 * 60);
assert.strictEqual(P.reset(custom).on, false);

// ---------- text alternatives for drawings ----------
const V = ALS.viz;
const plot = { layout: 'plot', x: [-3, 3], y: [0, 9], xlabel: '$x$', ylabel: '$f(x)$', curves: [{ fn: 'x^2', label: '$x^2$' }], points: [{ at: [2, 4], label: '$x_0$' }] };
const d = V.describe(plot);
assert.ok(/Horizontal axis: x, from -3 to 3\./.test(d), d);
assert.ok(/Vertical axis: f\(x\), from 0 to 9\./.test(d), d);
assert.ok(/Curves: x\^2\./.test(d), d);
assert.ok(/Marked points: x_0 \(2, 4\)\./.test(d), d);
assert.ok(/^<ul>/.test(V.altHtml(plot)));

const grid = { layout: 'grid', title: 'Iterates', rowLabels: ['a', 'b'], colLabels: ['x', 'y'], cells: [[1, 2], [3, null]] };
const gh = V.altHtml(grid);
assert.ok(/<table><caption>Iterates<\/caption>/.test(gh), gh);
assert.ok(/<th scope="col">x<\/th>/.test(gh) && /<th scope="row">b<\/th><td>3<\/td><td><\/td>/.test(gh), gh);
assert.ok(/Grid, given below as a table\./.test(V.describe(grid)));

const flow = { layout: 'flow', nodes: ['a: Start', 'b: <End>'], edges: ['a>b: go'] };
const fh = V.altHtml(flow);
assert.strictEqual(fh, '<ul><li>Start<ul><li>leads to &lt;End&gt; (go)</li></ul></li><li>&lt;End&gt;</li></ul>', 'flow is a nested list and labels are escaped');
assert.ok(/2 boxes and 1 arrows/.test(V.describe(flow)));

const tree = { layout: 'tree', root: ['root', 'left', ['right', 'leaf']] };
assert.strictEqual(V.altHtml(tree), '<ul><li>root<ul><li>left</li><li>right<ul><li>leaf</li></ul></li></ul></li></ul>');
const bars = { layout: 'bars', labels: ['p', 'q'], values: [3, 5], unit: '%', ylabel: 'share' };
assert.ok(/<th scope="col">share<\/th>/.test(V.altHtml(bars)) && /<th scope="row">q<\/th><td>5%<\/td>/.test(V.altHtml(bars)));
assert.ok(/<li>in: 3 units<\/li>/.test(V.altHtml({ layout: 'layers', layers: [{ n: 3, label: 'in' }, 2] })));
assert.strictEqual(V.altHtml({ layout: 'diagram' }), '', 'hand-drawn SVG has no structure to list');

// translated through the interface strings
ALS.lang = 'de';
assert.notStrictEqual(V.describe(plot), d, 'descriptions follow the page language');
ALS.lang = 'en';

console.log('ok: shortcut switch, Pomodoro phases and text alternatives');
