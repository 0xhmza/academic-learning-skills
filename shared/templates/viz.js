/* ALS visual components: compact specs in, themed SVG out.
   Each ALS.viz.<name>(spec) returns { svg: '<svg …>', auto: [[ids per step]] }.
   Ids are stable and documented in skills/visual-lesson/references/components.md;
   shared/scripts/als_lib/viz_ids.py mirrors them for validation. Keep both in sync. */
(function () {
  'use strict';
  var ALS = (window.ALS = window.ALS || {});
  var V = (ALS.viz = {});
  /* labels on right-to-left pages keep their left-to-right runs (Na⁺, −70 mV) in order: see ALS.bidiText */
  var esc = function (x) { return ALS.esc(ALS.bidiText ? ALS.bidiText(x == null ? '' : String(x)) : x); };
  function T() { return ALS.t.apply(null, arguments); }
  /* label sizes in user units: body labels 14, secondary labels 14 (never below 14px), average glyph width per size */
  var PX = 14, GLYPH = 7.6;
  var STYLES = { accent: 1, accent2: 1, good: 1, bad: 1, muted: 1, line: 1 };
  var CYCLE = ['accent', 'accent2', 'good', 'bad', 'line'];

  function r1(n) { return Math.round(n * 10) / 10; }
  function sty(s, fallback) { return STYLES[s] ? s : (fallback || 'accent'); }
  function strokeCls(s, fb) { return 'd-' + sty(s, fb); }
  function solidCls(s, fb) { return 'd-solid-' + sty(s, fb); }
  /* width estimate: TeX commands and delimiters do not take the space their source text does */
  function plainLen(s) {
    s = String(s == null ? '' : s);
    if (s.indexOf('$') < 0 && s.indexOf('\\') < 0) return s.length;
    return s.replace(/\\[a-zA-Z]+/g, 'x').replace(/[${}^_\\]/g, '').length;
  }
  function textW(s, px) { return plainLen(s) * (px || 7.6); }
  function svgOpen(w, h) { return '<svg viewBox="0 0 ' + r1(w) + ' ' + r1(h) + '" xmlns="http://www.w3.org/2000/svg">'; }
  /* A label is plain SVG text unless it holds maths. Numbers use the maths font (class d-num); labels with
     $…$ or recognisable maths (σ(z), x₁, w = 3) are typeset by KaTeX inside a <foreignObject>. */
  var NUM_ONLY = /^[-+−]?\d+(?:[.,]\d+)?\s?%?$/;
  /* the inline marks of captions in a drawing label: **bold**, *italic*, _italic_ (as tspans) */
  function marks(h) {
    if (h.indexOf('*') < 0 && h.indexOf('_') < 0) return h;
    return h.replace(/\*\*([^*]+?)\*\*/g, '<tspan font-weight="700">$1</tspan>')
      .replace(/(^|[^*\w])\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\w)/g, '$1<tspan font-style="italic">$2</tspan>')
      .replace(/(^|[\s(])_(?!\s)([^_\n]+?)(?<!\s)_(?=[\s).,;:!?]|$)/g, '$1<tspan font-style="italic">$2</tspan>');
  }
  function text(x, y, s, cls, anchor, extra) {
    s = String(s == null ? '' : s); cls = cls || 'd-text'; anchor = anchor || 'middle';
    var plain = '<text class="' + cls + (NUM_ONLY.test(s.trim()) ? ' d-num' : '') + '" x="' + r1(x) + '" y="' + r1(y) + '" text-anchor="' + anchor + '"' + (extra || '') + '>' + marks(esc(s)) + '</text>';
    if (extra || !ALS.md || NUM_ONLY.test(s.trim()) || !s.trim()) return plain;
    var html = ALS.md(s, { inline: true });
    if (html.indexOf('als-math') < 0) return plain;
    /* the box is about 2.2 times the font size tall, centred on the text's middle, so taller scripts (Arabic) and
       wider text spacing are not clipped. The box is laid out left to right (so text-anchor start/end keep their
       place in a right-to-left page); the label inside takes its direction from its own text (dir="auto") */
    var w = 360, px = PX, h = Math.round(px * 2.2);
    var fx = anchor === 'middle' ? x - w / 2 : anchor === 'end' ? x - w : x;
    return '<foreignObject x="' + r1(fx) + '" y="' + r1(y - px * 0.32 - h / 2) + '" width="' + w + '" height="' + h + '">' +
      '<div xmlns="http://www.w3.org/1999/xhtml" dir="ltr" class="d-fo ' + cls + ' a-' + anchor + '"><span dir="auto">' + html.replace(/<br>/g, '<br/>') + '</span></div></foreignObject>';
  }
  function group(id, body, cls) { return '<g id="' + esc(id) + '"' + (cls ? ' class="' + cls + '"' : '') + '>' + body + '</g>'; }

  /* ---------------- safe expression compiler: "1/(1+exp(-x))" -> f(x) ---------------- */
  var FN = {
    exp: Math.exp, log: Math.log, ln: Math.log, log2: Math.log2, log10: Math.log10, sin: Math.sin, cos: Math.cos, tan: Math.tan,
    tanh: Math.tanh, sqrt: Math.sqrt, abs: Math.abs, sign: Math.sign, floor: Math.floor, ceil: Math.ceil, max: Math.max, min: Math.min, pow: Math.pow,
    sigmoid: function (x) { return 1 / (1 + Math.exp(-x)); },
    relu: function (x) { return Math.max(0, x); },
    step: function (x) { return x >= 0 ? 1 : 0; }
  };
  var CONST = { pi: Math.PI, e: Math.E };
  V.functions = Object.keys(FN);

  V.compile = function (src) {
    var clean = String(src).replace(/\s+/g, '');
    var t = clean.match(/\d+\.?\d*(?:e[+-]?\d+)?|\.\d+|[A-Za-z_]\w*|[-+*\/^(),]/gi) || [];
    if (t.join('') !== clean || !t.length) throw new Error('cannot read expression: ' + src);
    var i = 0;
    function expr() {
      var a = term();
      while (t[i] === '+' || t[i] === '-') { a = bin(t[i++], a, term()); }
      return a;
    }
    function term() {
      var a = unary();
      while (t[i] === '*' || t[i] === '/') { a = bin(t[i++], a, unary()); }
      return a;
    }
    function bin(op, a, b) {
      if (op === '+') return function (x) { return a(x) + b(x); };
      if (op === '-') return function (x) { return a(x) - b(x); };
      if (op === '*') return function (x) { return a(x) * b(x); };
      return function (x) { return a(x) / b(x); };
    }
    function unary() {
      if (t[i] === '-') { i++; var a = unary(); return function (x) { return -a(x); }; }
      if (t[i] === '+') { i++; return unary(); }
      return power();
    }
    function power() {
      var a = atom();
      if (t[i] === '^') { i++; var b = unary(); return function (x) { return Math.pow(a(x), b(x)); }; }
      return a;
    }
    function atom() {
      var tok = t[i++];
      if (tok == null) throw new Error('unexpected end of expression');
      if (tok === '(') { var e = expr(); if (t[i++] !== ')') throw new Error('missing )'); return e; }
      if (/^[\d.]/.test(tok)) { var n = parseFloat(tok); return function () { return n; }; }
      if (/^[A-Za-z_]/.test(tok)) {
        if (t[i] === '(') {
          i++;
          var fn = FN[tok.toLowerCase()], args = [];
          if (!fn) throw new Error('unknown function ' + tok);
          if (t[i] !== ')') { args.push(expr()); while (t[i] === ',') { i++; args.push(expr()); } }
          if (t[i++] !== ')') throw new Error('missing )');
          return function (x) { return fn.apply(null, args.map(function (a) { return a(x); })); };
        }
        if (tok === 'x') return function (x) { return x; };
        if (CONST[tok.toLowerCase()] != null) { var c = CONST[tok.toLowerCase()]; return function () { return c; }; }
        throw new Error('unknown name ' + tok);
      }
      throw new Error('unexpected ' + tok);
    }
    var f = expr();
    if (i < t.length) throw new Error('unexpected ' + t[i]);
    return f;
  };

  function niceTicks(lo, hi, n) {
    var span = hi - lo, raw = span / Math.max(1, n || 5);
    var mag = Math.pow(10, Math.floor(Math.log10(raw))), norm = raw / mag;
    var stepSize = (norm < 1.5 ? 1 : norm < 3 ? 2 : norm < 7 ? 5 : 10) * mag;
    var out = [], v = Math.ceil(lo / stepSize - 1e-9) * stepSize;
    for (; v <= hi + 1e-9; v += stepSize) out.push(Math.abs(v) < 1e-12 ? 0 : +v.toPrecision(12));
    return out;
  }
  function fmt(v) { return String(+(+v).toPrecision(6)); }

  /* ---------------- plot: function curves, data series, shaded areas, points, guide lines ---------------- */
  var clipN = 0;
  var AREA_TONES = { accent: 1, accent2: 1, good: 1, bad: 1, muted: 1 };
  /* y = f(x) for a curve: its expression, or straight lines between its data points */
  V.curveFn = function (c) {
    if (c.data) {
      var d = c.data.slice().sort(function (p, q) { return p[0] - q[0]; });
      return function (x) {
        if (!d.length || x < d[0][0] || x > d[d.length - 1][0]) return NaN;
        for (var i = 1; i < d.length; i++) if (x <= d[i][0]) { var t = (x - d[i - 1][0]) / ((d[i][0] - d[i - 1][0]) || 1); return d[i - 1][1] + t * (d[i][1] - d[i - 1][1]); }
        return d[d.length - 1][1];
      };
    }
    try { return V.compile(c.fn); } catch (e) { return function () { return NaN; }; }
  };
  V.plot = function (s) {
    /* a y-axis title gets its own band above the plot area, clear of the top tick label */
    /* s._legOut (internal): a second pass that keeps the legend outside the plot, in a band above it */
    var legOut = s._legOut || 0;
    var W = 640, H = 360 + legOut, L = 58, R = 22, T = (s.ylabel ? 36 : 20) + legOut, B = 46;
    var xr = s.x || [-5, 5], yr = s.y || [-1, 1];
    var sx = function (x) { return L + (x - xr[0]) / (xr[1] - xr[0]) * (W - L - R); };
    var sy = function (y) { return H - B - (y - yr[0]) / (yr[1] - yr[0]) * (H - T - B); };
    var sxInv = function (px) { return xr[0] + (px - L) / (W - L - R) * (xr[1] - xr[0]); };
    var x0 = xr[0] <= 0 && xr[1] >= 0 ? sx(0) : L, y0 = yr[0] <= 0 && yr[1] >= 0 ? sy(0) : H - B;
    var tx = (s.ticks && s.ticks.x) || niceTicks(xr[0], xr[1], 6), ty = (s.ticks && s.ticks.y) || niceTicks(yr[0], yr[1], 5);
    /* "axes": "zero" draws the axes through 0, "edge" along the left and bottom of the plot; by default they go
       through 0 unless a curve, point or scatter mark would run through that axis's tick numbers (a bell curve
       centred at 0 under the y numbers), and then that axis moves to the edge */
    if (s.axes === 'edge') { x0 = L; y0 = H - B; }
    else if (s.axes !== 'zero' && (x0 !== L || y0 !== H - B)) {
      var dataXY = [];
      (s.curves || []).forEach(function (c) {
        if (c.data) { c.data.forEach(function (p) { dataXY.push([sx(p[0]), sy(p[1])]); }); return; }
        var f = V.curveFn(c), a = c.from != null ? c.from : xr[0], b = c.to != null ? c.to : xr[1];
        for (var j = 0; j <= 160; j++) { var xv = a + (b - a) * j / 160, yv = f(xv); if (isFinite(yv) && yv >= yr[0] && yv <= yr[1]) dataXY.push([sx(xv), sy(yv)]); }
      });
      (s.scatter || []).forEach(function (sc) { (sc.data || []).forEach(function (p) { dataXY.push([sx(p[0]), sy(p[1])]); }); });
      (s.points || []).forEach(function (p) { if (p.at) dataXY.push([sx(p.at[0]), sy(p.at[1])]); });
      var hit = function (b) { return dataXY.some(function (q) { return q[0] > b[0] - 3 && q[0] < b[2] + 3 && q[1] > b[1] - 3 && q[1] < b[3] + 3; }); };
      if (x0 !== L && ty.some(function (v) { return v !== 0 && hit([x0 - 11 - textW(fmt(v)), sy(v) - 10, x0 - 2, sy(v) + 8]); })) x0 = L;
      if (y0 !== H - B && tx.some(function (v) { var hw = textW(fmt(v)) / 2 + 2; return v !== 0 && hit([sx(v) - hw, y0 + 6, sx(v) + hw, y0 + 24]); })) y0 = H - B;
    }
    var clip = 'als-clip-' + (++clipN);
    var pw = r1(W - L - R), ph = r1(H - T - B);
    var defs = '<clipPath id="' + clip + '"><rect x="' + L + '" y="' + T + '" width="' + pw + '" height="' + ph + '"/></clipPath>';
    var curveClips = [];
    (s.curves || []).forEach(function (_, k) {
      var cid = clip + '-c' + (k + 1);
      curveClips.push(cid);
      defs += '<clipPath id="' + cid + '"><rect class="ls-sweep-rect" x="' + L + '" y="' + T + '" width="' + pw + '" height="' + ph + '"/></clipPath>';
    });
    var out = svgOpen(W, H) + '<defs>' + defs + '</defs>';
    var auto = [['axes']];

    var ax = '';
    if (s.grid) {
      var gr = '';
      tx.forEach(function (v) { gr += '<line class="d-muted" stroke-width="1" opacity=".35" x1="' + r1(sx(v)) + '" y1="' + T + '" x2="' + r1(sx(v)) + '" y2="' + (H - B) + '"/>'; });
      ty.forEach(function (v) { gr += '<line class="d-muted" stroke-width="1" opacity=".35" x1="' + L + '" y1="' + r1(sy(v)) + '" x2="' + (W - R) + '" y2="' + r1(sy(v)) + '"/>'; });
      ax += '<g class="ls-fade-in">' + gr + '</g>';
    }
    ax += '<line class="d-line ls-draw-linear" stroke-width="1.5" x1="' + L + '" y1="' + r1(y0) + '" x2="' + (W - R) + '" y2="' + r1(y0) + '"/>';
    ax += '<line class="d-line ls-draw-linear" stroke-width="1.5" x1="' + r1(x0) + '" y1="' + (H - B) + '" x2="' + r1(x0) + '" y2="' + T + '"/>';
    var ticksOut = '', tickBoxes = []; // boxes of tick labels (and the axis lines), kept clear by area labels
    tx.forEach(function (v) {
      ticksOut += '<line class="d-line" stroke-width="1" x1="' + r1(sx(v)) + '" y1="' + r1(y0) + '" x2="' + r1(sx(v)) + '" y2="' + r1(y0 + 5) + '"/>';
      if (!(Math.abs(sx(v) - x0) < 3 && y0 !== H - B)) { // the number where the y axis crosses the x axis is left out (its line runs through it)
        ticksOut += text(sx(v), y0 + 19, fmt(v), 'd-text-muted d-tick');
        var hw = textW(fmt(v)) / 2 + 2; tickBoxes.push([sx(v) - hw, y0 + 4, sx(v) + hw, y0 + 24]);
      }
    });
    ty.forEach(function (v) {
      ticksOut += '<line class="d-line" stroke-width="1" x1="' + r1(x0 - 5) + '" y1="' + r1(sy(v)) + '" x2="' + r1(x0) + '" y2="' + r1(sy(v)) + '"/>';
      if (!(Math.abs(sy(v) - y0) < 3 && x0 !== L)) {
        ticksOut += text(x0 - 9, sy(v) + 4, fmt(v), 'd-text-muted d-tick', 'end');
        tickBoxes.push([x0 - 11 - textW(fmt(v)), sy(v) - 10, x0 + 2, sy(v) + 8]);
      }
    });
    if (s.xlabel) ticksOut += text(W - R, H - 8, s.xlabel, 'd-text-muted', 'end');
    if (s.ylabel) { var ytw = textW(s.ylabel) / 2 + 4; ticksOut += text(Math.max(ytw, Math.min(W - ytw, x0)), T - 18, s.ylabel, 'd-text-muted'); } // above the top of its axis
    ax += '<g class="ls-fade-in">' + ticksOut + '</g>';
    var tickMask = clip + '-m', mk = '<mask id="' + tickMask + '" maskUnits="userSpaceOnUse" x="0" y="0" width="' + W + '" height="' + H + '"><rect x="0" y="0" width="' + W + '" height="' + H + '" fill="#fff"/>';
    tickBoxes.forEach(function (q) { mk += '<rect x="' + r1(q[0] - 2) + '" y="' + r1(q[1] - 1) + '" width="' + r1(q[2] - q[0] + 4) + '" height="' + r1(q[3] - q[1] + 2) + '" fill="#000"/>'; });
    out = out.replace('</defs>', mk + '</mask></defs>');
    out += group('axes', ax);
    var curveXY = []; // drawn curve points (screen units), kept clear by point labels

    /* legend entries are placed once everything else is drawn: in the first corner of the plot where they cover
       no curve, point or label; if every corner is taken, outside the plot on the right (a second pass) */
    var legEntries = [];
    function legend(label, style, dash) {
      if (!label) return '';
      legEntries.push({ label: label, style: style, dash: dash });
      return '\u0001L' + (legEntries.length - 1) + '\u0001';
    }
    function legendMark(e, lx, y) {
      if (e.shape === 'x') return '<path class="' + strokeCls(e.style) + '" stroke-width="2.5" d="M' + r1(lx + 6) + ' ' + (y - 9) + 'l9 9M' + r1(lx + 15) + ' ' + (y - 9) + 'l-9 9"/>';
      if (e.shape === 'dot') return '<circle class="' + solidCls(e.style) + '" cx="' + r1(lx + 11) + '" cy="' + (y - 4) + '" r="4.5"/>';
      return '<line class="' + strokeCls(e.style) + '" stroke-width="3"' + (e.dash ? ' stroke-dasharray="6 4"' : '') + ' x1="' + r1(lx) + '" y1="' + (y - 4) + '" x2="' + r1(lx + 22) + '" y2="' + (y - 4) + '"/>';
    }
    function placeLegend(svg) {
      if (!legEntries.length) return svg;
      var maxW = 0; legEntries.forEach(function (e) { maxW = Math.max(maxW, textW(e.label)); });
      var n = legEntries.length, boxW = maxW + 34, boxH = (n - 1) * 20 + 19;
      var pts = [], boxes = [];
      svg.replace(/<text class="([^"]*)" x="([-\d.]+)" y="([-\d.]+)" text-anchor="(\w+)"[^>]*>(.*?)<\/text>/g, function (m, c, x, y, an, t) {
        var w = textW(t.replace(/<[^>]+>|&[a-z#0-9]+;/g, 'x')); x = +x; y = +y;
        var x0 = an === 'end' ? x - w : an === 'middle' ? x - w / 2 : x;
        boxes.push([x0, y - 13, x0 + w, y + 4]);
      });
      /* a maths label sits in a 360-wide box; only its text counts, placed by its anchor class */
      svg.replace(/<foreignObject x="([-\d.]+)" y="([-\d.]+)" width="([-\d.]+)" height="([-\d.]+)">([\s\S]*?)<\/foreignObject>/g, function (m, x, y, w, h, body) {
        x = +x; y = +y; w = +w; h = +h;
        var an = (body.match(/ a-(start|middle|end)"/) || [])[1] || 'middle';
        var tw = Math.min(w, textW((body.match(/data-tex="([^"]*)"/g) || []).join(' ').replace(/data-tex=|"/g, '') + body.replace(/<span class="als-math"[\s\S]*?<\/span>|<[^>]+>/g, '')));
        var x0 = an === 'start' ? x : an === 'end' ? x + w - tw : x + (w - tw) / 2;
        boxes.push([x0, y + h * 0.2, x0 + tw, y + h * 0.8]);
      });
      svg.replace(/<circle [^>]*cx="([-\d.]+)" cy="([-\d.]+)"/g, function (m, x, y) { pts.push([+x, +y]); });
      svg.replace(/<path class="d-[a-z0-9]+" stroke-width="3"[^>]* d="([^"]+)"/g, function (m, d) {
        var nums = d.match(/-?[\d.]+/g) || [], prev = null;
        for (var i = 0; i + 1 < nums.length; i += 2) {
          var q = [+nums[i], +nums[i + 1]];
          if (prev) for (var k = 1; k <= 4; k++) pts.push([prev[0] + (q[0] - prev[0]) * k / 4, prev[1] + (q[1] - prev[1]) * k / 4]);
          else pts.push(q);
          prev = q;
        }
      });
      function free(x0, y0) {
        var x1 = x0 + boxW, y1 = y0 + boxH, m = 4;
        if (pts.some(function (q) { return q[0] > x0 - m && q[0] < x1 + m && q[1] > y0 - m && q[1] < y1 + m; })) return false;
        return !boxes.some(function (b) { return b[0] < x1 + m && b[2] > x0 - m && b[1] < y1 + m && b[3] > y0 - m; });
      }
      var xR = W - R - 14 - boxW + 4, xL = L + 14, yT = T + 2, yB = H - B - 8 - boxH;
      if (legOut) {
        /* above the plot: one row when the entries fit across, otherwise one entry per line */
        var rowW = 0; legEntries.forEach(function (e) { rowW += textW(e.label) + 48; });
        var oneRow = rowW - 18 <= W - L - R, cx = L;
        return svg.replace(/\u0001L(\d+)\u0001/g, function (m, k) {
          var e = legEntries[+k], x = oneRow ? cx : L, y = oneRow ? 16 : 16 + k * 20;
          if (oneRow) cx += textW(e.label) + 48;
          return legendMark(e, x, y) + text(x + 30, y, e.label, 'd-text d-halo', 'start');
        });
      }
      var spots = s.legend === 'left' ? [[xL, yT], [xR, yT], [xL, yB], [xR, yB]] : [[xR, yT], [xL, yT], [xR, yB], [xL, yB]];
      var at = null;
      for (var i = 0; i < spots.length; i++) if (free(spots[i][0], spots[i][1])) { at = spots[i]; break; }
      if (!at) return null; // the caller draws again with the legend outside
      return svg.replace(/\u0001L(\d+)\u0001/g, function (m, k) {
        var e = legEntries[+k], y = at[1] + 12 + k * 20;
        return legendMark(e, at[0], y) + text(at[0] + 30, y, e.label, 'd-text d-halo', 'start');
      });
    }

    var curveFn = {}, curveStyle = {}, areaOut = '', areaAuto = [], styleOf = [], usedStyle = {};
    /* every curve in a plot gets its own colour, so the legend can tell them apart: an authored style keeps its
       colour unless an earlier curve has it; the others take the cycle's colours not yet used */
    (s.curves || []).forEach(function (c, k) { if (c.style && !usedStyle[c.style]) { usedStyle[c.style] = 1; styleOf[k] = c.style; } });
    (s.curves || []).forEach(function (c, k) {
      if (styleOf[k]) return;
      var free = CYCLE.filter(function (x) { return !usedStyle[x]; })[0] || CYCLE[k % CYCLE.length];
      usedStyle[free] = 1; styleOf[k] = free;
    });
    (s.curves || []).forEach(function (c, k) {
      var id = c.id || 'c' + (k + 1);
      curveStyle[id] = styleOf[k];
      curveFn[id] = V.curveFn(c);
    });
    /* An area's label goes inside the region where a label-sized box fits (the roomiest spot); otherwise above the
       region with a short leader, clear of the curve over the label's width. Never at the baseline, where it
       would sit on the axis and the tick labels. */
    function areaLabel(label, a0, a1, top, bot, axisY, clampY) {
      var lw = textW(label) + 8, lh = 22, N = 80, cols = [];
      for (var j = 0; j <= N; j++) {
        var xv = a0 + (a1 - a0) * j / N, yt = top(xv), yb = bot ? bot(xv) : axisY;
        if (!isFinite(yt)) yt = axisY; if (!isFinite(yb)) yb = axisY;
        var p1 = sy(clampY(yt)), p2 = sy(clampY(yb));
        cols.push({ x: sx(xv), t: Math.min(p1, p2), b: Math.max(p1, p2) });
      }
      var best = null, x0 = cols[0].x, x1 = cols[N].x;
      cols.forEach(function (c0) {
        var lo = c0.x - lw / 2, hi = c0.x + lw / 2;
        if (lo < x0 || hi > x1) return;
        var t = -Infinity, b = Infinity;
        cols.forEach(function (c) { if (c.x >= lo && c.x <= hi) { t = Math.max(t, c.t); b = Math.min(b, c.b); } });
        var slack = b - t - lh - 6, cy = (t + b) / 2;
        var hitsTick = tickBoxes.some(function (q) { return lo < q[2] && hi > q[0] && cy - lh / 2 < q[3] && cy + lh / 2 > q[1]; });
        if (slack >= 0 && !hitsTick && (!best || slack > best.slack)) best = { x: c0.x, y: cy, slack: slack };
      });
      if (best) return text(best.x, best.y + 5, label, 'd-text d-halo');
      var mid = cols[N >> 1], lx = Math.max(L + lw / 2, Math.min(W - R - lw / 2, mid.x)), clear = mid.t;
      for (var k = 0; k <= 24; k++) {
        var xv2 = sxInv(lx - lw / 2 + lw * k / 24), yv = top(xv2);
        if (isFinite(yv)) clear = Math.min(clear, sy(clampY(yv)));
      }
      var base = Math.max(T + 14, clear - 14), boxBottom = base + 5;
      var lead = mid.t - boxBottom > 8 ? '<line class="d-muted" stroke-width="1.2" x1="' + r1(mid.x) + '" y1="' + r1(mid.t - 2) + '" x2="' + r1(lx) + '" y2="' + r1(boxBottom + 2) + '"/>' : '';
      return lead + text(lx, base, label, 'd-text d-halo');
    }
    /* shaded areas: between a curve and the x-axis (or a second curve, `base`), from `from` to `to`; drawn under the curves */
    (s.areas || []).forEach(function (ar, k) {
      var id = ar.id || 'a' + (k + 1);
      var top = ar.fn ? V.curveFn({ fn: ar.fn }) : curveFn[ar.curve || Object.keys(curveFn)[0]];
      var bot = ar.base ? curveFn[ar.base] : null;
      if (!top) return;
      var a0 = Math.max(xr[0], ar.from != null ? +ar.from : xr[0]), a1 = Math.min(xr[1], ar.to != null ? +ar.to : xr[1]);
      if (!(a1 > a0)) return;
      var clampY = function (v) { return Math.max(yr[0], Math.min(yr[1], v)); };
      var axisY = yr[0] <= 0 && yr[1] >= 0 ? 0 : yr[0];
      var up = [], dn = [], N = 120;
      for (var j = 0; j <= N; j++) {
        var xv = a0 + (a1 - a0) * j / N, yt = top(xv), yb = bot ? bot(xv) : axisY;
        if (!isFinite(yt)) yt = axisY; if (!isFinite(yb)) yb = axisY;
        up.push(r1(sx(xv)) + ' ' + r1(sy(clampY(yt))));
        dn.unshift(r1(sx(xv)) + ' ' + r1(sy(clampY(yb))));
      }
      var tone = AREA_TONES[ar.tone] ? ar.tone : 'accent';
      var body = '<path class="d-area d-area-' + tone + '" d="M' + up.join(' L') + ' L' + dn.join(' L') + ' Z"/>';
      if (ar.label) body += '<g class="ls-fade-in">' + areaLabel(ar.label, a0, a1, top, bot, axisY, clampY) + '</g>';
      areaOut += group(id, body);
      areaAuto.push([id]);
    });
    out += areaOut;
    (s.curves || []).forEach(function (c, k) {
      var id = c.id || 'c' + (k + 1), style = styleOf[k], d = '', pen = false, pts = [];
      if (c.data) pts = c.data;
      else {
        var f = curveFn[id];
        var a = c.from != null ? c.from : xr[0], b = c.to != null ? c.to : xr[1], N = 240;
        for (var j = 0; j <= N; j++) { var xv = a + (b - a) * j / N; pts.push([xv, f(xv)]); }
      }
      var pad = (yr[1] - yr[0]) * 3;
      pts.forEach(function (p) {
        var ok = isFinite(p[1]) && p[1] > yr[0] - pad && p[1] < yr[1] + pad;
        if (!ok) { pen = false; return; }
        d += (pen ? 'L' : 'M') + r1(sx(p[0])) + ' ' + r1(sy(p[1])) + ' ';
        curveXY.push([sx(p[0]), sy(p[1])]);
        pen = true;
      });
      var leg = legend(c.label, style, c.dash);
      var body = '<path class="' + strokeCls(style) + '" stroke-width="3" stroke-linejoin="round" clip-path="url(#' + curveClips[k] + ')" mask="url(#' + tickMask + ')"' + (c.dash ? ' stroke-dasharray="7 5"' : '') + ' d="' + d.trim() + '"/>' +
        (leg ? '<g class="ls-fade-in">' + leg + '</g>' : '');
      out += '<g id="' + esc(id) + '" data-ls-sweep="' + esc(curveClips[k]) + '">' + body + '</g>';
      auto.push([id]);
    });
    auto = auto.concat(areaAuto);

    (s.scatter || []).forEach(function (sc, k) {
      var id = sc.id || 's' + (k + 1), style = sc.style || CYCLE[k % CYCLE.length], body = '';
      (sc.data || []).forEach(function (p) {
        var px = sx(p[0]), py = sy(p[1]);
        if (sc.shape === 'x') body += '<path class="' + strokeCls(style) + ' ls-pop" stroke-width="2.5" d="M' + r1(px - 4.5) + ' ' + r1(py - 4.5) + 'l9 9M' + r1(px + 4.5) + ' ' + r1(py - 4.5) + 'l-9 9"/>';
        else body += '<circle class="' + solidCls(style) + ' ls-pop" cx="' + r1(px) + '" cy="' + r1(py) + '" r="4.5"/>';
      });
      if (sc.label) {
        legEntries.push({ label: sc.label, style: style, shape: sc.shape === 'x' ? 'x' : 'dot' });
        body += '<g class="ls-fade-in">\u0001L' + (legEntries.length - 1) + '\u0001</g>';
      }
      out += group(id, body);
      auto.push([id]);
    });

    var last = [];
    (s.lines || []).forEach(function (ln, k) {
      var id = ln.id || 'l' + (k + 1), style = ln.style || 'muted', body;
      if (ln.x != null) {
        body = '<line class="' + strokeCls(style, 'muted') + ' ls-fade-in" stroke-width="1.5" stroke-dasharray="6 4" x1="' + r1(sx(ln.x)) + '" y1="' + (H - B) + '" x2="' + r1(sx(ln.x)) + '" y2="' + T + '"/>' +
          (ln.label ? '<g class="ls-fade-in">' + text(sx(ln.x) + 6, T + 12, ln.label, 'd-text-muted d-halo', 'start') + '</g>' : '');
      } else {
        body = '<line class="' + strokeCls(style, 'muted') + ' ls-fade-in" stroke-width="1.5" stroke-dasharray="6 4" x1="' + L + '" y1="' + r1(sy(ln.y)) + '" x2="' + (W - R) + '" y2="' + r1(sy(ln.y)) + '"/>' +
          (ln.label ? '<g class="ls-fade-in">' + text(L + 8, sy(ln.y) - 6, ln.label, 'd-text-muted d-halo', 'start') + '</g>' : '');
      }
      out += group(id, body); last.push(id);
    });
    var ptBoxes = [], dots = (s.points || []).map(function (p) { return [sx(p.at[0]), sy(p.at[1])]; }); // labels placed so far, and every point
    (s.points || []).forEach(function (p, k) {
      var id = p.id || 'p' + (k + 1), px = sx(p.at[0]), py = sy(p.at[1]), left = px > W - R - 110;
      var lab = '';
      if (p.label) {
        var lw = textW(p.label), spots = [[9, -9, 'start'], [-9, -9, 'end'], [9, 20, 'start'], [-9, 20, 'end']], pick = null;
        if (left) spots = [spots[1], spots[0], spots[3], spots[2]];
        /* the corner with the least in the way: the edge of the drawing, a tick number, a label placed for an
           earlier point or another point's dot count far more than a curve running under the label (its halo
           keeps it readable) */
        var best = Infinity;
        for (var q = 0; q < spots.length && best > 0; q++) {
          var o = spots[q], bx0 = o[2] === 'start' ? px + o[0] - 2 : px + o[0] - lw - 2, by = py + o[1];
          var box = [bx0, by - 13, bx0 + lw + 4, by + 4], cost = 0;
          if (box[0] < 0 || box[2] > W || box[1] < 0 || box[3] > H) cost += 1000;
          tickBoxes.forEach(function (t) { if (box[0] < t[2] && box[2] > t[0] && box[1] < t[3] && box[3] > t[1]) cost += 100; });
          ptBoxes.forEach(function (t) { if (box[0] < t[2] && box[2] > t[0] && box[1] < t[3] && box[3] > t[1]) cost += 100; });
          dots.forEach(function (d, j) { if (j !== k && d[0] + 5 > box[0] && d[0] - 5 < box[2] && d[1] + 5 > box[1] && d[1] - 5 < box[3]) cost += 50; });
          curveXY.forEach(function (c) { if (c[0] > box[0] && c[0] < box[2] && c[1] > box[1] && c[1] < box[3]) cost += 1; });
          if (cost < best) { best = cost; pick = o; }
        }
        var pb0 = pick[2] === 'start' ? px + pick[0] - 2 : px + pick[0] - lw - 2;
        ptBoxes.push([pb0, py + pick[1] - 13, pb0 + lw + 4, py + pick[1] + 4]);
        lab = '<g class="ls-fade-in">' + text(px + pick[0], py + pick[1], p.label, 'd-text-accent d-halo', pick[2]) + '</g>';
      }
      var body = '<circle class="' + solidCls(p.style) + ' ls-pop" cx="' + r1(px) + '" cy="' + r1(py) + '" r="5"/>' + lab;
      out += group(id, body); last.push(id);
    });
    (s.notes || []).forEach(function (n, k) {
      var id = n.id || 't' + (k + 1);
      out += group(id, '<g class="ls-fade-in">' + text(sx(n.at[0]), sy(n.at[1]), n.text, 'd-text d-halo', n.anchor || 'start') + '</g>'); last.push(id);
    });
    if (last.length) auto.push(last);
    var placed = placeLegend(out + '</svg>');
    if (placed == null) {
      var rw = 0; legEntries.forEach(function (e) { rw += textW(e.label) + 48; });
      return V.plot(Object.assign({}, s, { _legOut: rw - 18 <= W - L - R ? 26 : legEntries.length * 20 + 8 }));
    }
    return { svg: placed, auto: auto };
  };

  /* ---------------- flow: boxes and arrows with automatic layout ---------------- */
  function parseNode(n) {
    if (typeof n === 'string') { var k = n.indexOf(':'); return k < 0 ? { id: n.trim(), label: n.trim() } : { id: n.slice(0, k).trim(), label: n.slice(k + 1).trim() }; }
    return n;
  }
  function parseEdges(list) {
    var out = [];
    (list || []).forEach(function (e) {
      if (typeof e === 'string') {
        var k = e.indexOf(':'), label = k < 0 ? '' : e.slice(k + 1).trim(), chain = (k < 0 ? e : e.slice(0, k)).split('>').map(function (x) { return x.trim(); });
        for (var j = 0; j + 1 < chain.length; j++) out.push({ from: chain[j], to: chain[j + 1], label: j === chain.length - 2 ? label : '' });
      } else if (Array.isArray(e)) out.push({ from: e[0], to: e[1], label: e[2] || '' });
      else out.push(e);
    });
    return out;
  }
  V.parseNode = parseNode; V.parseEdges = parseEdges;

  function clipToBox(cx, cy, hw, hh, tx, ty, shape) {
    var dx = tx - cx, dy = ty - cy;
    if (!dx && !dy) return [cx, cy];
    if (shape === 'circle') { var len = Math.sqrt(dx * dx + dy * dy); return [cx + dx / len * hw, cy + dy / len * hw]; }
    var k = Math.min(dx ? hw / Math.abs(dx) : Infinity, dy ? hh / Math.abs(dy) : Infinity);
    return [cx + dx * k, cy + dy * k];
  }
  function nodeBox(n) {
    var shape = n.shape || 'box';
    if (shape === 'circle') { var rad = Math.max(24, Math.max(textW(n.label), textW(n.sub, GLYPH)) / 2 + 12); return { w: rad * 2, h: rad * 2 }; }
    return { w: Math.max(92, Math.max(textW(n.label), textW(n.sub, GLYPH)) + 34), h: n.sub ? 60 : 44 };
  }
  var NODE_STYLES = { accent: 1, accent2: 1, good: 1, bad: 1 };
  function drawNode(n, cx, cy, b) {
    var st = NODE_STYLES[n.style] ? n.style : '';
    var cls = st ? 'd-fill-' + st : 'd-fill', tcls = st ? 'd-text-' + st : 'd-text', shape = n.shape || 'box', body;
    if (shape === 'circle') body = '<circle class="' + cls + '" stroke-width="1.5" cx="' + r1(cx) + '" cy="' + r1(cy) + '" r="' + r1(b.w / 2) + '"/>';
    else body = '<rect class="' + cls + '" stroke-width="1.5" x="' + r1(cx - b.w / 2) + '" y="' + r1(cy - b.h / 2) + '" width="' + r1(b.w) + '" height="' + r1(b.h) + '" rx="' + (shape === 'pill' ? r1(b.h / 2) : 8) + '"/>';
    body += text(cx, cy + (n.sub ? -4 : 5), n.label, tcls);
    if (n.sub) body += text(cx, cy + 16, n.sub, 'd-text-muted');
    return body;
  }
  function arrow(x1, y1, x2, y2, style, label, curve) {
    var cls = strokeCls(style, 'line'), mk = 'als-arrow' + (style && STYLES[style] && style !== 'line' ? '-' + style : '');
    var body, mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
    if (curve) {
      var dx = x2 - x1, dy = y2 - y1, len = Math.sqrt(dx * dx + dy * dy) || 1, qx = mx - dy / len * curve, qy = my + dx / len * curve;
      body = '<path class="' + cls + ' ls-draw-linear" stroke-width="1.8" marker-end="url(#' + mk + ')" d="M' + r1(x1) + ' ' + r1(y1) + ' Q' + r1(qx) + ' ' + r1(qy) + ' ' + r1(x2) + ' ' + r1(y2) + '"/>';
      mx = (mx + qx) / 2; my = (my + qy) / 2;
    } else body = '<line class="' + cls + ' ls-draw-linear" stroke-width="1.8" marker-end="url(#' + mk + ')" x1="' + r1(x1) + '" y1="' + r1(y1) + '" x2="' + r1(x2) + '" y2="' + r1(y2) + '"/>';
    if (label) body += '<g class="ls-fade-in">' + text(mx, my - 6, label, 'd-text-muted d-halo') + '</g>';
    return body;
  }

  function orthoPath(pts, maxR) {
    var d = 'M' + r1(pts[0][0]) + ' ' + r1(pts[0][1]);
    for (var i = 1; i < pts.length - 1; i++) {
      var p0 = pts[i - 1], p1 = pts[i], p2 = pts[i + 1];
      var dx1 = p1[0] - p0[0], dy1 = p1[1] - p0[1], l1 = Math.sqrt(dx1 * dx1 + dy1 * dy1);
      var dx2 = p2[0] - p1[0], dy2 = p2[1] - p1[1], l2 = Math.sqrt(dx2 * dx2 + dy2 * dy2);
      var rad = Math.min(maxR, l1 / 2, l2 / 2);
      if (rad > 0.5) {
        d += ' L' + r1(p1[0] - dx1 / l1 * rad) + ' ' + r1(p1[1] - dy1 / l1 * rad) +
          ' Q' + r1(p1[0]) + ' ' + r1(p1[1]) + ' ' + r1(p1[0] + dx2 / l2 * rad) + ' ' + r1(p1[1] + dy2 / l2 * rad);
      } else {
        d += ' L' + r1(p1[0]) + ' ' + r1(p1[1]);
      }
    }
    var last = pts[pts.length - 1];
    return d + ' L' + r1(last[0]) + ' ' + r1(last[1]);
  }
  function wrapArrow(a, b, midY, style, label, W) {
    var cls = strokeCls(style, 'line'), mk = 'als-arrow' + (style && STYLES[style] && style !== 'line' ? '-' + style : '');
    var pts = [], hx1, hx2;
    if (a._ri === a._colLen - 1) {
      hx1 = a._x;
      pts.push([a._x, a._y + a._b.h / 2], [a._x, midY]);
    } else {
      hx1 = Math.min(W - 6, a._x + a._b.w / 2 + 12);
      pts.push([a._x + a._b.w / 2, a._y], [hx1, a._y], [hx1, midY]);
    }
    if (b._ri === 0) {
      hx2 = b._x;
      pts.push([b._x, midY], [b._x, b._y - b._b.h / 2 - 3]);
    } else {
      hx2 = Math.max(6, b._x - b._b.w / 2 - 12);
      pts.push([hx2, midY], [hx2, b._y], [b._x - b._b.w / 2 - 3, b._y]);
    }
    var body = '<path class="' + cls + ' ls-draw-linear" stroke-width="1.8" marker-end="url(#' + mk + ')" d="' + orthoPath(pts, 10) + '"/>';
    if (label) body += '<g class="ls-fade-in">' + text((hx1 + hx2) / 2, midY - 6, label, 'd-text-muted d-halo') + '</g>';
    return body;
  }
  function balanceCols(colMain, gapMain, pad, maxW) {
    var C = colMain.length, pref = [0], i, j, r;
    for (i = 0; i < C; i++) pref.push(pref[i] + colMain[i]);
    function rowW(a, b) { return pad * 2 + (pref[b] - pref[a]) + (b - a - 1) * gapMain; }
    var K = 1, cur = pad * 2 + colMain[0];
    for (i = 1; i < C; i++) {
      if (cur + gapMain + colMain[i] <= maxW) cur += gapMain + colMain[i];
      else { K++; cur = pad * 2 + colMain[i]; }
    }
    var avg = (pad * 2 * K + pref[C] + (C - K) * gapMain) / K;
    var dp = [], prev = [];
    for (r = 0; r <= K; r++) {
      dp[r] = []; prev[r] = [];
      for (j = 0; j <= C; j++) { dp[r][j] = Infinity; prev[r][j] = 0; }
    }
    dp[0][0] = 0;
    for (r = 1; r <= K; r++) {
      for (j = r; j <= C; j++) {
        for (i = j - 1; i >= r - 1; i--) {
          if (dp[r - 1][i] === Infinity) continue;
          var w = rowW(i, j);
          if (j - i > 1 && w > maxW) break;
          var diff = w - avg, cost = dp[r - 1][i] + diff * diff;
          if (cost < dp[r][j]) { dp[r][j] = cost; prev[r][j] = i; }
        }
      }
    }
    var bands = [], end = C;
    for (r = K; r >= 1; r--) {
      var start = prev[r][end];
      bands.unshift({ lo: start, hi: end, w: rowW(start, end) });
      end = start;
    }
    return bands;
  }

  V.flow = function (s) {
    var nodes = (s.nodes || []).map(parseNode), edges = parseEdges(s.edges), byId = {}, down = s.dir === 'down';
    nodes.forEach(function (n) { byId[n.id] = n; n._b = nodeBox(n); });
    edges = edges.filter(function (e) { return byId[e.from] && byId[e.to]; });
    // back edges (cycles) are found by depth-first search and left out of the layering
    var state = {}, outs = {};
    nodes.forEach(function (n) { outs[n.id] = []; });
    edges.forEach(function (e) { outs[e.from].push(e); });
    (function () {
      function visit(id) { state[id] = 1; outs[id].forEach(function (e) { if (state[e.to] === 1) e.back = true; else if (!state[e.to]) visit(e.to); }); state[id] = 2; }
      nodes.forEach(function (n) { if (!state[n.id]) visit(n.id); });
    })();
    var layer = {};
    nodes.forEach(function (n) { layer[n.id] = 0; });
    for (var pass = 0; pass < nodes.length; pass++) {
      var moved = false;
      edges.forEach(function (e) { if (!e.back && e.from !== e.to && layer[e.to] < layer[e.from] + 1) { layer[e.to] = layer[e.from] + 1; moved = true; } });
      if (!moved) break;
    }
    var cols = [];
    nodes.forEach(function (n) {
      if (n.at) { layer[n.id] = n.at[0]; }
      (cols[layer[n.id]] = cols[layer[n.id]] || []).push(n);
    });
    for (var c = 0; c < cols.length; c++) cols[c] = cols[c] || [];
    cols.forEach(function (col) { col.sort(function (a, b) { return (a.at ? a.at[1] : 1e6) - (b.at ? b.at[1] : 1e6); }); });
    /* a left-to-right flow with a feedback loop that would not fit across runs top to bottom: wrapping it into
       rows would send the loop's edges across the rows */
    if (!down && !s.dir && s.shape !== 'cycle' && !nodes.some(function (n) { return n.at; }) && edges.some(function (e) { return e.back; })) {
      var estW = 36;
      cols.forEach(function (col) { var m = 92; col.forEach(function (n) { m = Math.max(m, n._b.w); }); estW += m + 78; });
      if (estW - 78 > 800) down = true;
    }
    var maxW = 0, maxH = 0, maxN = 0;
    nodes.forEach(function (n) { maxW = Math.max(maxW, n._b.w); maxH = Math.max(maxH, n._b.h); });
    cols.forEach(function (col) { maxN = Math.max(maxN, col.length); });
    var hasLabels = edges.some(function (e) { return e.label; });
    var gapMain = down ? 46 : (hasLabels ? 78 : 56), gapCross = down ? 28 : 22, pad = 18;
    /* left-to-right: a label on an edge to the next column needs that gap (up to 120) so it clears both boxes */
    if (!down) edges.forEach(function (e) {
      if (!e.label || Math.abs(layer[e.to] - layer[e.from]) !== 1) return;
      /* a longer label is wrapped, so the gap needs only its longest word (up to 170) */
      var word = 0; String(e.label).split(/\s+/).forEach(function (w) { word = Math.max(word, textW(w, GLYPH)); });
      gapMain = Math.max(gapMain, Math.min(textW(e.label, GLYPH) + 30, Math.max(120, Math.min(170, word + 40))));
    });
    /* top-to-bottom flows: a labelled edge between two nodes of one layer runs sideways, so leave room for its label */
    if (down) edges.forEach(function (e) {
      if (e.label && e.from !== e.to && layer[e.from] === layer[e.to]) gapCross = Math.max(gapCross, textW(e.label, GLYPH) + 16 + (byId[e.from]._b.w + byId[e.to]._b.w) / 2 - maxW);
    });
    /* left-to-right flows: a labelled edge inside one column runs up or down, so leave a label's height between rows */
    else if (edges.some(function (e) { return e.label && e.from !== e.to && layer[e.from] === layer[e.to]; })) gapCross = Math.max(gapCross, 46);
    var cellCross = (down ? maxW : maxH) + gapCross;
    var colMain = cols.map(function (col) {
      var m = down ? 44 : 92;
      col.forEach(function (n) { m = Math.max(m, down ? n._b.h : n._b.w); });
      return m;
    });
    var colPos = [], pos = pad;
    colMain.forEach(function (m, ci) { colPos[ci] = pos + m / 2; pos += m + gapMain; });
    var mainLen = cols.length ? pos - gapMain + pad : pad * 2;
    var crossLen = maxN * cellCross - gapCross + pad * 2;
    var hasManual = nodes.some(function (n) { return !!n.at; });
    var MAX_W = 800, isCycle = s.shape === 'cycle' && nodes.length > 2;
    var wrapped = !isCycle && !down && !hasManual && cols.length > 1 && mainLen > MAX_W; // a cycle never wraps
    var W, H, bands = null, gapRow = hasLabels ? 56 : 44;
    if (wrapped) {
      bands = balanceCols(colMain, gapMain, pad, MAX_W);
      W = 0;
      var y = pad;
      bands.forEach(function (bd, bi) {
        W = Math.max(W, bd.w);
        var bMaxN = 1, bMaxH = 44;
        for (var ci = bd.lo; ci < bd.hi; ci++) {
          bMaxN = Math.max(bMaxN, cols[ci].length);
          cols[ci].forEach(function (n) { bMaxH = Math.max(bMaxH, n._b.h); });
        }
        var bCell = bMaxH + gapCross, bH = bMaxN * bCell - gapCross;
        bd.top = y; bd.bot = y + bH;
        var cx = pad;
        for (var ci2 = bd.lo; ci2 < bd.hi; ci2++) {
          var col = cols[ci2], colMid = cx + colMain[ci2] / 2;
          col.forEach(function (n, ri) {
            n._x = colMid;
            n._y = y + (bH - (col.length * bCell - gapCross)) / 2 + ri * bCell + bMaxH / 2;
            n._band = bi; n._ri = ri; n._colLen = col.length;
          });
          cx += colMain[ci2] + gapMain;
        }
        y += bH + gapRow;
      });
      H = y - gapRow + pad;
    } else if (isCycle) {
      /* a cycle: nodes on a circle, clockwise from 12 o'clock, in the order given */
      var labW = 0;
      edges.forEach(function (e) { if (e.label) labW = Math.max(labW, textW(e.label, GLYPH)); });
      /* an ellipse: across, room for the widest box and an edge label between neighbours; down, only for box
         heights and a label row (boxes are wider than tall), so the loop fits a slide above its caption */
      var nN = nodes.length, chord = 2 * Math.sin(Math.PI / nN), gap = Math.max(34, labW ? labW + 36 : 0);
      var Rx = Math.max(90, (maxW + gap) / chord);
      var Ry = nN < 4 ? Rx : Math.max(70, (maxH + 56) / chord, Rx * 0.55); // a triangle keeps its circle
      nodes.forEach(function (n, k) {
        var ang = -Math.PI / 2 + k * 2 * Math.PI / nN;
        n._x = Math.cos(ang) * Rx; n._y = Math.sin(ang) * Ry;
      });
      var minX = Infinity, minY = Infinity, mxX = -Infinity, mxY = -Infinity;
      nodes.forEach(function (n) { minX = Math.min(minX, n._x - n._b.w / 2); mxX = Math.max(mxX, n._x + n._b.w / 2); minY = Math.min(minY, n._y - n._b.h / 2); mxY = Math.max(mxY, n._y + n._b.h / 2); });
      nodes.forEach(function (n) { n._x += pad - minX; n._y += pad - minY; });
      W = mxX - minX + pad * 2; H = mxY - minY + pad * 2;
      var cx0 = pad - minX, cy0 = pad - minY;
      edges.forEach(function (e) { if (e.curve == null) e._bulge = { x: cx0, y: cy0 }; });
    } else {
      /* a node with "at": [col, row] sits on that row, even alone in its column (rows may be fractional: 0.5) */
      var maxRow = maxN - 1;
      if (hasManual) nodes.forEach(function (n) { if (n.at && isFinite(+n.at[1])) maxRow = Math.max(maxRow, +n.at[1]); });
      if (hasManual) crossLen = (maxRow + 1) * cellCross - gapCross + pad * 2;
      cols.forEach(function (col, ci) {
        var used = {};
        col.forEach(function (n) { if (n.at && isFinite(+n.at[1])) used[+n.at[1]] = 1; });
        var free = 0;
        col.forEach(function (n, ri) {
          var m = colPos[ci], x;
          if (hasManual) {
            var row = n.at && isFinite(+n.at[1]) ? +n.at[1] : null;
            if (row == null) { while (used[free]) free++; row = free; used[free] = 1; }
            x = pad + row * cellCross + (down ? maxW : maxH) / 2;
          } else x = pad + (crossLen - pad * 2 - (col.length * cellCross - gapCross)) / 2 + ri * cellCross + (down ? maxW : maxH) / 2;
          n._x = down ? x : m; n._y = down ? m : x;
        });
      });
      W = down ? crossLen : mainLen; H = down ? mainLen : crossLen;
    }
    var out = '', order = [];
    /* everything an edge draws (bends and labels) widens the drawing, so nothing is clipped by the viewBox */
    var ext = { x0: 0, y0: 0, x1: W, y1: H };
    function grow(x, y) { ext.x0 = Math.min(ext.x0, x); ext.y0 = Math.min(ext.y0, y); ext.x1 = Math.max(ext.x1, x); ext.y1 = Math.max(ext.y1, y); }
    var pairSeen = {}, chanEdges = {};
    if (wrapped) {
      edges.forEach(function (e) {
        var a = byId[e.from], b = byId[e.to];
        if (e.curve == null && b._band === a._band + 1 && a._x > b._x) {
          e._wrap = true;
          (chanEdges[a._band] = chanEdges[a._band] || []).push(e);
        }
      });
    }
    function hitsBox(x1, y1, x2, y2, m) {
      var dx = x2 - x1, dy = y2 - y1, l2 = dx * dx + dy * dy;
      if (!l2) return false;
      var t = Math.max(0, Math.min(1, ((m._x - x1) * dx + (m._y - y1) * dy) / l2));
      if (t <= 0.05 || t >= 0.95) return false;
      var px = x1 + t * dx, py = y1 + t * dy;
      return Math.abs(px - m._x) < m._b.w / 2 + 10 && Math.abs(py - m._y) < m._b.h / 2 + 10;
    }
    /* does the edge p1 -> p2 (a quadratic bow of `curve`, as arrow() draws it) pass through a box that is not
       one of its ends? Sampled along the curve, with a small margin round each box. */
    function edgeHits(p1, p2, curve, a, b) {
      var mx = (p1[0] + p2[0]) / 2, my = (p1[1] + p2[1]) / 2, dx = p2[0] - p1[0], dy = p2[1] - p1[1], len = Math.sqrt(dx * dx + dy * dy) || 1;
      var qx = mx - dy / len * (curve || 0), qy = my + dx / len * (curve || 0);
      for (var k = 1; k < 24; k++) {
        var t = k / 24, u = 1 - t, x = u * u * p1[0] + 2 * u * t * qx + t * t * p2[0], y = u * u * p1[1] + 2 * u * t * qy + t * t * p2[1];
        for (var j = 0; j < nodes.length; j++) {
          var m = nodes[j];
          if (m === a || m === b) continue;
          if (Math.abs(x - m._x) < m._b.w / 2 + 6 && Math.abs(y - m._y) < m._b.h / 2 + 6) return true;
        }
      }
      return false;
    }
    /* ---- edge labels: placed clear of every box and of labels already placed ---- */
    var placed = [];
    function boxFree(x0, y0, x1, y1) {
      for (var j = 0; j < nodes.length; j++) {
        var m = nodes[j];
        if (x0 < m._x + m._b.w / 2 + 3 && x1 > m._x - m._b.w / 2 - 3 && y0 < m._y + m._b.h / 2 + 3 && y1 > m._y - m._b.h / 2 - 3) return false;
      }
      for (var k = 0; k < placed.length; k++) { var q = placed[k]; if (x0 < q[2] && x1 > q[0] && y0 < q[3] && y1 > q[1]) return false; }
      return true;
    }
    /* wrapped only at spaces outside maths: "$f_{out}(1 - f_{out})$" is one word, typeset whole */
    function wrapLines(label, maxW) {
      var words = String(label).match(/(?:\$[^$]*\$|[^\s$])+|\$[^$]*$/g) || [], lines = [], cur = '';
      words.forEach(function (w) { var t = cur ? cur + ' ' + w : w; if (cur && textW(t, GLYPH) > maxW) { lines.push(cur); cur = w; } else cur = t; });
      if (cur) lines.push(cur);
      return lines;
    }
    function labelSvg(lines, x, yTop, anchor) {
      var out = '';
      lines.forEach(function (ln, i) { out += text(x, yTop + 12 + i * 16, ln, 'd-text-muted d-halo', anchor || 'middle'); });
      return '<g class="ls-fade-in">' + out + '</g>';
    }
    /* along the drawn edge (a quadratic bow of `curve`), above or below it, whole or wrapped: the first spot clear of
       boxes and other labels; the middle, above the line, if none is */
    var edgePts = []; // sampled points of every drawn edge: [x, y, edge, inner]
    function onPath(bx, owner) {
      for (var k = 0; k < edgePts.length; k++) {
        var q = edgePts[k];
        if (q[2] === owner && !q[3]) continue;
        if (q[0] > bx[0] && q[0] < bx[2] && q[1] > bx[1] && q[1] < bx[3]) return true;
      }
      return false;
    }
    function edgeLabel(label, p1, p2, curve, owner) {
      if (!label) return '';
      var mx = (p1[0] + p2[0]) / 2, my = (p1[1] + p2[1]) / 2, dx = p2[0] - p1[0], dy = p2[1] - p1[1], len = Math.sqrt(dx * dx + dy * dy) || 1;
      var qx = mx - dy / len * (curve || 0), qy = my + dx / len * (curve || 0), full = textW(label, GLYPH);
      var widths = [full]; [140, 100, 70].forEach(function (w) { if (w < full) widths.push(w); });
      /* a label never sits on a line: other edges, and the inner part of its own (its ends run into the boxes).
         When no spot is clear, the one with the least in its way: a box or label counts far more than a line. */
      var cost = function (bx) {
        var c = 0, j, k;
        for (j = 0; j < nodes.length; j++) { var m = nodes[j]; if (bx[0] < m._x + m._b.w / 2 + 3 && bx[2] > m._x - m._b.w / 2 - 3 && bx[1] < m._y + m._b.h / 2 + 3 && bx[3] > m._y - m._b.h / 2 - 3) c += 100; }
        for (k = 0; k < placed.length; k++) { var q = placed[k]; if (bx[0] < q[2] && bx[2] > q[0] && bx[1] < q[3] && bx[3] > q[1]) c += 100; }
        for (k = 0; k < edgePts.length; k++) { var e2 = edgePts[k]; if ((e2[2] !== owner || e2[3]) && e2[0] > bx[0] && e2[0] < bx[2] && e2[1] > bx[1] && e2[1] < bx[3]) c += 1; }
        return c;
      };
      var first = null, best = Infinity;
      for (var wi = 0; wi < widths.length; wi++) {
        var lines = wrapLines(label, widths[wi]), lw = 0;
        lines.forEach(function (ln) { lw = Math.max(lw, textW(ln, GLYPH)); });
        var lh = lines.length * 16;
        var ts = [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8];
        for (var ti = 0; ti < ts.length; ti++) {
          var t = ts[ti], u = 1 - t, x = u * u * p1[0] + 2 * u * t * qx + t * t * p2[0], y = u * u * p1[1] + 2 * u * t * qy + t * t * p2[1];
          var spots = [[x, y - 6 - lh], [x, y + 6], [x + lw / 2 + 8, y - lh / 2], [x - lw / 2 - 8, y - lh / 2]];
          if (Math.abs(dy) > Math.abs(dx)) spots = [spots[2], spots[3], spots[0], spots[1]];
          for (var si = 0; si < spots.length; si++) {
            var cx = spots[si][0], top = spots[si][1], bx = [cx - lw / 2 - 3, top, cx + lw / 2 + 3, top + lh];
            var cs = cost(bx);
            if (cs < best) { best = cs; first = { lines: lines, cx: cx, top: top, b: bx }; }
            if (!cs) { wi = widths.length; ti = ts.length; break; }
          }
        }
      }
      placed.push(first.b); grow(first.b[0], first.b[1]); grow(first.b[2], first.b[3]);
      return labelSvg(first.lines, first.cx, first.top);
    }
    /* ---- back edges that go around: a lane beside the layers, on the side where the path meets no box ---- */
    function M(n) { return down ? n._y : n._x; }
    function C(n) { return down ? n._x : n._y; }
    function hM(n) { return (down ? n._b.h : n._b.w) / 2; }
    function hC(n) { return (down ? n._b.w : n._b.h) / 2; }
    function XY(m, c) { return down ? [c, m] : [m, c]; }
    function layerHalf(id) { var h = 0; nodes.forEach(function (n) { if (layer[n.id] === layer[id]) h = Math.max(h, hM(n)); }); return h; }
    function outermost(n, side) { return !nodes.some(function (m) { return m !== n && layer[m.id] === layer[n.id] && side * (C(m) - C(n)) > 0; }); }
    var lanes = { '1': 0, '-1': 0 }, routes = [];
    function pathClear(pts, a, b) {
      for (var i = 0; i + 1 < pts.length; i++) for (var k = 0; k <= 16; k++) {
        var x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k / 16, y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k / 16;
        for (var j = 0; j < nodes.length; j++) {
          var m = nodes[j];
          if (m === a || m === b) continue;
          if (Math.abs(x - m._x) < m._b.w / 2 + 4 && Math.abs(y - m._y) < m._b.h / 2 + 4) return false;
        }
      }
      return true;
    }
    function lanePath(a, b, side) {
      var lo = Math.min(M(a), M(b)), hi = Math.max(M(a), M(b)), far = side > 0 ? -Infinity : Infinity;
      nodes.forEach(function (m) { if (M(m) >= lo - hM(m) - 1 && M(m) <= hi + hM(m) + 1) far = side > 0 ? Math.max(far, C(m) + hC(m)) : Math.min(far, C(m) - hC(m)); });
      var off = far + side * (20 + 16 * lanes[side]), dir = M(a) >= M(b) ? 1 : -1, pts = [];
      if (outermost(a, side)) pts.push(XY(M(a), C(a) + side * hC(a)), XY(M(a), off));
      else { var mA = M(a) + dir * (layerHalf(a.id) + gapMain / 2); pts.push(XY(M(a) + dir * hM(a), C(a)), XY(mA, C(a)), XY(mA, off)); }
      if (outermost(b, side)) pts.push(XY(M(b), off), XY(M(b), C(b) + side * (hC(b) + 3)));
      else { var mB = M(b) - dir * (layerHalf(b.id) + gapMain / 2); pts.push(XY(mB, off), XY(mB, C(b)), XY(M(b) - dir * (hM(b) + 3), C(b))); }
      return { pts: pts, off: off, side: side };
    }
    edges.forEach(function (e) {
      var a = byId[e.from], b = byId[e.to], rev = e.to + '>' + e.from;
      if (e._wrap) {
        var list = chanEdges[a._band], idx = list.indexOf(e);
        var stepY = Math.min(12, Math.floor((gapRow - 20) / Math.max(1, list.length)));
        var midY = (bands[a._band].bot + bands[a._band + 1].top) / 2 + (idx - (list.length - 1) / 2) * stepY;
        pairSeen[e.from + '>' + e.to] = 1;
        e._svg = group(e.from + '>' + e.to, wrapArrow(a, b, midY, e.style, e.label, W));
        return;
      }
      /* routed: a back edge that spans more than one layer or would cross a box; in a downward flow also a back edge
         to the layer just above, whose curve would sit on the forward arrow in the short gap between rows */
      var bowHits = function () {
        var q1 = clipToBox(a._x, a._y, a._b.w / 2, a._b.h / 2, b._x, b._y, a.shape), q2 = clipToBox(b._x, b._y, b._b.w / 2 + 3, b._b.h / 2 + 3, a._x, a._y, b.shape);
        return edgeHits(q1, q2, 34, a, b) && edgeHits(q1, q2, -34, a, b);
      };
      /* an author's curve that meets a box at every size, on both sides, is replaced by a lane */
      var curveBlocked = function () {
        var q1 = clipToBox(a._x, a._y, a._b.w / 2, a._b.h / 2, b._x, b._y, a.shape), q2 = clipToBox(b._x, b._y, b._b.w / 2 + 3, b._b.h / 2 + 3, a._x, a._y, b.shape);
        var mags = [Math.abs(+e.curve), 56, 84, 120, 170];
        for (var i = 0; i < mags.length; i++) if (!edgeHits(q1, q2, mags[i], a, b) || !edgeHits(q1, q2, -mags[i], a, b)) return false;
        return true;
      };
      if (!wrapped && s.shape !== 'cycle' && e.from !== e.to && ((e.curve == null && (e.back || pairSeen[rev]) && (Math.abs(layer[e.to] - layer[e.from]) > 1 || (down && layer[e.to] !== layer[e.from]) || nodes.some(function (m) { return m !== a && m !== b && hitsBox(a._x, a._y, b._x, b._y, m); }) || bowHits())) || (e.curve != null && +e.curve !== 0 && curveBlocked()))) {
        /* a back edge that would cross other boxes goes around the layers in a lane (below the row, or right of the
           column in a downward flow; the other side when that path would meet a box). It leaves and enters a box
           that is not the outermost of its layer through the gap between layers. */
        var score = function (sd) { var q = lanePath(a, b, sd); return { r: q, v: (pathClear(q.pts, a, b) ? 0 : 10) + (outermost(a, sd) ? 0 : 1) + (outermost(b, sd) ? 0 : 1) + (sd > 0 ? 0 : 0.5) }; };
        var sA = score(1), sB = score(-1), r = (sB.v < sA.v ? sB : sA).r;
        lanes[r.side]++;
        r.pts.forEach(function (q) { grow(q[0], q[1]); });
        routes.push({ e: e, a: a, b: b, r: r });
        pairSeen[e.from + '>' + e.to] = 1;
        return;
      }
      var curve = e.curve != null ? +e.curve : (e.back || pairSeen[rev] ? 34 : 0);
      if (e._bulge) {
        /* on a cycle, arrows bow outwards, away from the centre */
        var mxC = (a._x + b._x) / 2, myC = (a._y + b._y) / 2, ddx = b._x - a._x, ddy = b._y - a._y, ll = Math.sqrt(ddx * ddx + ddy * ddy) || 1;
        var side2 = (-ddy / ll) * (mxC - e._bulge.x) + (ddx / ll) * (myC - e._bulge.y);
        curve = (side2 >= 0 ? 1 : -1) * 26;
      }
      if (!curve && Math.abs(layer[e.to] - layer[e.from]) > 1) {
        var blocker = null;
        nodes.forEach(function (m) {
          if (blocker || m.id === a.id || m.id === b.id) return;
          if (hitsBox(a._x, a._y, b._x, b._y, m)) blocker = m;
        });
        if (blocker) {
          var side = down ? (a._x + b._x) / 2 - blocker._x : (a._y + b._y) / 2 - blocker._y;
          var halfBox = (down ? blocker._b.w : blocker._b.h) / 2;
          var mag = Math.max(48, Math.ceil((halfBox + 14 - Math.abs(side)) * 2));
          curve = (side >= 0 ? 1 : -1) * (down ? -mag : mag);
        }
      }
      pairSeen[e.from + '>' + e.to] = 1;
      var p1 = clipToBox(a._x, a._y, a._b.w / 2, a._b.h / 2, b._x, b._y, a.shape), p2 = clipToBox(b._x, b._y, b._b.w / 2 + 3, b._b.h / 2 + 3, a._x, a._y, b.shape);
      /* an author's "curve" is the size of the bow: positive bows away from the nearest other box, negative towards it */
      if (e.curve != null && curve && !e._bulge) {
        var emx = (p1[0] + p2[0]) / 2, emy = (p1[1] + p2[1]) / 2, edx = p2[0] - p1[0], edy = p2[1] - p1[1], el = Math.sqrt(edx * edx + edy * edy) || 1;
        var near = null, nd = Infinity;
        nodes.forEach(function (m) { if (m === a || m === b) return; var d = Math.hypot(m._x - emx, m._y - emy); if (d < nd) { nd = d; near = m; } });
        if (near) {
          var toward = (-edy / el) * (near._x - emx) + (edx / el) * (near._y - emy); // > 0: the box is on the positive side
          var mag = Math.abs(curve), away = toward > 0 ? -1 : 1;
          curve = (curve > 0 ? away : -away) * mag;
        }
      }
      /* an edge never passes through a box that is not its end: try the other side, then deeper bows */
      if (curve !== 0 && e.curve != null && edgeHits(p1, p2, curve, a, b)) {
        var sg0 = curve < 0 ? -1 : 1, deeper = [56, 84, 120, 170].filter(function (m) { return m > Math.abs(curve); });
        var found = false;
        for (var di = 0; di < deeper.length && !found; di++) if (!edgeHits(p1, p2, sg0 * deeper[di], a, b)) { curve = sg0 * deeper[di]; found = true; }
        var both = [Math.abs(curve)].concat(deeper);
        for (var dj = 0; dj < both.length && !found; dj++) if (!edgeHits(p1, p2, -sg0 * both[dj], a, b)) { curve = -sg0 * both[dj]; found = true; }
      }
      if (e.curve == null && edgeHits(p1, p2, curve, a, b)) {
        var sgn = curve < 0 ? -1 : 1, tries = [], mags = [Math.abs(curve) || 34, 56, 84, 120, 170, 230];
        mags.forEach(function (mg) { tries.push(sgn * mg, -sgn * mg); });
        for (var ti = 0; ti < tries.length; ti++) if (!edgeHits(p1, p2, tries[ti], a, b)) { curve = tries[ti]; break; }
      }
      if (curve) {
        var cdx = p2[0] - p1[0], cdy = p2[1] - p1[1], cl = Math.sqrt(cdx * cdx + cdy * cdy) || 1;
        grow((p1[0] + p2[0]) / 2 - cdy / cl * curve / 2, (p1[1] + p2[1]) / 2 + cdx / cl * curve / 2);
      }
      e._pending = { p1: p1, p2: p2, curve: curve };
    });
    /* labels last, so each one can avoid every box, every edge and the labels placed before it */
    edges.forEach(function (e) {
      if (!e._pending) return;
      var q = e._pending, mx = (q.p1[0] + q.p2[0]) / 2, my = (q.p1[1] + q.p2[1]) / 2, dx = q.p2[0] - q.p1[0], dy = q.p2[1] - q.p1[1], len = Math.sqrt(dx * dx + dy * dy) || 1;
      var qx = mx - dy / len * (q.curve || 0), qy = my + dx / len * (q.curve || 0);
      for (var k = 1; k < 24; k++) {
        var t = k / 24, u = 1 - t;
        edgePts.push([u * u * q.p1[0] + 2 * u * t * qx + t * t * q.p2[0], u * u * q.p1[1] + 2 * u * t * qy + t * t * q.p2[1], e, k >= 3 && k <= 21]);
      }
    });
    routes.forEach(function (rt) {
      var pts = rt.r.pts;
      for (var i = 0; i + 1 < pts.length; i++) for (var k = 0; k < 12; k++) edgePts.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k / 12, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k / 12, rt.e, true]);
    });
    edges.forEach(function (e) {
      if (!e._pending) return;
      var q = e._pending;
      e._svg = group(e.from + '>' + e.to, arrow(q.p1[0], q.p1[1], q.p2[0], q.p2[1], e.style, null, q.curve) + edgeLabel(e.label, q.p1, q.p2, q.curve, e));
    });
    /* lane labels sit beyond the outermost lane on their side, one per lane, never across another lane */
    var outer = { '1': -Infinity, '-1': Infinity };
    routes.forEach(function (rt) { var sd = rt.r.side; outer[sd] = sd > 0 ? Math.max(outer[sd], rt.r.off) : Math.min(outer[sd], rt.r.off); });
    routes.forEach(function (rt) {
      var e = rt.e, r = rt.r, sd = r.side;
      var cls = strokeCls(e.style, 'line'), mk = 'als-arrow' + (e.style && STYLES[e.style] && e.style !== 'line' ? '-' + e.style : '');
      var body = '<path class="' + cls + ' ls-draw-linear" stroke-width="1.8" fill="none" marker-end="url(#' + mk + ')" d="' + orthoPath(r.pts, 10) + '"/>';
      if (e.label) {
        var lines = wrapLines(e.label, down ? 150 : 220), lw = 0; lines.forEach(function (ln) { lw = Math.max(lw, textW(ln, GLYPH)); });
        var lh = lines.length * 16, mid = (M(rt.a) + M(rt.b)) / 2, cx, top, anchor, bx;
        for (var tries = 0; tries < 12; tries++) {
          if (down) { cx = outer[sd] + sd * 8; top = mid - lh / 2 + tries * 18 * (tries % 2 ? 1 : -1); anchor = sd > 0 ? 'start' : 'end'; bx = sd > 0 ? [cx - 2, top, cx + lw + 3, top + lh] : [cx - lw - 3, top, cx + 2, top + lh]; }
          else { cx = mid + tries * 24 * (tries % 2 ? 1 : -1); top = sd > 0 ? outer[sd] + 6 : outer[sd] - 6 - lh; anchor = 'middle'; bx = [cx - lw / 2 - 3, top, cx + lw / 2 + 3, top + lh]; }
          if (boxFree(bx[0], bx[1], bx[2], bx[3]) && !onPath(bx, null)) break;
        }
        placed.push(bx); grow(bx[0], bx[1]); grow(bx[2], bx[3]);
        body += labelSvg(lines, cx, top, anchor);
      }
      e._svg = group(e.from + '>' + e.to, body);
    });
    edges.forEach(function (e) { out += e._svg; });
    var vx = ext.x0 < 0 ? Math.floor(ext.x0 - 6) : 0, vy = ext.y0 < 0 ? Math.floor(ext.y0 - 6) : 0;
    W = (ext.x1 > W ? Math.ceil(ext.x1 + 6) : W) - vx; H = (ext.y1 > H ? Math.ceil(ext.y1 + 6) : H) - vy;
    out = '<svg viewBox="' + vx + ' ' + vy + ' ' + r1(W) + ' ' + r1(H) + '" data-dir="' + (down ? 'down' : 'right') + '" xmlns="http://www.w3.org/2000/svg">' + out;
    /* one node per step with the edges that reach it; an edge back to a node shown earlier (a feedback loop)
       comes one step after its source, where the text usually turns to it (with the source on the last step) */
    var shown = {}, auto = [], later = [];
    cols.forEach(function (col) {
      col.forEach(function (n) {
        out += group(n.id, drawNode(n, n._x, n._y, n._b), 'ls-node-in');
        shown[n.id] = 1;
        var st = [n.id].concat(later), next = [];
        edges.forEach(function (e) {
          if (e._done || !shown[e.from] || !shown[e.to]) return;
          e._done = 1;
          if (e.from === n.id && e.to !== n.id) next.push(e.from + '>' + e.to); else st.push(e.from + '>' + e.to);
        });
        later = next;
        auto.push(st);
      });
    });
    if (later.length && auto.length) auto[auto.length - 1] = auto[auto.length - 1].concat(later);
    return { svg: out + '</svg>', auto: auto };
  };

  /* ---------------- tree ---------------- */
  V.treeNodes = function (root) {
    var list = [], n = 0;
    (function walk(t, parent, depth) {
      var node;
      if (typeof t === 'string') node = { label: t, kids: [] };
      else if (Array.isArray(t)) node = { label: String(t[0]), kids: t.slice(1) };
      else node = { label: t.label, id: t.id, style: t.style, sub: t.sub, kids: t.children || [] };
      n++; node.id = node.id || 'n' + n; node.parent = parent; node.depth = depth; node.children = [];
      list.push(node);
      if (parent) parent.children.push(node);
      node.kids.forEach(function (k) { walk(k, node, depth + 1); });
    })(root, null, 0);
    return list;
  };
  V.tree = function (s) {
    var list = V.treeNodes(s.root), slot = 0, maxD = 0, maxW = 0;
    list.forEach(function (n) { n._b = nodeBox({ label: n.label, sub: n.sub, shape: s.shape }); maxW = Math.max(maxW, n._b.w); maxD = Math.max(maxD, n.depth); });
    var cellW = maxW + 18, cellH = 84, pad = 16;
    (function place(n) {
      if (!n.children.length) { n._x = slot++; return; }
      n.children.forEach(place);
      n._x = (n.children[0]._x + n.children[n.children.length - 1]._x) / 2;
    })(list[0]);
    var W = Math.max(1, slot) * cellW + pad * 2, H = maxD * cellH + 58 + pad * 2, out = svgOpen(W, H), auto = [];
    list.forEach(function (n) { n._cx = pad + n._x * cellW + cellW / 2; n._cy = pad + 29 + n.depth * cellH; });
    list.forEach(function (n) {
      if (!n.parent) return;
      var p = n.parent, p1 = clipToBox(p._cx, p._cy, p._b.w / 2, p._b.h / 2, n._cx, n._cy, s.shape), p2 = clipToBox(n._cx, n._cy, n._b.w / 2, n._b.h / 2, p._cx, p._cy, s.shape);
      out += group(p.id + '>' + n.id, '<line class="d-line ls-draw-linear" stroke-width="1.6" x1="' + r1(p1[0]) + '" y1="' + r1(p1[1]) + '" x2="' + r1(p2[0]) + '" y2="' + r1(p2[1]) + '"/>');
    });
    list.forEach(function (n) {
      out += group(n.id, drawNode({ label: n.label, sub: n.sub, style: n.style, shape: s.shape }, n._cx, n._cy, n._b), 'ls-node-in');
      (auto[n.depth] = auto[n.depth] || []).push(n.id);
      if (n.parent) auto[n.depth].push(n.parent.id + '>' + n.id);
    });
    return { svg: out + '</svg>', auto: auto };
  };

  /* ---------------- bars ---------------- */
  V.bars = function (s) {
    var vals = s.values || [], labels = s.labels || [], n = vals.length, W = 640, H = 340, L = 50, R = 20, T = s.ylabel ? 42 : 28, B = 48;
    var top = s.max != null ? s.max : Math.max.apply(null, vals.concat([0])) || 1, ticks = niceTicks(0, top, 4);
    if (s.max == null) top = Math.max(top, ticks[ticks.length - 1] || top);
    var sy = function (v) { return H - B - Math.max(0, v) / top * (H - T - B); };
    var slot = (W - L - R) / Math.max(1, n), bw = Math.min(72, slot * 0.62), hi = {};
    (s.highlight || []).forEach(function (k) { hi[k] = 1; });
    var ax = '<line class="d-line ls-draw-linear" stroke-width="1.5" x1="' + L + '" y1="' + (H - B) + '" x2="' + (W - R) + '" y2="' + (H - B) + '"/>';
    var bTicks = '';
    ticks.forEach(function (v) {
      bTicks += '<line class="d-muted" stroke-width="1" opacity=".35" x1="' + L + '" y1="' + r1(sy(v)) + '" x2="' + (W - R) + '" y2="' + r1(sy(v)) + '"/>' + text(L - 8, sy(v) + 4, fmt(v), 'd-text-muted d-tick', 'end');
    });
    if (s.ylabel) { var bytw = textW(s.ylabel) / 2 + 4; bTicks += text(Math.max(bytw, L), T - 24, s.ylabel, 'd-text-muted'); } // in its own band, above the top of the axis
    ax += '<g class="ls-fade-in">' + bTicks + '</g>';
    var out = svgOpen(W, H) + group('axes', ax), auto = [['axes']];
    vals.forEach(function (v, k) {
      var cx = L + slot * (k + 0.5), y = sy(v), id = 'b' + (k + 1);
      if (v > 0 && H - B - y < 4) y = H - B - 4; // a small value still shows a bar (and its highlight)
      var body = '<rect class="' + (hi[k + 1] || !s.highlight ? 'd-fill-accent' : 'd-fill') + ' ls-grow-y" stroke-width="1.5" x="' + r1(cx - bw / 2) + '" y="' + r1(y) + '" width="' + r1(bw) + '" height="' + r1(H - B - y) + '" rx="3"/>' +
        '<g class="ls-fade-in">' + text(cx, y - 7, fmt(v) + (s.unit || ''), hi[k + 1] ? 'd-text-accent' : 'd-text') + text(cx, H - B + 19, labels[k] == null ? '' : labels[k], 'd-text-muted') + '</g>';
      out += group(id, body); auto.push([id]);
    });
    return { svg: out + '</svg>', auto: auto };
  };

  /* ---------------- layers: fully connected columns of units ---------------- */
  V.layers = function (s) {
    var layers = (s.layers || []).map(function (l) { return typeof l === 'number' ? { n: l } : l; });
    /* the units grow to hold their labels ("$x_1 = 1$"), up to a radius of 30; a longer label spills out of its
       circle and the render check reports it */
    var widest = 0;
    layers.forEach(function (l) { (l.nodes || []).forEach(function (n) { if (n != null) widest = Math.max(widest, textW(String(n))); }); });
    var cap = s.max || 6, rad = Math.max(15, Math.min(30, Math.ceil(widest / 2 + 5))), gapY = Math.max(44, 2 * rad + 14), colW = Math.max(120, 4 * rad + 40, 620 / Math.max(1, layers.length)), pad = 20;
    var maxShown = 0;
    layers.forEach(function (l) { l._k = Math.min(l.n, cap); l._cut = l.n > cap; maxShown = Math.max(maxShown, l._k); });
    var H = maxShown * gapY + pad * 2 + 34, W = layers.length * colW, out = svgOpen(W, H), auto = [];
    layers.forEach(function (l, i) {
      l._x = colW * (i + 0.5); l._ys = [];
      var y0 = pad + (maxShown * gapY - l._k * gapY) / 2 + gapY / 2;
      for (var k = 0; k < l._k; k++) l._ys.push(y0 + k * gapY);
    });
    for (var i = 0; i + 1 < layers.length; i++) {
      var a = layers[i], b = layers[i + 1], body = '';
      a._ys.forEach(function (ya, ka) { if (a._cut && ka === a._k - 2) return; b._ys.forEach(function (yb, kb) { if (b._cut && kb === b._k - 2) return;
        /* directional: a small arrowhead at the next layer; full-strength muted stroke (3:1 in both modes) */
        body += '<line class="d-muted ls-draw-linear" stroke-width="1.1" marker-end="url(#als-arrow-muted)" x1="' + r1(a._x + rad) + '" y1="' + r1(ya) + '" x2="' + r1(b._x - rad - 2) + '" y2="' + r1(yb) + '"/>'; }); });
      out += group('E' + (i + 1), body);
    }
    layers.forEach(function (l, i) {
      var body = '', cls = l.style === 'accent' ? 'd-fill-accent2' : 'd-fill-accent'; // units read as units, not as empty grey slots
      l._ys.forEach(function (y, k) {
        if (l._cut && k === l._k - 2) { body += text(l._x, y + 6, '⋮', 'd-text'); return; }
        body += '<circle class="' + cls + '" stroke-width="1.5" cx="' + r1(l._x) + '" cy="' + r1(y) + '" r="' + rad + '"/>';
        var idx = l._cut && k === l._k - 1 ? l.n - 1 : k;
        if (l.nodes && l.nodes[idx] != null) body += text(l._x, y + 4, l.nodes[idx], 'd-text-muted');
      });
      if (l.label) body += text(l._x, H - 22, l.label, 'd-text');
      if (l.sub || l._cut) body += text(l._x, H - 6, l.sub || T('{0} units', l.n), 'd-text-muted');
      out += group('L' + (i + 1), body, 'ls-node-in');
      auto.push(i ? ['E' + i, 'L' + (i + 1)] : ['L1']);
    });
    return { svg: out + '</svg>', auto: auto };
  };

  /* ---------------- grid: matrices, arrays, tables of cells, with optional row/col labels and heat shading ---------------- */
  V.gridList = function (s) {
    return s.grids || [{ id: '', cells: s.cells || [], label: s.label, style: s.style, op: s.op, rowLabels: s.rowLabels, colLabels: s.colLabels, heat: s.heat }];
  };
  /* a cell is drawn as written: a number in its shortest form (0.240 -> 0.24), a string exactly ("0.240"), so
     write numbers with trailing zeros as strings; heat shading reads numeric strings too */
  function cellNum(v) {
    if (typeof v === 'number') return v;
    var t = String(v == null ? '' : v).trim().replace(/^\u2212/, '-');
    return NUM_ONLY.test(t) && t.indexOf('%') < 0 ? parseFloat(t.replace(',', '.')) : NaN;
  }
  /* width of a cell or label: typeset maths puts space around relations and operators ("m = 1") */
  function cellW(v) {
    var t = String(v == null ? '' : v), w = textW(t, GLYPH);
    if (t.indexOf('$') > -1) (t.replace(/^[^$]*\$|\$[^$]*$/g, '').match(/[=<>+\-]|\\(?:le|ge|ne|approx|times|cdot|pm|to|in)\b/g) || []).forEach(function () { w += 7; });
    return w;
  }
  V.grid = function (s) {
    var grids = V.gridList(s), pad = 16, x = pad, maxRows = 0, hasLabel = false, hasColLabels = false;
    var singleCols = 0;
    if (grids.length === 1) {
      singleCols = (grids[0].colLabels || []).length;
      (grids[0].cells || []).forEach(function (r) { singleCols = Math.max(singleCols, r.length); });
    }
    var size = s.cell || (grids.length === 1 && (grids[0].cells || []).length <= 3 && singleCols <= 3 ? 56 : 40);
    grids.forEach(function (g) {
      maxRows = Math.max(maxRows, (g.cells || []).length);
      if (g.label) hasLabel = true;
      if (g.colLabels && g.colLabels.length) hasColLabels = true;
    });
    var top = pad + (hasLabel ? 22 : 0) + (hasColLabels ? 20 : 0), H = top + maxRows * size + pad, out = '', auto = [];
    grids.forEach(function (g, gIdx) {
      var rows = g.cells || [], rLabs = g.rowLabels || [], cLabs = g.colLabels || [], cols = cLabs.length, wide = size;
      var maxAbs = 0, allUnit = true;
      rows.forEach(function (r) {
        cols = Math.max(cols, r.length);
        r.forEach(function (v) {
          wide = Math.max(wide, cellW(v) + 14);
          var nv = cellNum(v);
          if (isFinite(nv)) {
            maxAbs = Math.max(maxAbs, Math.abs(nv));
            if (nv < 0 || nv > 1) allUnit = false;
          }
        });
      });
      /* a column label gets the cell's width with a gap on each side, so "$m=1$" "$m=2$" never run together */
      cLabs.forEach(function (lbl) { wide = Math.max(wide, cellW(lbl) + 18); });
      var rlw = 0;
      if (rLabs.length) {
        rLabs.forEach(function (lbl) { rlw = Math.max(rlw, textW(lbl == null ? '' : lbl, GLYPH)); });
        rlw += 12;
      }
      var opId = null;
      if (g.op) {
        /* plain symbols are drawn large; operators written as $...$ go through KaTeX like every other label */
        var opTex = String(g.op).indexOf('$') > -1, opW = opTex ? Math.max(34, textW(g.op, 7.6) + 18) : 34;
        opId = '_op' + gIdx;
        out += group(opId, text(x + (opW - 6) / 2, top + maxRows * size / 2 + (opTex ? 5 : 7), g.op, 'd-text' + (opTex ? ' d-op' : ''), 'middle', opTex ? '' : ' font-size="22"'), 'ls-fade-in');
        x += opW;
      }
      var gridW = rlw + cols * wide, labelW = g.label ? textW(g.label) : 0, blockW = Math.max(gridW, labelW);
      var gx = x + (blockW - gridW) / 2 + rlw, y0 = top + (maxRows - rows.length) * size / 2, pre = g.id ? g.id + '.' : '', body = '';
      if (g.label) body += text(x + blockW / 2, y0 - (cLabs.length ? 27 : 9), g.label, 'd-text-muted');
      cLabs.forEach(function (lbl, j) {
        if (lbl != null && String(lbl).trim()) body += text(gx + j * wide + wide / 2, y0 - 8, lbl, 'd-text-muted');
      });
      rLabs.forEach(function (lbl, i) {
        if (lbl != null && String(lbl).trim()) body += text(gx - 8, y0 + i * size + size / 2 + 4, lbl, 'd-text-muted', 'end');
      });
      var heatScale = allUnit ? 1 : (maxAbs || 1);
      rows.forEach(function (r, i) {
        r.forEach(function (v, j) {
          if (v === null) return;
          var cx = gx + j * wide, cy = y0 + i * size, heatRect = '';
          var nv = cellNum(v);
          if (g.heat && isFinite(nv) && nv !== 0) {
            var frac = Math.min(1, Math.abs(nv) / heatScale);
            var alpha = Math.round((0.06 + frac * 0.34) * 100) / 100;
            heatRect = '<rect class="' + (nv < 0 ? 'd-solid-bad' : 'd-solid-accent') + ' d-heat" opacity="' + alpha + '" x="' + r1(cx + 1) + '" y="' + r1(cy + 1) + '" width="' + r1(wide - 2) + '" height="' + (size - 2) + '"/>';
          }
          body += group(pre + 'r' + (i + 1) + 'c' + (j + 1),
            '<rect class="' + (g.style === 'accent' ? 'd-fill-accent' : 'd-fill') + '" stroke-width="1.2" x="' + r1(cx) + '" y="' + r1(cy) + '" width="' + r1(wide) + '" height="' + size + '"/>' +
            heatRect +
            text(cx + wide / 2, cy + size / 2 + 5, v, 'd-text'));
        });
      });
      var gid = g.id || (grids.length > 1 ? 'grid' + (gIdx + 1) : 'grid');
      out += group(gid, body, 'ls-node-in');
      if (grids.length > 1) {
        auto.push(opId ? [opId, gid] : [gid]);
      } else if (rows.length > 1) {
        for (var ri = 1; ri <= rows.length; ri++) auto.push([pre + 'row' + ri]);
      } else {
        auto.push([gid]);
      }
      x += blockW + 18;
    });
    return { svg: svgOpen(x - 18 + pad, H) + out + '</svg>', auto: auto };
  };
  /* "in.row2", "col1", "k.r1c1:r3c3", "in" -> element ids. Unknown tokens pass through unchanged. */
  V.gridExpand = function (s, token) {
    var grids = V.gridList(s), dot = token.lastIndexOf('.'), gid = dot < 0 ? '' : token.slice(0, dot), rest = dot < 0 ? token : token.slice(dot + 1);
    var g = null;
    grids.forEach(function (x) { if ((x.id || '') === gid) g = x; });
    if (!g) return [token];
    var rows = g.cells || [], pre = gid ? gid + '.' : '', out = [], m;
    function add(i, j) { if (rows[i - 1] && rows[i - 1][j - 1] != null) out.push(pre + 'r' + i + 'c' + j); }
    if ((m = rest.match(/^row(\d+)$/))) { for (var j = 1; j <= (rows[+m[1] - 1] || []).length; j++) add(+m[1], j); return out; }
    if ((m = rest.match(/^col(\d+)$/))) { for (var i = 1; i <= rows.length; i++) add(i, +m[1]); return out; }
    if ((m = rest.match(/^r(\d+)c(\d+):r(\d+)c(\d+)$/))) { for (var a = +m[1]; a <= +m[3]; a++) for (var b = +m[2]; b <= +m[4]; b++) add(a, b); return out; }
    return [token];
  };

  /* ---------------- text alternatives ----------------
     V.describe(spec) -> one plain sentence or two for <desc>; V.altHtml(spec) -> escaped HTML (a table for grids and
     bars, nested lists for flows, trees and layers, a list for plots) for a visually hidden region that screen
     readers can browse. Built from the spec only, so they always match the drawing. */
  function say(s) {
    return String(s == null ? '' : s).replace(/\$/g, '').replace(/\\([A-Za-z]+)/g, ' $1 ').replace(/[{}]/g, '').replace(/\s+/g, ' ').trim();
  }
  function axisText(lbl, r) { return (lbl ? say(lbl) + ', ' : '') + T('from {0} to {1}', fmt(r[0]), fmt(r[1])); }
  function li(x) { return '<li>' + x + '</li>'; }
  function areaText(a, s) {
    function name(id) {
      var hit = null;
      (s.curves || []).forEach(function (c, k) { if (!hit && (c.id || 'c' + (k + 1)) === id) hit = c; });
      return hit ? say(hit.label || hit.fn || id) : say(id);
    }
    var first = (s.curves || [])[0], top = a.fn ? say(a.fn) : name(a.curve || (first ? first.id || 'c1' : ''));
    var where = a.base ? T('between {0} and {1}', top, name(a.base)) : T('under {0}', top);
    return (a.label ? say(a.label) + ', ' : '') + where + ', ' + T('from {0} to {1}', a.from != null ? fmt(a.from) : '…', a.to != null ? fmt(a.to) : '…');
  }
  V.describe = function (s) {
    try {
      switch (s.layout) {
        case 'plot': {
          var cs = (s.curves || []).map(function (c, k) { return say(c.label || c.fn || T('series {0}', k + 1)); });
          var out = T('Plot.') + ' ' + T('Horizontal axis: {0}.', axisText(s.xlabel, s.x || [-5, 5])) + ' ' + T('Vertical axis: {0}.', axisText(s.ylabel, s.y || [-1, 1]));
          if (cs.length) out += ' ' + T('Curves: {0}.', cs.join('; '));
          if ((s.areas || []).length) out += ' ' + T('Shaded areas: {0}.', (s.areas || []).map(function (a) { return areaText(a, s); }).join('; '));
          if ((s.scatter || []).length) out += ' ' + T('Data series: {0}.', (s.scatter || []).map(function (sc, k) { return say(sc.label || T('series {0}', k + 1)) + ' (' + T('{0} points', (sc.data || []).length) + ')'; }).join('; '));
          if ((s.points || []).length) out += ' ' + T('Marked points: {0}.', (s.points || []).map(function (p) { return (p.label ? say(p.label) + ' ' : '') + '(' + fmt(p.at[0]) + ', ' + fmt(p.at[1]) + ')'; }).join('; '));
          return out;
        }
        case 'flow': {
          var nodes = (s.nodes || []).map(parseNode), edges = parseEdges(s.edges);
          return T('Diagram with {0} boxes and {1} arrows, listed below.', nodes.length, edges.length);
        }
        case 'tree': return T('Tree with {0} nodes, listed below.', V.treeNodes(s.root).length);
        case 'bars': return T('Bar chart with {0} bars, listed below.', (s.values || []).length);
        case 'layers': return T('Network with {0} layers, listed below.', (s.layers || []).length);
        case 'grid': return V.gridList(s).length > 1 ? T('{0} grids, given below as tables.', V.gridList(s).length) : T('Grid, given below as a table.');
        default: return '';
      }
    } catch (e) { return ''; }
  };
  V.altHtml = function (s) {
    try {
      switch (s.layout) {
        case 'plot': {
          var items = [li(esc(T('Horizontal axis: {0}.', axisText(s.xlabel, s.x || [-5, 5])))), li(esc(T('Vertical axis: {0}.', axisText(s.ylabel, s.y || [-1, 1]))))];
          (s.curves || []).forEach(function (c, k) { items.push(li(esc(T('Curve: {0}.', say(c.label || T('series {0}', k + 1)) + (c.fn ? ' (y = ' + say(c.fn) + ')' : ''))))); });
          (s.areas || []).forEach(function (a) { items.push(li(esc(T('Shaded area: {0}.', areaText(a, s))))); });
          (s.scatter || []).forEach(function (sc, k) { items.push(li(esc(T('Data series: {0}.', say(sc.label || T('series {0}', k + 1))) + ' ' + (sc.data || []).map(function (p) { return '(' + fmt(p[0]) + ', ' + fmt(p[1]) + ')'; }).join(', ')))); });
          (s.lines || []).forEach(function (l) { items.push(li(esc(T('Guide line: {0}.', (l.label ? say(l.label) + ', ' : '') + (l.x != null ? 'x = ' + fmt(l.x) : 'y = ' + fmt(l.y)))))); });
          (s.points || []).forEach(function (p) { items.push(li(esc(T('Marked point: {0}.', (p.label ? say(p.label) + ' ' : '') + '(' + fmt(p.at[0]) + ', ' + fmt(p.at[1]) + ')')))); });
          (s.notes || []).forEach(function (n) { items.push(li(esc(say(n.text)))); });
          return '<ul>' + items.join('') + '</ul>';
        }
        case 'flow': {
          var nodes = (s.nodes || []).map(parseNode), edges = parseEdges(s.edges), names = {};
          nodes.forEach(function (n) { names[n.id] = say(n.label) + (n.sub ? ' (' + say(n.sub) + ')' : ''); });
          return '<ul>' + nodes.map(function (n) {
            var outs = edges.filter(function (e) { return e.from === n.id && names[e.to] != null; });
            return '<li>' + esc(names[n.id]) + (outs.length ? '<ul>' + outs.map(function (e) { return li(esc(T('leads to {0}', names[e.to]) + (e.label ? ' (' + say(e.label) + ')' : ''))); }).join('') + '</ul>' : '') + '</li>';
          }).join('') + '</ul>';
        }
        case 'tree': {
          var list = V.treeNodes(s.root);
          var walk = function (n) { return '<li>' + esc(say(n.label) + (n.sub ? ' (' + say(n.sub) + ')' : '')) + (n.children.length ? '<ul>' + n.children.map(walk).join('') + '</ul>' : '') + '</li>'; };
          return '<ul>' + walk(list[0]) + '</ul>';
        }
        case 'bars': {
          var labels = s.labels || [];
          return '<table><thead><tr><th scope="col">' + esc(T('Label')) + '</th><th scope="col">' + esc(say(s.ylabel) || T('Value')) + '</th></tr></thead><tbody>' +
            (s.values || []).map(function (v, k) { return '<tr><th scope="row">' + esc(say(labels[k] == null ? k + 1 : labels[k])) + '</th><td>' + esc(fmt(v) + (s.unit || '')) + '</td></tr>'; }).join('') + '</tbody></table>';
        }
        case 'layers': {
          return '<ol>' + (s.layers || []).map(function (l) { l = typeof l === 'number' ? { n: l } : l; return li(esc((l.label ? say(l.label) + ': ' : '') + T('{0} units', l.n) + (l.sub ? ' (' + say(l.sub) + ')' : ''))); }).join('') + '</ol>';
        }
        case 'grid': {
          return V.gridList(s).map(function (g, gi) {
            var rows = g.cells || [], cl = g.colLabels || [], rl = g.rowLabels || [], cols = cl.length;
            rows.forEach(function (r) { cols = Math.max(cols, r.length); });
            var cap = g.label ? say(g.label) : V.gridList(s).length === 1 && s.title ? say(s.title) : (g.id ? g.id : T('Grid {0}', gi + 1));
            var head = cl.length ? '<thead><tr>' + (rl.length ? '<td></td>' : '') + cl.map(function (c) { return '<th scope="col">' + esc(say(c)) + '</th>'; }).join('') + '</tr></thead>' : '';
            var body = rows.map(function (r, i) {
              var cells = '';
              for (var j = 0; j < cols; j++) cells += '<td>' + esc(r[j] == null ? '' : say(r[j])) + '</td>';
              return '<tr>' + (rl.length ? '<th scope="row">' + esc(say(rl[i])) + '</th>' : '') + cells + '</tr>';
            }).join('');
            return (g.op ? '<p>' + esc(say(g.op)) + '</p>' : '') + '<table><caption>' + esc(cap) + '</caption>' + head + '<tbody>' + body + '</tbody></table>';
          }).join('');
        }
        default: return '';
      }
    } catch (e) { return ''; }
  };

  V.kinds = ['plot', 'flow', 'tree', 'bars', 'layers', 'grid'];
})();
