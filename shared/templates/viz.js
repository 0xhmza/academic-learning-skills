/* ALS visual components: compact specs in, themed SVG out.
   Each ALS.viz.<name>(spec) returns { svg: '<svg …>', auto: [[ids per step]] }.
   Ids are stable and documented in skills/visual-lesson/references/components.md;
   shared/scripts/als_lib/viz_ids.py mirrors them for validation. Keep both in sync. */
(function () {
  'use strict';
  var ALS = (window.ALS = window.ALS || {});
  var V = (ALS.viz = {});
  var esc = ALS.esc;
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
  function text(x, y, s, cls, anchor, extra) {
    s = String(s == null ? '' : s); cls = cls || 'd-text'; anchor = anchor || 'middle';
    var plain = '<text class="' + cls + (NUM_ONLY.test(s.trim()) ? ' d-num' : '') + '" x="' + r1(x) + '" y="' + r1(y) + '" text-anchor="' + anchor + '"' + (extra || '') + '>' + esc(s) + '</text>';
    if (extra || !ALS.md || NUM_ONLY.test(s.trim()) || !s.trim()) return plain;
    var html = ALS.md(s, { inline: true });
    if (html.indexOf('als-math') < 0) return plain;
    var w = 360, px = cls.indexOf('muted') > -1 ? 12 : 14;
    var fx = anchor === 'middle' ? x - w / 2 : anchor === 'end' ? x - w : x;
    return '<foreignObject x="' + r1(fx) + '" y="' + r1(y - px * 0.32 - 12) + '" width="' + w + '" height="24">' +
      '<div xmlns="http://www.w3.org/1999/xhtml" class="d-fo ' + cls + ' a-' + anchor + '"><span>' + html.replace(/<br>/g, '<br/>') + '</span></div></foreignObject>';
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

  /* ---------------- plot: function curves, data series, points, guide lines ---------------- */
  var clipN = 0;
  V.plot = function (s) {
    var W = 640, H = 360, L = 58, R = 22, T = 20, B = 46;
    var xr = s.x || [-5, 5], yr = s.y || [-1, 1];
    var sx = function (x) { return L + (x - xr[0]) / (xr[1] - xr[0]) * (W - L - R); };
    var sy = function (y) { return H - B - (y - yr[0]) / (yr[1] - yr[0]) * (H - T - B); };
    var x0 = xr[0] <= 0 && xr[1] >= 0 ? sx(0) : L, y0 = yr[0] <= 0 && yr[1] >= 0 ? sy(0) : H - B;
    var tx = (s.ticks && s.ticks.x) || niceTicks(xr[0], xr[1], 6), ty = (s.ticks && s.ticks.y) || niceTicks(yr[0], yr[1], 5);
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
    var ticksOut = '';
    tx.forEach(function (v) {
      ticksOut += '<line class="d-line" stroke-width="1" x1="' + r1(sx(v)) + '" y1="' + r1(y0) + '" x2="' + r1(sx(v)) + '" y2="' + r1(y0 + 5) + '"/>';
      if (!(v === 0 && x0 !== L)) ticksOut += text(sx(v), y0 + 19, fmt(v), 'd-text-muted');
    });
    ty.forEach(function (v) {
      ticksOut += '<line class="d-line" stroke-width="1" x1="' + r1(x0 - 5) + '" y1="' + r1(sy(v)) + '" x2="' + r1(x0) + '" y2="' + r1(sy(v)) + '"/>';
      if (!(v === 0 && y0 !== H - B)) ticksOut += text(x0 - 9, sy(v) + 4, fmt(v), 'd-text-muted', 'end');
    });
    if (s.xlabel) ticksOut += text(W - R, H - 8, s.xlabel, 'd-text-muted', 'end');
    if (s.ylabel) ticksOut += text(L - 44, T - 4, s.ylabel, 'd-text-muted', 'start');
    ax += '<g class="ls-fade-in">' + ticksOut + '</g>';
    out += group('axes', ax);

    var legendY = T + 14, legendN = 0;
    function legend(label, style, dash) {
      if (!label) return '';
      var lx = s.legend === 'left' ? L + 14 : W - R - 14 - textW(label) - 30, y = legendY + legendN * 20;
      legendN++;
      return '<line class="' + strokeCls(style) + '" stroke-width="3"' + (dash ? ' stroke-dasharray="6 4"' : '') + ' x1="' + r1(lx) + '" y1="' + (y - 4) + '" x2="' + r1(lx + 22) + '" y2="' + (y - 4) + '"/>' +
        text(lx + 30, y, label, 'd-text d-halo', 'start');
    }

    (s.curves || []).forEach(function (c, k) {
      var id = c.id || 'c' + (k + 1), style = c.style || CYCLE[k % CYCLE.length], d = '', pen = false, pts = [];
      if (c.data) pts = c.data;
      else {
        var f; try { f = V.compile(c.fn); } catch (e) { f = function () { return NaN; }; }
        var a = c.from != null ? c.from : xr[0], b = c.to != null ? c.to : xr[1], N = 240;
        for (var j = 0; j <= N; j++) { var xv = a + (b - a) * j / N; pts.push([xv, f(xv)]); }
      }
      var pad = (yr[1] - yr[0]) * 3;
      pts.forEach(function (p) {
        var ok = isFinite(p[1]) && p[1] > yr[0] - pad && p[1] < yr[1] + pad;
        if (!ok) { pen = false; return; }
        d += (pen ? 'L' : 'M') + r1(sx(p[0])) + ' ' + r1(sy(p[1])) + ' ';
        pen = true;
      });
      var leg = legend(c.label, style, c.dash);
      var body = '<path class="' + strokeCls(style) + '" stroke-width="3" stroke-linejoin="round" clip-path="url(#' + curveClips[k] + ')"' + (c.dash ? ' stroke-dasharray="7 5"' : '') + ' d="' + d.trim() + '"/>' +
        (leg ? '<g class="ls-fade-in">' + leg + '</g>' : '');
      out += '<g id="' + esc(id) + '" data-ls-sweep="' + esc(curveClips[k]) + '">' + body + '</g>';
      auto.push([id]);
    });

    (s.scatter || []).forEach(function (sc, k) {
      var id = sc.id || 's' + (k + 1), style = sc.style || CYCLE[k % CYCLE.length], body = '';
      (sc.data || []).forEach(function (p) {
        var px = sx(p[0]), py = sy(p[1]);
        if (sc.shape === 'x') body += '<path class="' + strokeCls(style) + ' ls-pop" stroke-width="2.5" d="M' + r1(px - 4.5) + ' ' + r1(py - 4.5) + 'l9 9M' + r1(px + 4.5) + ' ' + r1(py - 4.5) + 'l-9 9"/>';
        else body += '<circle class="' + solidCls(style) + ' ls-pop" cx="' + r1(px) + '" cy="' + r1(py) + '" r="4.5"/>';
      });
      if (sc.label) {
        var lx = s.legend === 'left' ? L + 14 : W - R - 14 - textW(sc.label) - 30, y = legendY + legendN * 20; legendN++;
        body += '<g class="ls-fade-in">' + (sc.shape === 'x' ? '<path class="' + strokeCls(style) + '" stroke-width="2.5" d="M' + r1(lx + 6) + ' ' + (y - 9) + 'l9 9M' + r1(lx + 15) + ' ' + (y - 9) + 'l-9 9"/>' : '<circle class="' + solidCls(style) + '" cx="' + r1(lx + 11) + '" cy="' + (y - 4) + '" r="4.5"/>') + text(lx + 30, y, sc.label, 'd-text d-halo', 'start') + '</g>';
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
    (s.points || []).forEach(function (p, k) {
      var id = p.id || 'p' + (k + 1), px = sx(p.at[0]), py = sy(p.at[1]), left = px > W - R - 110;
      var body = '<circle class="' + solidCls(p.style) + ' ls-pop" cx="' + r1(px) + '" cy="' + r1(py) + '" r="5"/>' +
        (p.label ? '<g class="ls-fade-in">' + text(px + (left ? -9 : 9), py - 9, p.label, 'd-text-accent d-halo', left ? 'end' : 'start') + '</g>' : '');
      out += group(id, body); last.push(id);
    });
    (s.notes || []).forEach(function (n, k) {
      var id = n.id || 't' + (k + 1);
      out += group(id, '<g class="ls-fade-in">' + text(sx(n.at[0]), sy(n.at[1]), n.text, 'd-text d-halo', n.anchor || 'start') + '</g>'); last.push(id);
    });
    if (last.length) auto.push(last);
    return { svg: out + '</svg>', auto: auto };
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
    if (shape === 'circle') { var rad = Math.max(24, Math.max(textW(n.label), textW(n.sub, 6.4)) / 2 + 12); return { w: rad * 2, h: rad * 2 }; }
    return { w: Math.max(92, Math.max(textW(n.label), textW(n.sub, 6.4)) + 34), h: n.sub ? 58 : 44 };
  }
  var NODE_STYLES = { accent: 1, accent2: 1, good: 1, bad: 1 };
  function drawNode(n, cx, cy, b) {
    var st = NODE_STYLES[n.style] ? n.style : '';
    var cls = st ? 'd-fill-' + st : 'd-fill', tcls = st ? 'd-text-' + st : 'd-text', shape = n.shape || 'box', body;
    if (shape === 'circle') body = '<circle class="' + cls + '" stroke-width="1.5" cx="' + r1(cx) + '" cy="' + r1(cy) + '" r="' + r1(b.w / 2) + '"/>';
    else body = '<rect class="' + cls + '" stroke-width="1.5" x="' + r1(cx - b.w / 2) + '" y="' + r1(cy - b.h / 2) + '" width="' + r1(b.w) + '" height="' + r1(b.h) + '" rx="' + (shape === 'pill' ? r1(b.h / 2) : 8) + '"/>';
    body += text(cx, cy + (n.sub ? -3 : 5), n.label, tcls);
    if (n.sub) body += text(cx, cy + 15, n.sub, 'd-text-muted');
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
    var maxW = 0, maxH = 0, maxN = 0;
    nodes.forEach(function (n) { maxW = Math.max(maxW, n._b.w); maxH = Math.max(maxH, n._b.h); });
    cols.forEach(function (col) { maxN = Math.max(maxN, col.length); });
    var hasLabels = edges.some(function (e) { return e.label; });
    var gapMain = down ? 46 : (hasLabels ? 78 : 56), gapCross = down ? 28 : 22, pad = 18;
    /* top-to-bottom flows: a labelled edge between two nodes of one layer runs sideways, so leave room for its label */
    if (down) edges.forEach(function (e) {
      if (e.label && e.from !== e.to && layer[e.from] === layer[e.to]) gapCross = Math.max(gapCross, textW(e.label, 6.8) + 16 + (byId[e.from]._b.w + byId[e.to]._b.w) / 2 - maxW);
    });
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
    var MAX_W = 800, wrapped = !down && !hasManual && cols.length > 1 && mainLen > MAX_W;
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
    } else {
      cols.forEach(function (col, ci) {
        col.forEach(function (n, ri) {
          var m = colPos[ci];
          var x = pad + (crossLen - pad * 2 - (col.length * cellCross - gapCross)) / 2 + ri * cellCross + (down ? maxW : maxH) / 2;
          n._x = down ? x : m; n._y = down ? m : x;
        });
      });
      W = down ? crossLen : mainLen; H = down ? mainLen : crossLen;
    }
    var out = svgOpen(W, H), order = [];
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
      var curve = e.curve != null ? +e.curve : (e.back || pairSeen[rev] ? 34 : 0);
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
      e._svg = group(e.from + '>' + e.to, arrow(p1[0], p1[1], p2[0], p2[1], e.style, e.label, curve));
    });
    edges.forEach(function (e) { out += e._svg; });
    var shown = {}, auto = [];
    cols.forEach(function (col) {
      col.forEach(function (n) {
        out += group(n.id, drawNode(n, n._x, n._y, n._b), 'ls-node-in');
        shown[n.id] = 1;
        var st = [n.id];
        edges.forEach(function (e) { if (!e._done && shown[e.from] && shown[e.to]) { st.push(e.from + '>' + e.to); e._done = 1; } });
        auto.push(st);
      });
    });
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
    var vals = s.values || [], labels = s.labels || [], n = vals.length, W = 640, H = 340, L = 50, R = 20, T = 28, B = 48;
    var top = s.max != null ? s.max : Math.max.apply(null, vals.concat([0])) || 1, ticks = niceTicks(0, top, 4);
    if (s.max == null) top = Math.max(top, ticks[ticks.length - 1] || top);
    var sy = function (v) { return H - B - Math.max(0, v) / top * (H - T - B); };
    var slot = (W - L - R) / Math.max(1, n), bw = Math.min(72, slot * 0.62), hi = {};
    (s.highlight || []).forEach(function (k) { hi[k] = 1; });
    var ax = '<line class="d-line ls-draw-linear" stroke-width="1.5" x1="' + L + '" y1="' + (H - B) + '" x2="' + (W - R) + '" y2="' + (H - B) + '"/>';
    var bTicks = '';
    ticks.forEach(function (v) {
      bTicks += '<line class="d-muted" stroke-width="1" opacity=".35" x1="' + L + '" y1="' + r1(sy(v)) + '" x2="' + (W - R) + '" y2="' + r1(sy(v)) + '"/>' + text(L - 8, sy(v) + 4, fmt(v), 'd-text-muted', 'end');
    });
    if (s.ylabel) bTicks += text(L - 40, T - 10, s.ylabel, 'd-text-muted', 'start');
    ax += '<g class="ls-fade-in">' + bTicks + '</g>';
    var out = svgOpen(W, H) + group('axes', ax), auto = [['axes']];
    vals.forEach(function (v, k) {
      var cx = L + slot * (k + 0.5), y = sy(v), id = 'b' + (k + 1);
      var body = '<rect class="' + (hi[k + 1] || !s.highlight ? 'd-fill-accent' : 'd-fill') + ' ls-grow-y" stroke-width="1.5" x="' + r1(cx - bw / 2) + '" y="' + r1(y) + '" width="' + r1(bw) + '" height="' + r1(H - B - y) + '" rx="3"/>' +
        '<g class="ls-fade-in">' + text(cx, y - 7, fmt(v) + (s.unit || ''), hi[k + 1] ? 'd-text-accent' : 'd-text') + text(cx, H - B + 19, labels[k] == null ? '' : labels[k], 'd-text-muted') + '</g>';
      out += group(id, body); auto.push([id]);
    });
    return { svg: out + '</svg>', auto: auto };
  };

  /* ---------------- layers: fully connected columns of units ---------------- */
  V.layers = function (s) {
    var layers = (s.layers || []).map(function (l) { return typeof l === 'number' ? { n: l } : l; });
    var cap = s.max || 6, rad = 15, gapY = 44, colW = Math.max(120, 620 / Math.max(1, layers.length)), pad = 20;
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
        body += '<line class="d-muted ls-draw-linear" stroke-width="1" opacity=".7" x1="' + r1(a._x + rad) + '" y1="' + r1(ya) + '" x2="' + r1(b._x - rad) + '" y2="' + r1(yb) + '"/>'; }); });
      out += group('E' + (i + 1), body);
    }
    layers.forEach(function (l, i) {
      var body = '', cls = l.style === 'accent' ? 'd-fill-accent' : 'd-fill';
      l._ys.forEach(function (y, k) {
        if (l._cut && k === l._k - 2) { body += text(l._x, y + 6, '⋮', 'd-text'); return; }
        body += '<circle class="' + cls + '" stroke-width="1.5" cx="' + r1(l._x) + '" cy="' + r1(y) + '" r="' + rad + '"/>';
        var idx = l._cut && k === l._k - 1 ? l.n - 1 : k;
        if (l.nodes && l.nodes[idx] != null) body += text(l._x, y + 4, l.nodes[idx], 'd-text-muted');
      });
      if (l.label) body += text(l._x, H - 22, l.label, 'd-text');
      if (l.sub || l._cut) body += text(l._x, H - 6, l.sub || (l.n + ' units'), 'd-text-muted');
      out += group('L' + (i + 1), body, 'ls-node-in');
      auto.push(i ? ['E' + i, 'L' + (i + 1)] : ['L1']);
    });
    return { svg: out + '</svg>', auto: auto };
  };

  /* ---------------- grid: matrices, arrays, tables of cells, with optional row/col labels and heat shading ---------------- */
  V.gridList = function (s) {
    return s.grids || [{ id: '', cells: s.cells || [], label: s.label, style: s.style, op: s.op, rowLabels: s.rowLabels, colLabels: s.colLabels, heat: s.heat }];
  };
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
          wide = Math.max(wide, textW(v == null ? '' : v) + 14);
          if (typeof v === 'number' && isFinite(v)) {
            maxAbs = Math.max(maxAbs, Math.abs(v));
            if (v < 0 || v > 1) allUnit = false;
          }
        });
      });
      cLabs.forEach(function (lbl) { wide = Math.max(wide, textW(lbl == null ? '' : lbl, 6.8) + 12); });
      var rlw = 0;
      if (rLabs.length) {
        rLabs.forEach(function (lbl) { rlw = Math.max(rlw, textW(lbl == null ? '' : lbl, 6.8)); });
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
          if (g.heat && typeof v === 'number' && isFinite(v) && v !== 0) {
            var frac = Math.min(1, Math.abs(v) / heatScale);
            var alpha = Math.round((0.06 + frac * 0.34) * 100) / 100;
            heatRect = '<rect class="' + (v < 0 ? 'd-solid-bad' : 'd-solid-accent') + ' d-heat" opacity="' + alpha + '" x="' + r1(cx + 1) + '" y="' + r1(cy + 1) + '" width="' + r1(wide - 2) + '" height="' + (size - 2) + '"/>';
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

  V.kinds = ['plot', 'flow', 'tree', 'bars', 'layers', 'grid'];
})();
