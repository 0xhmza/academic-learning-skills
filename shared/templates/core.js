/* ALS core runtime, shared by every template and inlined at build time.
   Provides: data loading, i18n (ALS.t) and right-to-left support, theme + light/dark switching,
   safe Markdown-lite with KaTeX maths (including automatic typesetting of plain-text maths and numbers),
   code highlighting, SVG sanitising, storage, downloads, keyboard helpers (with a switch for single-key
   shortcuts, WCAG 2.1.4), tooltips, the help dialog, the top bar, collapsible panels and the status bar
   (panel toggles, study timer, Pomodoro timer, clock, text zoom). */
(function () {
  'use strict';

  var ALS = (window.ALS = window.ALS || {});
  var I18N = window.ALS_I18N || {};
  var KATEX = 'https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/';
  var RTL_LANGS = { ar: 1, he: 1, fa: 1, ur: 1, ps: 1, sd: 1, ckb: 1, yi: 1, dv: 1, ug: 1 };

  /* ---------------- small helpers ---------------- */
  ALS.$ = function (sel, root) { return (root || document).querySelector(sel); };
  ALS.$$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  ALS.esc = function (s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  };

  ALS.el = function (tag, attrs, children) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        var v = attrs[k];
        if (v == null || v === false) return;
        if (k === 'class') node.className = v;
        else if (k === 'html') node.innerHTML = v;
        else if (k === 'text') node.textContent = v;
        else if (k.slice(0, 2) === 'on' && typeof v === 'function') node.addEventListener(k.slice(2), v);
        else node.setAttribute(k, v === true ? '' : v);
      });
    }
    (children || []).forEach(function (c) {
      if (c == null) return;
      node.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
    });
    return node;
  };

  ALS.slug = function (s) {
    return String(s || '').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-z0-9\u0600-\u06ff]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 60) || 'item';
  };

  ALS.today = function () {
    var d = new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  };

  ALS.shuffle = function (arr) {
    var a = arr.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  };

  ALS.download = function (filename, content, mime) {
    var blob = new Blob([content], { type: mime || 'application/json' });
    var url = URL.createObjectURL(blob);
    var a = ALS.el('a', { href: url, download: filename });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  };

  ALS.toast = function (msg) {
    var t = ALS.$('#als-toast');
    if (!t) {
      t = ALS.el('div', { id: 'als-toast', role: 'status', 'aria-live': 'polite', class: 'als-toast' });
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.setAttribute('data-show', 'true');
    clearTimeout(ALS._toastTimer);
    ALS._toastTimer = setTimeout(function () { t.removeAttribute('data-show'); }, 2600);
  };

  ALS.clock = function (sec) {
    sec = Math.max(0, Math.round(sec));
    var h = Math.floor(sec / 3600), m = Math.floor(sec % 3600 / 60), s = sec % 60;
    return (h ? h + ':' + String(m).padStart(2, '0') : String(m)) + ':' + String(s).padStart(2, '0');
  };

  /* ---------------- i18n: English strings are the keys ---------------- */
  ALS.lang = 'en';
  ALS.rtl = false;
  ALS.t = function (s) {
    var d = I18N[ALS.lang];
    var out = (d && d[s]) || s;
    for (var i = 1; i < arguments.length; i++) out = out.split('{' + (i - 1) + '}').join(String(arguments[i]));
    return ALS.lang === 'ar' ? arPlural(out) : out;
  };
  /* Arabic counted nouns: 3 to 10 take the plural (5 دقائق, not 5 دقيقة); other counts keep the singular form */
  var AR_PLURALS = { 'دقيقة': 'دقائق', 'جولة': 'جولات', 'شريحة': 'شرائح', 'خطوة': 'خطوات', 'ثانية': 'ثوانٍ' };
  function arPlural(str) {
    return str.replace(/(\d+)(\s*)(دقيقة|جولة|شريحة|خطوة|ثانية)(?![؀-ۿ])/g, function (all, n, sp, w) {
      return +n >= 3 && +n <= 10 ? n + sp + AR_PLURALS[w] : all;
    });
  }
  ALS._arPlural = arPlural;
  var T = ALS.t;

  /* ---------------- storage (never required to work) ---------------- */
  ALS.store = {
    key: function (k) { return 'als:' + ALS.pageKey + ':' + k; },
    get: function (k, fallback) {
      try { var v = localStorage.getItem(ALS.store.key(k)); return v == null ? fallback : JSON.parse(v); }
      catch (e) { return fallback; }
    },
    set: function (k, v) { try { localStorage.setItem(ALS.store.key(k), JSON.stringify(v)); } catch (e) { /* private mode */ } },
    del: function (k) { try { localStorage.removeItem(ALS.store.key(k)); } catch (e) { /* ignore */ } },
    globalGet: function (k, fallback) { try { var v = localStorage.getItem('als:' + k); return v == null ? fallback : v; } catch (e) { return fallback; } },
    globalSet: function (k, v) { try { localStorage.setItem('als:' + k, v); } catch (e) { /* ignore */ } }
  };

  /* ---------------- maths: explicit delimiters ---------------- */
  // $$…$$ | \[…\] | \(…\) | $…$ | \begin{env}…\end{env} | $ padded maths $ (only when it clearly is maths)
  var MATH_RE = /\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|\$(?!\s)((?:\\\$|[^$\n])+?)(?<!\s)\$(?!\d)|(\\begin\{([a-zA-Z*]+)\}[\s\S]+?\\end\{\6\})|\$[ \t]+((?:[^$\n])*?[\\^_=+{<>](?:[^$\n])*?)[ \t]+\$/g;
  var MATHY = /[=^_]|[\u0370-\u03ff\u00b2\u00b3\u00b9\u2070-\u209f\u2190-\u21ff\u2200-\u22ff]/;

  ALS.hasMath = function (s) { s = String(s || ''); MATH_RE.lastIndex = 0; return MATH_RE.test(s) || MATHY.test(s); };

  /* A maths field ("math", "formula", "sym") may arrive wrapped in $…$ or \[…\]: strip the wrapper. */
  ALS.tex = function (s) {
    s = String(s == null ? '' : s).trim();
    var m = s.match(/^\$\$([\s\S]*)\$\$$/) || s.match(/^\\\[([\s\S]*)\\\]$/) || s.match(/^\\\(([\s\S]*)\\\)$/) || s.match(/^\$([^$]*)\$$/);
    return m ? m[1].trim() : s;
  };

  function mathSpan(tex, display) {
    return '<span class="als-math' + (display ? ' als-math-display' : '') + '" data-display="' + (display ? 1 : 0) +
      '" data-tex="' + ALS.esc(tex) + '">' + ALS.esc(tex) + '</span>';
  }

  /* ---------------- maths: automatic typesetting of plain-text maths ----------------
     Authors forget delimiters. Conservative rules turn obvious maths into TeX:
       1. a token with Unicode maths (σ(z), x₁, O(n²), ∂L/∂w, ≤) and no ordinary word in it
       2. a token with ^ or _ applied to a single symbol (x^2, a_n, 10^3)
       3. an equation of simple terms (x = 3, f(3) = 6, p < 0.05, 2 + 3 = 5)
     and, in any text that contains maths, 4. standalone numbers (so 0.5 matches the formula next to it). */
  var SUP = { '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', '⁺': '+', '⁻': '-', 'ⁿ': 'n', 'ⁱ': 'i', 'ᵀ': 'T', 'ᵏ': 'k', 'ˣ': 'x' };
  var SUB = { '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', '₅': '5', '₆': '6', '₇': '7', '₈': '8', '₉': '9', '₊': '+', '₋': '-', 'ᵢ': 'i', 'ⱼ': 'j', 'ₖ': 'k', 'ₙ': 'n', 'ₘ': 'm', 'ₜ': 't', 'ₓ': 'x', 'ₐ': 'a', 'ₚ': 'p', 'ₛ': 's' };
  var SYM = {
    'α': '\\alpha', 'β': '\\beta', 'γ': '\\gamma', 'δ': '\\delta', 'ε': '\\varepsilon', 'ζ': '\\zeta', 'η': '\\eta', 'θ': '\\theta', 'ι': '\\iota', 'κ': '\\kappa',
    'λ': '\\lambda', 'μ': '\\mu', 'ν': '\\nu', 'ξ': '\\xi', 'π': '\\pi', 'ρ': '\\rho', 'σ': '\\sigma', 'ς': '\\varsigma', 'τ': '\\tau', 'υ': '\\upsilon', 'φ': '\\varphi',
    'χ': '\\chi', 'ψ': '\\psi', 'ω': '\\omega', 'ϕ': '\\phi', 'ϵ': '\\epsilon', 'ϑ': '\\vartheta',
    'Γ': '\\Gamma', 'Δ': '\\Delta', 'Θ': '\\Theta', 'Λ': '\\Lambda', 'Ξ': '\\Xi', 'Π': '\\Pi', 'Σ': '\\Sigma', 'Φ': '\\Phi', 'Ψ': '\\Psi', 'Ω': '\\Omega',
    '×': '\\times', '·': '\\cdot', '⋅': '\\cdot', '÷': '\\div', '±': '\\pm', '∓': '\\mp', '≤': '\\le', '≥': '\\ge', '≠': '\\ne', '≈': '\\approx', '≡': '\\equiv', '∝': '\\propto',
    '→': '\\to', '←': '\\leftarrow', '↔': '\\leftrightarrow', '⇒': '\\Rightarrow', '⇐': '\\Leftarrow', '⇔': '\\Leftrightarrow', '↦': '\\mapsto',
    '∈': '\\in', '∉': '\\notin', '⊂': '\\subset', '⊆': '\\subseteq', '⊃': '\\supset', '∪': '\\cup', '∩': '\\cap', '∅': '\\emptyset', '∖': '\\setminus',
    '∞': '\\infty', '∑': '\\sum', '∏': '\\prod', '∫': '\\int', '∂': '\\partial', '∇': '\\nabla', '√': '\\surd', '∀': '\\forall', '∃': '\\exists', '¬': '\\neg', '∧': '\\land', '∨': '\\lor',
    'ℝ': '\\mathbb{R}', 'ℕ': '\\mathbb{N}', 'ℤ': '\\mathbb{Z}', 'ℚ': '\\mathbb{Q}', 'ℂ': '\\mathbb{C}', '−': '-', '∘': '\\circ', '⊤': '\\top', '⊥': '\\bot', '′': "'", '°': '^\\circ',
    '∥': '\\parallel', '≪': '\\ll', '≫': '\\gg', '⊕': '\\oplus', '⊗': '\\otimes', '†': '\\dagger', 'ℓ': '\\ell', 'ħ': '\\hbar', '∗': '*', '≜': '\\triangleq', '∼': '\\sim'
  };
  var ACCENT = { '\u0302': '\\hat', '\u0304': '\\bar', '\u0307': '\\dot', '\u20d7': '\\vec' };
  var FUNC_NAMES = 'sin|cos|tan|cot|sec|csc|log|ln|exp|max|min|arg|det|dim|ker|lim|sup|inf|gcd|mod|tanh|sinh|cosh|argmax|argmin|sgn|var|cov|tr|rank';
  var FUNCS = new RegExp('^(?:' + FUNC_NAMES + ')$');
  var UNI_RE = /[\u0370-\u03ff\u00b2\u00b3\u00b9\u2070-\u209f\u1d40-\u1d7f\u2190-\u21ff\u2200-\u22ff\u2100-\u214f×÷±·°′\u0302\u0304\u0307\u20d7]/;

  function uniToTex(tok) {
    var out = '', i = 0, chars = Array.from(tok.normalize('NFD'));
    function run(map) { var r = ''; while (i < chars.length && map[chars[i]] != null) r += map[chars[i++]]; return r; }
    while (i < chars.length) {
      var c = chars[i];
      if (SUP[c] != null) { out += '^{' + run(SUP) + '}'; continue; }
      if (SUB[c] != null) { out += '_{' + run(SUB) + '}'; continue; }
      if (ACCENT[chars[i + 1]]) { out += ACCENT[chars[i + 1]] + '{' + (SYM[c] || c) + '}'; i += 2; continue; }
      if (SYM[c]) { out += SYM[c] + (/[a-zA-Z]$/.test(SYM[c]) ? ' ' : ''); i++; continue; }
      if (c === '%') { out += '\\%'; i++; continue; }
      if (c === '*') { out += '\\cdot '; i++; continue; }
      out += c; i++;
    }
    out = out.normalize('NFC').replace(/<=/g, '\\le ').replace(/>=/g, '\\ge ').replace(/!=/g, '\\ne ')
      .replace(/\\surd\s*\(([^()]*)\)/g, '\\sqrt{$1}').replace(/(\d),(\d)/g, '$1{,}$2');
    // function names upright: sin, log, max …
    return out.replace(/[A-Za-z]{2,}/g, function (word, pos, all) {
      if (/\\[A-Za-z]*$/.test(all.slice(0, pos))) return word;
      return FUNCS.test(word) ? '\\operatorname{' + word + '}' : word;
    });
  }

  function wordy(tok) {
    // an ordinary word hides in the token: 3+ letters in a row that are not a function name, or 2+ Greek letters in a row
    if (/[\u0370-\u03ff]{2,}/.test(tok)) return true;
    var words = tok.match(/[A-Za-z\u00c0-\u024f]{3,}/g) || [];
    return words.some(function (w) { return !FUNCS.test(w); });
  }
  function balance(s, open, close) { return s.split(open).length - s.split(close).length; }

  var ATOM = "(?:\\d+(?:[.,]\\d+)?%?|\\d*[A-Za-z](?:'{1,2})?(?:[_^](?:\\{[^{}\\s]{1,8}\\}|[A-Za-z0-9]))*(?:\\([^()\\s]{0,14}\\))?)";
  var EXPR = '-?' + ATOM + '(?:\\s?[+\\-*/\u00b7]\\s?' + ATOM + ')*';
  var EQ_RE = new RegExp('(^|[\\s(\\[,;:*])(' + EXPR + '(?:\\s?(?:<=|>=|!=|=|<|>)\\s?' + EXPR + ')+)(?=$|[\\s)\\],;:.!?*])', 'g');
  var POW_RE = /^\(?(?:\d+(?:\.\d+)?)?[A-Za-z]{0,2}(?:[_^](?:\{[^{}]{1,12}\}|-?\d{1,3}|[A-Za-z]))+\)?$/;
  var NUM_RE = /(^|[\s(\[=:,;*])(-?\d+(?:[.,]\d+)?%?)(?=$|[\s)\],;:.!?*])/g;
  var PEEL = /^([(\["'“‘«‹„‚]*)([\s\S]*?)([)\]"'”’“‘»›.,;:!?،؛؟]*)$/;
  var OP_TOK = /^(?:[+\-*\/=<>]|<=|>=|!=)$/;
  var NUM_TOK = /^-?\d+(?:[.,]\d+)?%?$/;
  var VAR_TOK = new RegExp('^-?' + ATOM + '$');
  var FN_TOK = new RegExp('^(?:' + FUNC_NAMES + ')\\([^()\\s]*\\)$');
  var CHEM = /^(?:[A-Z][a-z]?[\u2080-\u2089]*){1,6}$/;
  /* ions and units stay ordinary upright text, never maths: Na⁺, Ca²⁺, Cl⁻, SO₄²⁻; cm², mm³, m/s², kg·m/s², s⁻¹ */
  var ION = /^(?:[A-Z][a-z]?[\u2080-\u2089]*){1,6}[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]*[\u207a\u207b]$/;
  var UNIT_SYM = '(?:[YZEPTGMkhdcmµμunpfa]?(?:m|g|s|l|L|mol|cd|A|K|N|J|W|V|C|F|Pa|Hz|Ω|T|eV|Wb|Gy|Sv|Bq|kat)|min|h|bar|atm|°C)';
  var UNIT_PART = UNIT_SYM + '(?:[\u00b2\u00b3\u00b9\u2070\u2074-\u2079\u207b]+)?';
  var UNIT_RE = new RegExp('^' + UNIT_PART + '(?:[/·⋅]' + UNIT_PART + ')*$');
  /* a unit token: several unit symbols joined by / or ·, or one multi-letter unit (cm², mol); a lone letter with a
     power (m², s⁻¹) only right after a number, since x² on its own is maths */
  function isUnit(body, prev) {
    if (!UNIT_RE.test(body) || !/[\u00b2\u00b3\u00b9\u2070\u2074-\u2079\u207b]/.test(body)) return false;
    if (/[/·⋅]/.test(body)) return true;
    var letters = body.replace(/[^A-Za-zµμΩ°]/g, '');
    return letters.length > 1 || /^-?\d+(?:[.,]\d+)?$/.test(prev || '');
  }

  /* Split a token into leading punctuation, body and trailing punctuation, keeping balanced brackets in the body. */
  function peel(tok) {
    var m = tok.match(PEEL), pre = m[1], body = m[2], post = m[3];
    while (post && /^[)\]]/.test(post) && (post.charAt(0) === ')' ? balance(body, '(', ')') > 0 : balance(body, '[', ']') > 0)) { body += post.charAt(0); post = post.slice(1); }
    while (pre && /[(\[]$/.test(pre) && (pre.slice(-1) === '(' ? balance(body, ')', '(') > 0 : balance(body, ']', '[') > 0)) { body = pre.slice(-1) + body; pre = pre.slice(0, -1); }
    return { pre: pre, body: body, post: post };
  }
  /* M = unmistakable maths, O = operator, N = number, V = single symbol or call, C = chemical formula, X = ordinary text */
  /* a name that runs Latin letters into a Greek one (Aα, Aδ fibres, TNFα, IFN-γ) is a name, not maths */
  var GREEK_NAME = /^[A-Z][A-Za-z]*-?[\u0370-\u03ff]$/;
  function kind(body, prev) {
    if (!body || /[\u0590-\u06ff]/.test(body)) return 'X';
    if (GREEK_NAME.test(body)) return 'X';
    if (ION.test(body) || isUnit(body, prev)) return 'X';
    if (CHEM.test(body) && /[\u2080-\u2089]/.test(body)) return 'C';
    if (/^\u2212\d+(?:[.,]\d+)?%?$/.test(body)) return 'N'; // "\u221289" in "\u221289 mV" is a number, not maths on its own
    if (body === '\u00b7' || body === '\u2022') return 'O'; // a lone middle dot or bullet separates ("B-LOC · O · O"); "a · b = c" is still an equation
    if ((UNI_RE.test(body.normalize('NFD')) && !wordy(body)) || POW_RE.test(body)) return 'M';
    if (OP_TOK.test(body)) return 'O';
    if (NUM_TOK.test(body)) return 'N';
    if (VAR_TOK.test(body) || FN_TOK.test(body)) return 'V';
    return 'X';
  }

  function autoMath(s, hold, hadMath) {
    var found = hadMath;
    function put(tex) { found = true; return hold(mathSpan(tex, false).replace('class="als-math"', 'class="als-math als-math-auto"')); } // marked for the render check
    // rules 1 and 2: the longest run of maths-like tokens around at least one unmistakable one
    var parts = s.split(/(\s+)/), out = [], i = 0;
    while (i < parts.length) {
      var tok = parts[i];
      if (i % 2 === 1 || !tok) { out.push(tok); i++; continue; }
      var j = i, kinds = [];
      while (j < parts.length) {
        var t = parts[j];
        if (!t || t.indexOf('\u0000') > -1 || t.indexOf('](') > -1 || /^https?:/.test(t)) break;
        var p = peel(t), k = kind(p.body || t.replace(/[.,;:!?]+$/, ''), j >= 2 ? peel(parts[j - 2]).body : '');
        if (k === 'X' || (k === 'C' && j > i)) break;
        kinds.push(k);
        j += 2;
        if (k === 'C' || /[.;:!?"'”’»›؛؟]/.test(p.post) || /\n/.test(parts[j - 1] || '')) break;
      }
      var n = kinds.length;
      /* a letter right before a number, with no operator between, is a word ("A 255 × 255 image"), not a factor */
      if (n > 1 && kinds[0] === 'V' && kinds[1] === 'N' && /^[A-Za-z]$/.test(peel(tok).body)) n = 0;
      while (n > 0 && kinds[n - 1] === 'O') n--;                    // no trailing operator
      var lead = kinds[0] === 'O' && !(tok === '-' && n > 1);       // no leading operator, except a minus sign
      if (!lead && n > 0 && kinds.slice(0, n).some(function (x) { return x === 'M' || x === 'C'; })) {
        var q = peel(parts.slice(i, i + 2 * n - 1).join(''));
        out.push(q.pre + put(kinds[0] === 'C' ? '\\mathrm{' + uniToTex(q.body) + '}' : uniToTex(q.body)) + q.post);
        i += 2 * n - 1;
      } else { out.push(tok); i++; }
    }
    s = out.join('');
    // rule 3: equations of simple terms
    s = s.replace(EQ_RE, function (all, lead2, eq) {
      if (/^[A-Za-z]\s?=\s?[A-Za-z]{2,}/.test(eq)) return all;
      return lead2 + put(uniToTex(eq));
    });
    // rule 4: numbers, only where the text already has maths
    if (found) {
      s = s.replace(/(^|\n)(\s*\d+[.)])(?=\s)/g, function (m, x, y) { return x + y.replace(/\d/g, function (d) { return String.fromCharCode(0xE000 + +d); }); }); // protect list markers
      s = s.replace(NUM_RE, function (all, lead3, num) {
        if (/^\d{4}$/.test(num) && +num >= 1000 && +num <= 2100) return all; // years
        return lead3 + put(num.replace('%', '\\%').replace(/,(?=\d)/, '{,}'));
      });
      s = s.replace(/[\uE000-\uE009]/g, function (c) { return String(c.charCodeAt(0) - 0xE000); });
    }
    return s;
  }
  ALS.autoMathOn = true;

  /* ---------------- Markdown-lite ---------------- */
  function inline(s) {
    // s is already escaped. Order matters: links, bold, italic.
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, function (_, t, u) {
      return '<a href="' + u + '" target="_blank" rel="noopener noreferrer">' + t + '</a>';
    });
    s = s.replace(/\*\*([^*]+?)\*\*/g, '<strong>$1</strong>');
    s = s.replace(/(^|[^*\w])\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\w)/g, '$1<em>$2</em>');
    s = s.replace(/(^|[\s(])_(?!\s)([^_\n]+?)(?<!\s)_(?=[\s).,;:!?]|$)/g, '$1<em>$2</em>');
    return s;
  }

  /* Right-to-left pages: a left-to-right run (Latin words, ions such as Na⁺, a signed number with its unit such as
     −70 mV) is isolated so its characters keep their order and do not trade places with the Arabic around it.
     A number and its unit are joined by a no-break space so they never wrap apart. HTML gets <bdi dir="ltr">;
     plain strings (SVG labels) get the Unicode isolates LRI…PDI. */
  var LTR_CH = '[A-Za-z0-9\u00c0-\u024f\u0370-\u03ff\u1f00-\u1fff\u2070-\u209f\u00b2\u00b3\u00b9\u00b5\u00b0\u2126]';
  var LTR_TOK = '[+\\-\u2212\u00b1]?' + LTR_CH + '+(?:[.,:/\\-\u2013\u00b7\u22c5\u00d7\u202f]' + LTR_CH + '+)*%?';
  var LTR_RUN = new RegExp(LTR_TOK + '(?:[ \u00a0]+' + LTR_TOK + ')*', 'g');
  function glueUnits(run) { return run.replace(/(\d%?)[ ](?=[A-Za-z\u00b5\u00b0\u2126%])/g, '$1\u00a0'); }
  function needsIsolate(run) { return /[A-Za-z\u0370-\u03ff\u2070-\u209f\u00b2\u00b3\u00b9+\-\u2212\u00b1]/.test(run); }
  /* a number grouped with spaces ("20 000", "1 500 000") is one number: a narrow no-break space between the groups
     keeps it on one line and, being a number separator, keeps it one left-to-right run in right-to-left text
     (with a plain space an Arabic page shows "000 20") */
  var THOUSANDS = /(^|[^\d.,\u202f])(\d{1,3})((?:[ \u00a0]\d{3})+)(?![\d])/g;
  function groupDigits(t) { return t.replace(THOUSANDS, function (all, pre, head, rest) { return pre + head + rest.replace(/[ \u00a0]/g, '\u202f'); }); }
  ALS.groupDigits = groupDigits;
  ALS.bidiText = function (str) {
    if (/\d[ \u00a0]\d{3}/.test(str)) str = groupDigits(String(str));
    if (!ALS.rtl || !/[\u0590-\u08ff]/.test(str)) return str;
    return String(str).replace(LTR_RUN, function (run, off, all) {
      var gap = off > 0 && /[\u0621-\u064a]/.test(all.charAt(off - 1)) ? '\u2009' : '';
      return gap + (needsIsolate(run) ? '\u2066' + glueUnits(run) + '\u2069' : run);
    });
  };
  /* On every page a number keeps its unit on the same line ("-70 mV", "37 °C", "5 %"): a no-break space, outside
     code and maths. Only known unit symbols, so "3 more" is left alone. */
  var UNIT_GAP = /(\d)[ ](?=(?:[pnuµmckMG]?(?:V|A|s|Hz|m|g|L|W|J|Ω|S|F|M|mol|Pa|K)|°C?|%|mmHg|bpm)(?![A-Za-z]|\.\d))/g;
  function glueAll(html) {
    if (!/\d[ \u00a0]/.test(html)) return html;
    var skip = null, depth = 0;
    return html.split(/(<[^>]+>)/).map(function (part) {
      if (part.charAt(0) === '<') {
        var m = part.match(/^<(\/?)([a-zA-Z]+)/);
        if (m) {
          var tag = m[2].toLowerCase();
          if (skip) { if (tag === skip) depth += m[1] ? -1 : 1; if (depth === 0) skip = null; }
          else if (!m[1] && (tag === 'code' || tag === 'pre' || (tag === 'span' && /als-math/.test(part)))) { skip = tag; depth = 1; }
        }
        return part;
      }
      return skip ? part : groupDigits(part).replace(UNIT_GAP, '$1\u00a0');
    }).join('');
  }
  ALS.glueUnits = glueAll;
  ALS.bidiHtml = function (html) {
    html = glueAll(html);
    if (!ALS.rtl) return html;
    if (!/[\u0590-\u08ff]/.test(html)) {
      /* a run with no right-to-left text at all (a table cell "+67 mV", "Na⁺", a Latin label) on a right-to-left
         page: one left-to-right isolate, or its signs and superscripts land on the wrong side */
      var plain = html.replace(/<[^>]+>/g, '');
      if (!plain || /<(?:p|div|ul|ol|li|pre|table|h\d|blockquote|bdi)\b/i.test(html) || !needsIsolate(plain)) return html;
      return '<bdi dir="ltr">' + html + '</bdi>';
    }
    var skip = null, depth = 0;
    return html.split(/(<[^>]+>)/).map(function (part) {
      if (part.charAt(0) === '<') {
        var m = part.match(/^<(\/?)([a-zA-Z]+)/);
        if (m) {
          var tag = m[2].toLowerCase();
          if (skip) { if (tag === skip) depth += m[1] ? -1 : 1; if (depth === 0) skip = null; }
          else if (!m[1] && (tag === 'code' || tag === 'bdi' || tag === 'pre' || (tag === 'span' && /als-math/.test(part)))) { skip = tag; depth = 1; }
        }
        return part;
      }
      if (skip || !part) return part;
      return part.replace(LTR_RUN, function (run, off, all) {
        var gap = off > 0 && /[\u0621-\u064a]/.test(all.charAt(off - 1)) ? '\u2009' : '';
        return gap + (needsIsolate(run) ? '<bdi dir="ltr">' + glueUnits(run) + '</bdi>' : run);
      });
    }).join('')
      /* a unit right after inline maths ("$[K^+] = 5$ mM") stays with it: one isolate, joined by a no-break space */
      .replace(/(<span class="als-math"[^>]*>[^<]*<\/span>)[  ]+(?:<bdi dir="ltr">)?([A-Za-zµ°Ω%][^<\s]{0,7})(?:<\/bdi>)?(?=[\s<.,;:،؛]|$)/g,
        function (all, mathEl, unit) { return /^[A-Za-zµ°Ω%][A-Za-zµ°Ω²³⁻¹\/·]*$/.test(unit) ? '<bdi dir="ltr">' + mathEl + ' ' + unit + '</bdi>' : all; });
  };

  /* Render a rich-text string to safe HTML. opts.inline = no paragraph wrapping; opts.plain = no automatic maths. */
  ALS.md = function (text, opts) {
    opts = opts || {};
    if (text == null) return '';
    var store = [];
    var hold = function (html) { store.push(html); return '\u0000' + (store.length - 1) + '\u0000'; };
    var s = String(text).replace(/\r\n?/g, '\n').replace(/[\u0000\uE000-\uE009]/g, '');

    s = s.replace(/`([^`\n]+)`/g, function (_, c) { return hold('<code>' + ALS.esc(c) + '</code>'); });
    var nCode = store.length;
    s = s.replace(MATH_RE, function (m, d1, d2, i1, i2, env, envName, i3) {
      if (d1 != null) return hold(mathSpan(d1.trim(), true));
      if (d2 != null) return hold(mathSpan(d2.trim(), true));
      if (env != null) return hold(mathSpan(env.trim(), true));
      return hold(mathSpan((i1 != null ? i1 : i2 != null ? i2 : i3).trim(), false));
    });
    if (ALS.autoMathOn && !opts.plain) s = autoMath(s, hold, store.length > nCode);
    s = ALS.esc(s);

    var out;
    if (opts.inline) {
      out = inline(s).replace(/\n/g, '<br>');
    } else {
      out = s.split(/\n{2,}/).map(function (block) {
        var lines = block.split('\n');
        if (lines.every(function (l) { return /^\s*[-*•]\s+/.test(l); })) {
          return '<ul>' + lines.map(function (l) { return '<li>' + inline(l.replace(/^\s*[-*•]\s+/, '')) + '</li>'; }).join('') + '</ul>';
        }
        if (lines.every(function (l) { return /^\s*\d+[.)]\s+/.test(l); })) {
          return '<ol>' + lines.map(function (l) { return '<li>' + inline(l.replace(/^\s*\d+[.)]\s+/, '')) + '</li>'; }).join('') + '</ol>';
        }
        var trimmed = block.trim();
        if (/^\u0000\d+\u0000$/.test(trimmed) && store[+trimmed.slice(1, -1)].indexOf('als-math-display') > -1) return trimmed;
        return '<p>' + inline(block).replace(/\n/g, '<br>') + '</p>';
      }).join('');
    }
    return ALS.bidiHtml(out.replace(/\u0000(\d+)\u0000/g, function (_, i) { return store[+i]; }));
  };

  /* Plain text of a rich string (browser tab title, outlines, word counts). */
  ALS.plain = function (text) {
    return String(text == null ? '' : text).replace(/\$\$?|\*\*|`/g, '').replace(/\\[a-zA-Z]+\s?/g, ' ').replace(/[{}]/g, '').replace(/\s+/g, ' ').trim();
  };
  ALS.words = function (text) { var p = ALS.plain(text); return p ? p.split(/\s+/).length : 0; };

  /* Set rich HTML on an element and typeset its maths. */
  ALS.rich = function (node, text, opts) {
    node.innerHTML = ALS.md(text, opts);
    if (!opts || !opts.noClass) node.classList.add('als-rich');
    ALS.renderMath(node);
    return node;
  };

  ALS.renderMath = function (root) {
    var nodes = ALS.$$('.als-math:not([data-done])', root || document);
    if (nodes.length) {
      if (!window.katex) {
        nodes.forEach(function (n) { n.classList.add('als-math-raw'); });
        ALS.loadKatex();
      } else {
        nodes.forEach(function (n) {
          try {
            window.katex.render(n.getAttribute('data-tex'), n, { displayMode: n.getAttribute('data-display') === '1', throwOnError: false, strict: 'ignore', macros: ALS.macros });
            n.classList.remove('als-math-raw');
            n.setAttribute('data-done', '1');
          } catch (e) { n.classList.add('als-math-raw'); }
        });
      }
    }
    ALS.fitMath(root);
  };

  /* Display maths never scrolls. A formula wider than its box is first scaled down to 80 %; if that is not
     enough it is set again so that it may break after its relations and binary operators (=, +, …) like a
     line of text, centred; only a part that cannot break is then scaled further, to half size at most. */
  var MATH_FLOOR = 0.8;
  function setWrapped(n, on) {
    if (!window.katex || n.classList.contains('is-wrapped') === on) return;
    var tex = n.getAttribute('data-tex');
    try {
      window.katex.render(on ? '\\displaystyle ' + tex : tex, n, { displayMode: !on, throwOnError: false, strict: 'ignore', macros: ALS.macros });
      n.classList.toggle('is-wrapped', on);
    } catch (e) { /* keep the display form */ }
  }
  ALS.fitMath = function (root) {
    ALS.$$('.als-math-display[data-done]', root || document).forEach(function (n) {
      n.style.fontSize = '';
      setWrapped(n, false);
      var avail = n.clientWidth, need = n.scrollWidth;
      if (!(avail > 0 && need > avail + 1)) return;
      var k = avail / need * 0.985;
      if (k >= MATH_FLOOR) { n.style.fontSize = k.toFixed(3) + 'em'; return; }
      setWrapped(n, true);
      avail = n.clientWidth; need = n.scrollWidth;
      if (avail > 0 && need > avail + 1) n.style.fontSize = Math.max(0.5, avail / need * 0.985).toFixed(3) + 'em';
    });
    /* inline maths stays on one line ("x = 6" never splits at "="), unless it is wider than its column */
    ALS.$$('.als-math:not(.als-math-display)[data-done]', root || document).forEach(function (n) {
      n.classList.remove('may-break');
      var box = n.closest('p, li, td, th, div, dd, figcaption');
      if (box && box.clientWidth && n.getBoundingClientRect().width > box.clientWidth) n.classList.add('may-break');
    });
  };
  var fitTimer;
  window.addEventListener('resize', function () { clearTimeout(fitTimer); fitTimer = setTimeout(function () { ALS.fitMath(document); }, 150); });
  /* KaTeX loads some fonts only when a formula first needs them (\big, large operators): a formula fitted before
     its font arrived is wider afterwards, so it is fitted again */
  if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', function () { ALS.fitMath(document); });

  ALS.loadKatex = function () {
    if (ALS._katexLoading || window.katex) return;
    ALS._katexLoading = true;
    document.head.appendChild(ALS.el('link', { rel: 'stylesheet', href: KATEX + 'katex.min.css', crossorigin: 'anonymous' }));
    var sc = ALS.el('script', { src: KATEX + 'katex.min.js', crossorigin: 'anonymous', defer: true });
    sc.onload = function () { ALS.renderMath(document); document.dispatchEvent(new Event('als:math')); };
    sc.onerror = function () { ALS._katexFailed = true; /* offline: TeX stays readable as raw text */ };
    document.head.appendChild(sc);
  };

  /* ---------------- code highlighting (small, generic) ---------------- */
  var KW = {
    py: 'and as assert async await break class continue def del elif else except False finally for from global if import in is lambda None nonlocal not or pass raise return True try while with yield match case self',
    js: 'async await break case catch class const continue debugger default delete do else export extends false finally for from function if import in instanceof let new null of return super switch this throw true try typeof undefined var void while yield interface type enum implements',
    c: 'auto break case char const continue default do double else enum extern float for goto if inline int long register return short signed sizeof static struct switch typedef union unsigned void volatile while bool true false nullptr class public private protected template typename namespace using new delete virtual override std include define',
    java: 'abstract boolean break byte case catch char class continue default do double else enum extends final finally float for if implements import instanceof int interface long new null package private protected public return short static super switch this throw throws true false try void while var record',
    sql: 'select from where group by order having join inner left right outer on as insert into values update set delete create table primary key foreign references not null and or in is distinct limit offset union all exists case when then else end count sum avg min max',
    r: 'if else repeat while function for in next break TRUE FALSE NULL Inf NaN NA library return',
    sh: 'if then else elif fi for while do done case esac in function return export local echo cd exit',
    m: 'function end if else elseif for while switch case otherwise return break continue true false',
    hs: 'case class data deriving do else if import in infix instance let module newtype of then type where',
    rs: 'as break const continue crate else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while async await dyn'
  };
  var FAMILY = { python: 'py', py: 'py', javascript: 'js', js: 'js', typescript: 'js', ts: 'js', json: 'js', c: 'c', cpp: 'c', 'c++': 'c', h: 'c', csharp: 'java', cs: 'java', java: 'java', kotlin: 'java', go: 'c', sql: 'sql', r: 'r', bash: 'sh', sh: 'sh', shell: 'sh', matlab: 'm', octave: 'm', haskell: 'hs', rust: 'rs', rs: 'rs' };
  var LINE_COMMENT = { py: '#', r: '#', sh: '#', sql: '--', hs: '--', m: '%' };

  ALS.highlight = function (code, lang) {
    var fam = FAMILY[String(lang || '').toLowerCase()] || 'js';
    var kws = {};
    (KW[fam] || '').split(' ').forEach(function (k) { kws[fam === 'sql' ? k.toLowerCase() : k] = 1; });
    var lc = LINE_COMMENT[fam] || '//';
    var lines = String(code).replace(/\r\n?/g, '\n').replace(/\t/g, '    ').split('\n');
    var inBlock = false;
    return lines.map(function (line) {
      var out = '', i = 0;
      while (i < line.length) {
        if (inBlock) {
          var end = line.indexOf('*/', i);
          if (end < 0) { out += '<span class="tok-c">' + ALS.esc(line.slice(i)) + '</span>'; i = line.length; }
          else { out += '<span class="tok-c">' + ALS.esc(line.slice(i, end + 2)) + '</span>'; i = end + 2; inBlock = false; }
          continue;
        }
        var rest = line.slice(i);
        if (rest.indexOf(lc) === 0) { out += '<span class="tok-c">' + ALS.esc(rest) + '</span>'; break; }
        if (lc === '//' && rest.indexOf('/*') === 0) { inBlock = true; continue; }
        var m = rest.match(/^("(?:\\.|[^"\\])*"?|'(?:\\.|[^'\\])*'?|`(?:\\.|[^`\\])*`?)/);
        if (m) { out += '<span class="tok-s">' + ALS.esc(m[0]) + '</span>'; i += m[0].length; continue; }
        m = rest.match(/^\d+(?:\.\d+)?(?:e[+-]?\d+)?/i);
        if (m && !/[\w]/.test(line[i - 1] || '')) { out += '<span class="tok-n">' + m[0] + '</span>'; i += m[0].length; continue; }
        m = rest.match(/^[A-Za-z_][\w]*/);
        if (m) {
          var w = m[0], key = fam === 'sql' ? w.toLowerCase() : w;
          out += kws[key] ? '<span class="tok-k">' + w + '</span>' : ALS.esc(w);
          i += w.length; continue;
        }
        out += ALS.esc(line[i]); i++;
      }
      return out || ' ';
    });
  };

  /* ---------------- SVG sanitising (diagram slides) ----------------
     allowHtml keeps <foreignObject>; only for drawings this toolkit generates itself, whose labels are escaped. */
  ALS.safeSvg = function (svgText, allowHtml) {
    try {
      svgText = String(svgText);
      // without the SVG namespace the parser makes plain XML elements, which neither render nor take styles
      if (!/<svg\b[^>]*\sxmlns=/.test(svgText)) svgText = svgText.replace(/<svg\b/, '<svg xmlns="http://www.w3.org/2000/svg"');
      var doc = new DOMParser().parseFromString(svgText, 'image/svg+xml');
      var svg = doc.documentElement;
      if (!svg || svg.nodeName.toLowerCase() !== 'svg' || doc.getElementsByTagName('parsererror').length) return null;
      var walk = function (n) {
        Array.prototype.slice.call(n.children || []).forEach(function (c) {
          var name = c.nodeName.toLowerCase();
          if (name === 'script' || name === 'iframe' || (name === 'foreignobject' && !allowHtml)) { c.remove(); return; }
          Array.prototype.slice.call(c.attributes).forEach(function (a) {
            var an = a.name.toLowerCase();
            if (an.indexOf('on') === 0) c.removeAttribute(a.name);
            if ((an === 'href' || an === 'xlink:href') && /^\s*javascript:/i.test(a.value)) c.removeAttribute(a.name);
          });
          walk(c);
        });
      };
      Array.prototype.slice.call(svg.attributes).forEach(function (a) { if (a.name.toLowerCase().indexOf('on') === 0) svg.removeAttribute(a.name); });
      walk(svg);
      return document.importNode(svg, true);
    } catch (e) { return null; }
  };

  /* ---------------- keyboard ----------------
     One dispatcher for the page. A later ALS.onKey map overrides an earlier one for the same key, so a page's
     own keys win over the core ones. Single-key shortcuts (a printable character with no modifier: letters,
     digits, punctuation) can be switched off and the choice is remembered for every page (WCAG 2.1.4).
     Arrow keys, Space, Enter, Page Up/Down, Home, End, Backspace and Escape always work. */
  var KEYMAP = {};
  ALS.isSingleKey = function (key) { return typeof key === 'string' && key.length === 1 && key !== ' '; };
  ALS.shortcutsOn = function () { return ALS.store.globalGet('keys', '1') !== '0'; };
  ALS.setShortcuts = function (on) {
    ALS.store.globalSet('keys', on ? '1' : '0');
    document.dispatchEvent(new Event('als:keys'));
  };
  /* Which handler a key event triggers, or null. Pure, so it can be tested without a browser. */
  ALS.keyAction = function (e, map, shortcutsOn) {
    var t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable)) return null;
    if (t && t.tagName === 'BUTTON' && (e.key === 'Enter' || e.key === ' ')) return null; // let the focused button act
    if (t && t.getAttribute && t.getAttribute('role') === 'switch' && (e.key === 'Enter' || e.key === ' ')) return null;
    if (e.ctrlKey || e.metaKey || e.altKey) return null;
    if (shortcutsOn === false && ALS.isSingleKey(e.key)) return null;
    return map[e.key] || null;
  };
  ALS.onKey = function (map) {
    Object.keys(map).forEach(function (k) { KEYMAP[k] = map[k]; });
    if (ALS._keysBound) return;
    ALS._keysBound = true;
    document.addEventListener('keydown', function (e) {
      if (document.querySelector && document.querySelector('dialog[open]')) return; // a modal dialog has the keys
      var fn = ALS.keyAction(e, KEYMAP, ALS.shortcutsOn());
      if (fn) { e.preventDefault(); fn(e); }
    });
  };

  /* Keys a page documents in the help dialog: [{ keys: ['N'], what: 'Notes' }, …]. Single-key entries are
     shown struck through while single-key shortcuts are off. */
  ALS.helpKeys = [];
  ALS.helpSections = [];
  function kbd(k) { return ALS.el('kbd', { class: 'als-kbd', text: k }); }
  ALS.help = function () {
    var old = ALS.$('#als-help'); if (old) old.remove();
    var on = ALS.shortcutsOn();
    var dlg = ALS.el('dialog', { id: 'als-help', class: 'als-dialog', 'aria-labelledby': 'als-help-title' });
    var sw = ALS.switchEl(on, T('Single-key shortcuts'), function (v) { ALS.setShortcuts(v); paintKeys(); });
    sw.id = 'als-keys-switch';
    var list = ALS.el('dl', { class: 'als-keys' });
    function paintKeys() {
      var now = ALS.shortcutsOn();
      list.innerHTML = '';
      ALS.helpKeys.concat(coreKeys()).forEach(function (h) {
        if (!h) return;
        var single = h.single != null ? !!h.single : h.keys.every(function (k) { return ALS.isSingleKey(k); });
        var dt = ALS.el('dt', { class: single && !now ? 'is-off' : '' }, h.keys.map(kbd));
        list.appendChild(dt);
        list.appendChild(ALS.el('dd', { class: single && !now ? 'is-off' : '', text: h.what + (single && !now ? ' (' + T('off') + ')' : '') }));
      });
    }
    paintKeys();
    var body = [
      ALS.el('div', { class: 'als-dialog-head' }, [
        ALS.el('div', {}, [
          ALS.el('h2', { class: 'als-dialog-title', id: 'als-help-title', text: T('Keyboard shortcuts and settings') }),
          ALS.el('p', { class: 'als-dialog-desc', text: T('Arrow keys, Space, Enter, Page Up, Page Down, Home and End always work.') })
        ]),
        ALS.iconBtn('x', T('Close'), function () { dlg.close(); }, 'als-btn--sm')
      ]),
      ALS.el('div', { class: 'als-switch-row' }, [ALS.el('label', { class: 'als-label', for: 'als-keys-switch', text: T('Single-key shortcuts') }), sw]),
      ALS.el('p', { class: 'als-field-hint', style: 'margin:0', text: T('Letter and number keys act on the page. Turn this off if you use speech input or a screen reader.') })
    ];
    ALS.helpSections.forEach(function (fn) { var n = fn(dlg); if (n) body.push(n); });
    body.push(ALS.el('h3', { text: T('Keys') }), list);
    body.forEach(function (n) { dlg.appendChild(n); });
    dlg.addEventListener('close', function () { dlg.remove(); var b = ALS.$('#als-help-btn'); if (b) b.focus(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); }); // click on the backdrop
    document.body.appendChild(dlg);
    try { dlg.showModal(); } catch (e) { dlg.setAttribute('open', ''); }
    /* focus the title, not the Close button: its tooltip would pop up on open */
    var ttl = ALS.$('#als-help-title', dlg); if (ttl) { ttl.setAttribute('tabindex', '-1'); ttl.focus(); }
    return dlg;
  };
  function coreKeys() {
    return [
      { keys: ['Z'], what: T('Focus mode: hide all panels') },
      POMO_KINDS[(ALS.data || {}).kind] ? { keys: ['M'], what: T('Pomodoro timer') } : null,
      { keys: ['?'], what: T('Keyboard shortcuts and settings') }
    ];
  }

  /* shadcn-style switch: <button role="switch" aria-checked>. onchange(bool) runs after each toggle. */
  ALS.switchEl = function (checked, label, onchange) {
    var b = ALS.el('button', { type: 'button', role: 'switch', class: 'als-switch', 'aria-checked': String(!!checked), 'aria-label': label });
    b.addEventListener('click', function () {
      var v = b.getAttribute('aria-checked') !== 'true';
      b.setAttribute('aria-checked', String(v));
      if (onchange) onchange(v);
    });
    return b;
  };

  /* ---------------- tooltips: one bubble for every [data-tip], on hover and on keyboard focus ---------------- */
  var tipTimer = null, tipFor = null;
  function tipEl(target) {
    var t = ALS.$('#als-tooltip');
    if (!t) t = ALS.el('div', { id: 'als-tooltip', class: 'als-tooltip', role: 'tooltip' });
    // inside a modal dialog the bubble must live in the dialog (the top layer), or it is drawn underneath
    var host = (target.closest && target.closest('dialog[open]')) || document.body;
    if (t.parentNode !== host) host.appendChild(t);
    return t;
  }
  function showTip(target) {
    var text = target.getAttribute('data-tip'); if (!text) return;
    var t = tipEl(target);
    t.textContent = text;
    tipFor = target;
    var label = target.getAttribute('aria-label') || '';
    if (label !== text && !target.getAttribute('aria-describedby')) { target.setAttribute('aria-describedby', 'als-tooltip'); target._tipDesc = true; }
    var r = target.getBoundingClientRect();
    t.style.left = '0px'; t.style.top = '0px';
    t.setAttribute('data-show', 'true');
    var w = t.offsetWidth, h = t.offsetHeight;
    var x = Math.max(8, Math.min(window.innerWidth - w - 8, r.left + r.width / 2 - w / 2));
    var y = r.top - h - 8;
    if (y < 8) y = r.bottom + 8;
    t.style.left = Math.round(x) + 'px'; t.style.top = Math.round(y) + 'px';
    /* a control whose tip changes while the bubble is up (the Pomodoro button when a phase ends) updates it */
    if (window.MutationObserver) {
      if (tipObs) tipObs.disconnect();
      tipObs = new MutationObserver(function () { if (tipFor === target) { var nt = target.getAttribute('data-tip'); if (nt) t.textContent = nt; else hideTip(); } });
      tipObs.observe(target, { attributes: true, attributeFilter: ['data-tip'] });
    }
  }
  var tipObs = null;
  function hideTip() {
    if (tipObs) { tipObs.disconnect(); tipObs = null; }
    clearTimeout(tipTimer);
    var t = ALS.$('#als-tooltip'); if (t) t.removeAttribute('data-show');
    if (tipFor && tipFor._tipDesc) { tipFor.removeAttribute('aria-describedby'); tipFor._tipDesc = false; }
    tipFor = null;
  }
  function tipTarget(e) { return e.target && e.target.closest ? e.target.closest('[data-tip]') : null; }
  document.addEventListener('pointerover', function (e) {
    var t = tipTarget(e); if (!t || t === tipFor) return;
    hideTip(); tipTimer = setTimeout(function () { showTip(t); }, 450);
  });
  document.addEventListener('pointerout', function (e) { var t = tipTarget(e); if (t && (!e.relatedTarget || !t.contains(e.relatedTarget))) hideTip(); });
  document.addEventListener('focusin', function (e) { var t = tipTarget(e); hideTip(); if (t && t.matches && t.matches(':focus-visible')) showTip(t); });
  document.addEventListener('focusout', hideTip);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hideTip(); }, true);
  window.addEventListener('scroll', hideTip, { passive: true });

  /* ---------------- icons ---------------- */
  var P = {
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    shuffle: '<path d="M16 3h5v5M4 20 21 3M21 16v5h-5M15 15l6 6M4 4l5 5"/>',
    download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/>',
    print: '<path d="M6 9V2h12v7M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/>',
    left: '<path d="m15 18-6-6 6-6"/>',
    right: '<path d="m9 18 6-6-6-6"/>',
    grid: '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>',
    expand: '<path d="M8 3H5a2 2 0 0 0-2 2v3M21 8V5a2 2 0 0 0-2-2h-3M3 16v3a2 2 0 0 0 2 2h3M16 21h3a2 2 0 0 0 2-2v-3"/>',
    shrink: '<path d="M8 3v3a2 2 0 0 1-2 2H3M21 8h-3a2 2 0 0 1-2-2V3M3 16h3a2 2 0 0 1 2 2v3M16 21v-3a2 2 0 0 1 2-2h3"/>',
    rotate: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    x: '<path d="M18 6 6 18M6 6l12 12"/>',
    bulb: '<path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/>',
    eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    notes: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
    play: '<path d="m6 4 14 8-14 8z"/>',
    pause: '<path d="M7 4h3v16H7zM14 4h3v16h-3z"/>',
    panelTop: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18"/>',
    panelLeft: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18"/>',
    panelBottom: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 15h18"/>',
    zen: '<path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/>',
    timer: '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2 2M9 2h6"/>',
    target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    book: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>',
    layers: '<path d="m12 2 9 5-9 5-9-5z"/><path d="m3 12 9 5 9-5M3 17l9 5 9-5"/>',
    down: '<path d="m6 9 6 6 6-6"/>',
    help: '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>',
    hourglass: '<path d="M5 22h14M5 2h14M17 22v-4.2a2 2 0 0 0-.6-1.4L12 12l-4.4 4.4a2 2 0 0 0-.6 1.4V22M7 2v4.2a2 2 0 0 0 .6 1.4L12 12l4.4-4.4a2 2 0 0 0 .6-1.4V2"/>',
    info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
    alert: '<circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/>',
    pencil: '<path d="M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    trash: '<path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6"/>',
    up: '<path d="m18 15-6-6-6 6"/>',
    minus: '<path d="M5 12h14"/>',
    plus: '<path d="M12 5v14M5 12h14"/>'
  };
  ALS.icon = function (name) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (P[name] || '') + '</svg>';
  };
  ALS.iconBtn = function (name, label, onclick, extraClass) {
    return ALS.el('button', { type: 'button', class: 'als-btn als-btn--ghost als-iconbtn ' + (extraClass || ''), 'aria-label': label, 'data-tip': label, html: ALS.icon(name), onclick: onclick });
  };

  /* ---------------- fonts + mode ---------------- */
  var root = document.documentElement;
  var media = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  /* Web fonts load when online; theme.css falls back to system fonts offline. */
  var FONTS = {
    ltr: 'https://fonts.googleapis.com/css2?family=Geist:wght@400..700&family=Geist+Mono:wght@400..600&display=swap',
    rtl: 'https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap'
  };
  ALS.loadFonts = function () {
    ['ltr', 'rtl'].forEach(function (k) {
      if ((k === 'rtl' && !ALS.rtl) || ALS.$('link[data-als-fonts="' + k + '"]')) return;
      document.head.appendChild(ALS.el('link', { rel: 'stylesheet', href: FONTS[k], 'data-als-fonts': k }));
    });
    setTimeout(function () { ALS.fitMath(document); }, 400);
  };

  ALS.applyMode = function () {
    var pref = ALS.store.globalGet('mode', 'auto');
    var asked = /[?&]mode=(light|dark)(?:&|$)/.exec((typeof location !== 'undefined' && location.search) || ''); // ?mode= for screenshots and checks; not stored
    if (asked) pref = asked[1];
    var dark = pref === 'dark' || (pref === 'auto' && media && media.matches);
    root.setAttribute('data-als-mode', dark ? 'dark' : 'light');
    var btn = ALS.$('#als-mode-btn');
    if (btn) {
      btn.innerHTML = ALS.icon(dark ? 'sun' : 'moon');
      btn.setAttribute('aria-label', dark ? T('Switch to light mode') : T('Switch to dark mode'));
      btn.setAttribute('data-tip', btn.getAttribute('aria-label'));
    }
  };
  if (media && media.addEventListener) media.addEventListener('change', ALS.applyMode);

  /* ---------------- collapsible panels ----------------
     A panel is any element tagged with ALS.panel(id, node). Ids: header, sidebar, controls, status.
     Hidden panels are listed in <html data-als-hide="…"> and remembered per page kind. */
  ALS.panels = {};
  var PANEL_META = {
    header: ['panelTop', 'Header'], sidebar: ['panelLeft', 'Sidebar'], controls: ['panelBottom', 'Controls'], status: ['up', 'Status bar']
  };
  function hideKey() { return 'hide:' + ((ALS.data && ALS.data.kind) || 'page'); }
  function hiddenList() { return (root.getAttribute('data-als-hide') || '').split(' ').filter(Boolean); }
  function others() { return Object.keys(ALS.panels).filter(function (p) { return p !== 'status'; }); }
  function setHidden(list, persist) {
    root.setAttribute('data-als-hide', list.join(' '));
    if (persist !== false) ALS.store.globalSet(hideKey(), list.join(' '));
    ALS.$$('[data-panel-toggle]').forEach(function (b) { b.setAttribute('aria-pressed', String(list.indexOf(b.getAttribute('data-panel-toggle')) < 0)); });
    var z = ALS.$('#als-zen'); if (z) z.setAttribute('aria-pressed', String(ALS.isZen()));
    document.dispatchEvent(new Event('als:panels'));
    setTimeout(function () { ALS.fitMath(document); }, 60);
  }
  ALS.panel = function (id, node, label) {
    node.setAttribute('data-als-panel', id);
    ALS.panels[id] = label || T((PANEL_META[id] || [0, id])[1]);
    return node;
  };
  ALS.panelHidden = function (id) { return hiddenList().indexOf(id) > -1; };
  /* persist === false: a change for this view only (Present closes the outline), not remembered */
  ALS.togglePanel = function (id, show, persist) {
    var list = hiddenList(), at = list.indexOf(id);
    var want = show == null ? at > -1 : show;
    if (want && at > -1) list.splice(at, 1);
    if (!want && at < 0) list.push(id);
    setHidden(list, persist);
  };
  ALS.isZen = function () {
    var list = hiddenList(), o = others();
    return o.length > 0 && o.every(function (p) { return list.indexOf(p) > -1; });
  };
  ALS.zen = function () {
    var o = others(), list = hiddenList();
    if (!o.length) return;
    if (ALS.isZen()) {
      var before = ALS._beforeZen || [];
      setHidden(list.filter(function (p) { return o.indexOf(p) < 0 || before.indexOf(p) > -1; }));
    } else {
      ALS._beforeZen = list;
      setHidden(list.filter(function (p) { return o.indexOf(p) < 0; }).concat(o));
      ALS.toast(T('Focus mode: press Z to bring the panels back'));
    }
  };

  /* Full screen: ALS.fullscreen() toggles it; the top-bar button follows the state. */
  ALS.fullscreenOn = function () { return !!(document.fullscreenElement || document.webkitFullscreenElement); };
  ALS.fullscreenAvailable = function () { return !!(document.fullscreenEnabled || document.webkitFullscreenEnabled); };
  ALS.fullscreen = function () {
    var de = document.documentElement, p;
    try {
      if (ALS.fullscreenOn()) p = document.exitFullscreen ? document.exitFullscreen() : document.webkitExitFullscreen();
      else p = de.requestFullscreen ? de.requestFullscreen() : de.webkitRequestFullscreen();
      if (p && p.catch) p.catch(function () { ALS.toast(T('Full screen is not available here')); });
    } catch (e) { ALS.toast(T('Full screen is not available here')); }
  };
  function syncFullscreenBtn() {
    var b = document.getElementById('als-fs-btn'); if (!b) return;
    var on = ALS.fullscreenOn(), label = on ? T('Exit full screen') : T('Full screen');
    b.innerHTML = ALS.icon(on ? 'shrink' : 'expand');
    b.setAttribute('aria-label', label); b.setAttribute('data-tip', label); b.setAttribute('aria-pressed', String(on));
  }
  document.addEventListener('fullscreenchange', syncFullscreenBtn);
  document.addEventListener('webkitfullscreenchange', syncFullscreenBtn);

  /* Top bar: title, optional actions, full screen and the light/dark toggle. */
  ALS.topbar = function (actions) {
    var d = ALS.data;
    var bar = ALS.panel('header', ALS.el('header', { class: 'als-topbar' }));
    var shell = ALS.el('div', { class: 'als-shell' });
    var sub = d.subtitle || d.subject;
    var brand = ALS.el('div', { class: 'als-brand' }, [
      ALS.el('span', { class: 'als-brand-title', html: ALS.md(d.title, { inline: true }) }),
      sub ? ALS.el('span', { class: 'als-brand-sub', html: ALS.md(sub, { inline: true }) }) : null
    ]);
    shell.appendChild(brand);
    shell.appendChild(ALS.el('div', { class: 'als-spacer' }));
    (actions || []).forEach(function (a) { if (a) shell.appendChild(a); });
    if (ALS.fullscreenAvailable()) {
      var fsBtn = ALS.iconBtn('expand', T('Full screen'), ALS.fullscreen, 'als-noprint');
      fsBtn.id = 'als-fs-btn';
      shell.appendChild(fsBtn);
      setTimeout(syncFullscreenBtn, 0);
    }
    var modeBtn = ALS.iconBtn('moon', T('Switch to dark mode'), function () {
      var dark = root.getAttribute('data-als-mode') === 'dark';
      ALS.store.globalSet('mode', dark ? 'light' : 'dark');
      ALS.applyMode();
    }, 'als-noprint');
    modeBtn.id = 'als-mode-btn';
    shell.appendChild(modeBtn);
    shell.appendChild(ALS.iconBtn('up', T('Hide: {0}', T('Header')), function () { ALS.togglePanel('header', false); }, 'als-noprint als-panel-close'));
    bar.appendChild(shell);
    return bar;
  };

  /* ---------------- status bar ----------------
     ALS.dock([controls…]) returns the bottom dock: optional controls above the status bar.
     ALS.status([{ k: 'Slide', v: '4 / 12' }, …]) fills the middle of the bar. */
  var timer = { sec: 0, total: 0, running: true };
  function seg(cls, title, kids, onclick) {
    return ALS.el(onclick ? 'button' : 'span', { class: 'als-seg-item ' + (cls || ''), 'data-tip': title || null, 'aria-label': onclick && title ? title : null, type: onclick ? 'button' : null, onclick: onclick || null }, kids);
  }
  function ico(name) { return ALS.el('span', { class: 'i', html: ALS.icon(name) }); }
  ALS.status = function (items) {
    var box = ALS.$('#als-status-info'); if (!box) return;
    box.innerHTML = '';
    (items || []).forEach(function (it) {
      if (!it) return;
      box.appendChild(ALS.el('span', { class: 'als-seg-item' + (it.cls ? ' ' + it.cls : ''), 'data-tip': it.title || null, html: (it.k ? '<span class="k">' + ALS.esc(it.k) + '</span> ' : '') + '<span class="v">' + ALS.esc(it.v) + '</span>' }));
    });
  };
  function paintTimer() {
    var a = ALS.$('#als-timer'), c = ALS.$('#als-clock .v');
    if (a) {
      ALS.$('.v', a).textContent = ALS.clock(timer.sec);
      a.classList.toggle('is-paused', !timer.running);
      var tip = T('Study time on this page ({0} in total). Click to pause or resume.', ALS.clock(timer.total + timer.sec));
      a.setAttribute('data-tip', tip); a.setAttribute('aria-label', tip);
    }
    if (c) { var d = new Date(); c.textContent = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'); }
    paintPomo();
  }
  function tick() {
    if (!document.hidden && timer.running) { timer.sec++; if (timer.sec % 15 === 0) ALS.store.set('time', timer.total + timer.sec); }
    pomoTick();
    paintTimer();
    document.dispatchEvent(new Event('als:tick'));
  }
  ALS.elapsed = function () { return timer.sec; };

  /* ---------------- Pomodoro ----------------
     Focus rounds with short breaks and a long break after every fourth round. The state lives in
     localStorage under one key for every page (an end timestamp while running), so the timer keeps going
     when the learner moves from a lesson to flashcards. Off until the learner starts it; never blocks the
     page; sound is off unless switched on. Mounted on lesson, flashcard and trainer pages only. */
  var POMO_KINDS = { lesson: 1, deck: 1, quiz: 1 };
  var POMO = ALS.pomo = {
    defaults: function () { return { on: false, phase: 'focus', round: 1, running: false, end: 0, left: 25 * 60, lens: { focus: 25, short: 5, long: 15 }, every: 4, sound: false }; },
    clean: function (st) {
      var d = POMO.defaults();
      if (!st || typeof st !== 'object') return d;
      var lens = st.lens || {};
      ['focus', 'short', 'long'].forEach(function (k) { var v = +lens[k]; d.lens[k] = isFinite(v) && v >= 1 && v <= 180 ? Math.round(v) : d.lens[k]; });
      d.on = !!st.on; d.running = !!st.running; d.sound = !!st.sound;
      d.phase = st.phase === 'short' || st.phase === 'long' ? st.phase : 'focus';
      d.every = +st.every >= 2 && +st.every <= 8 ? Math.round(+st.every) : 4;
      d.round = Math.max(1, Math.min(d.every, Math.round(+st.round) || 1));
      d.end = +st.end || 0;
      d.left = isFinite(+st.left) && +st.left > 0 ? Math.round(+st.left) : POMO.length(d, d.phase);
      if (d.running && !d.end) d.running = false;
      return d;
    },
    length: function (st, phase) { return st.lens[phase] * 60; },
    /* the phase after the current one: focus -> short break, or the long break after `every` rounds; break -> focus */
    next: function (st) {
      if (st.phase === 'focus') return { phase: st.round >= st.every ? 'long' : 'short', round: st.round };
      return { phase: 'focus', round: st.phase === 'long' ? 1 : Math.min(st.every, st.round + 1) };
    },
    remaining: function (st, now) {
      if (st.running) return Math.max(0, Math.ceil((st.end - now) / 1000));
      return st.left;
    },
    start: function (st, now) { var x = POMO.clean(st); x.on = true; x.running = true; x.end = now + x.left * 1000; return x; },
    pause: function (st, now) { var x = POMO.clean(st); if (x.running) { x.left = Math.max(1, POMO.remaining(x, now)); x.running = false; x.end = 0; } return x; },
    reset: function (st) { var x = POMO.clean(st), d = POMO.defaults(); d.lens = x.lens; d.every = x.every; d.sound = x.sound; d.left = POMO.length(d, 'focus'); return d; },
    /* if the running phase is over, move to the next phase (waiting for the learner to start it) */
    advance: function (st, now) {
      var x = POMO.clean(st);
      if (!x.running || now < x.end) return { state: x, ended: null };
      var ended = x.phase, n = POMO.next(x);
      x.phase = n.phase; x.round = n.round; x.running = false; x.end = 0; x.left = POMO.length(x, n.phase);
      return { state: x, ended: ended, endedAt: st.end };
    },
    load: function () { var raw = ALS.store.globalGet('pomo', null); try { return POMO.clean(raw ? JSON.parse(raw) : null); } catch (e) { return POMO.defaults(); } },
    save: function (st) { ALS.store.globalSet('pomo', JSON.stringify(st)); }
  };
  function pomoMounted() { return !!ALS.$('#als-pomo'); }
  function phaseName(p) { return p === 'focus' ? T('Focus') : p === 'short' ? T('Short break') : T('Long break'); }
  function pomoTick() {
    if (!ALS.data || !POMO_KINDS[ALS.data.kind]) return;
    var st = POMO.load(), r = POMO.advance(st, Date.now());
    if (!r.ended) return;
    POMO.save(r.state);
    // a phase that ended long ago (page closed) changes the state but is not announced
    if (Date.now() - (r.endedAt || 0) < 10 * 60 * 1000) pomoNotice(r.ended, r.state);
  }
  function beep() {
    try {
      var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
      var ac = new AC(), o = ac.createOscillator(), g = ac.createGain();
      o.type = 'sine'; o.frequency.value = 660; o.connect(g); g.connect(ac.destination);
      g.gain.setValueAtTime(0.0001, ac.currentTime); g.gain.exponentialRampToValueAtTime(0.15, ac.currentTime + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + 0.6);
      o.start(); o.stop(ac.currentTime + 0.65);
    } catch (e) { /* no audio */ }
  }
  function pomoNotice(ended, st) {
    var n = ALS.$('#als-pomo-notice');
    if (!n) { n = ALS.el('div', { id: 'als-pomo-notice', class: 'als-pomo-notice als-noprint', role: 'status', 'aria-live': 'polite', hidden: true }); document.body.appendChild(n); }
    n.innerHTML = '';
    var lines = [];
    if (ended === 'focus') {
      lines.push(st.phase === 'long' ? T('{0} focus rounds done. Take a {1}-minute long break.', st.every, st.lens.long) : T('Focus time is over. Take a {0}-minute break.', st.lens.short));
      if (ALS.data && ALS.data.kind === 'lesson') lines.push(T('Before the break, say the last key point from memory.'));
    } else {
      lines.push(T('Break is over. Start the next focus round when you are ready.'));
    }
    lines.forEach(function (l) { n.appendChild(ALS.el('p', { text: l })); });
    // sit above the dock (lesson controls and status bar) so no control is covered
    var dock = ALS.$('.als-dock');
    n.style.bottom = Math.round(dock && dock.offsetHeight ? window.innerHeight - dock.getBoundingClientRect().top + 10 : 44) + 'px';
    n.appendChild(ALS.el('div', { class: 'als-row' }, [
      ALS.el('button', { type: 'button', class: 'als-btn als-btn--ghost als-btn--sm', text: T('Dismiss'), onclick: function () { n.hidden = true; } }),
      ALS.el('button', { type: 'button', class: 'als-btn als-btn--sm', text: st.phase === 'focus' ? T('Start focus') : T('Start break'), onclick: function () { n.hidden = true; POMO.save(POMO.start(POMO.load(), Date.now())); paintPomo(); } })
    ]));
    n.hidden = false;
    if (st.sound) beep();
    clearTimeout(ALS._pomoNoticeTimer);
    ALS._pomoNoticeTimer = setTimeout(function () { n.hidden = true; }, 60 * 1000);
    paintPomo();
  }
  function paintPomo() {
    var b = ALS.$('#als-pomo'); if (!b) return;
    var st = POMO.load(), left = POMO.remaining(st, Date.now());
    var v = ALS.$('.v', b);
    v.textContent = st.on ? ALS.clock(left) : '';
    v.hidden = !st.on;
    b.classList.toggle('is-on', st.on && st.running && st.phase === 'focus');
    b.classList.toggle('is-break', st.on && st.running && st.phase !== 'focus');
    b.classList.toggle('is-paused', st.on && !st.running);
    var label = st.on ? T('Pomodoro timer') + ': ' + phaseName(st.phase) + ', ' + ALS.clock(left) + (st.running ? '' : ' (' + T('paused') + ')') : T('Pomodoro timer') + ' (' + T('off') + ')';
    b.setAttribute('aria-label', label); b.setAttribute('data-tip', label);
    var pop = ALS.$('#als-pomo-pop');
    if (pop && !pop.hidden) paintPomoPop(pop, st, left);
  }
  function paintPomoPop(pop, st, left) {
    var t = ALS.$('.als-pomo-time', pop); if (t) t.textContent = ALS.clock(left);
    var ph = ALS.$('.als-pomo-phase-name', pop); if (ph) ph.textContent = phaseName(st.phase);
    var rd = ALS.$('.als-pomo-round', pop); if (rd) rd.textContent = T('Round {0} of {1}', st.round, st.every);
    var go = ALS.$('#als-pomo-go', pop);
    if (go) { go.textContent = st.running ? T('Pause') : (st.on && st.left < POMO.length(st, st.phase) ? T('Resume') : T('Start')); }
  }
  ALS.pomoToggle = function (force) {
    if (!pomoMounted()) return;
    var pop = ALS.$('#als-pomo-pop'), btn = ALS.$('#als-pomo');
    var open = force == null ? !(pop && !pop.hidden) : force;
    if (!open) { if (pop) { pop.hidden = true; } btn.setAttribute('aria-expanded', 'false'); return; }
    if (pop) pop.remove();
    var st = POMO.load();
    pop = ALS.el('div', { id: 'als-pomo-pop', class: 'als-popover als-noprint', role: 'dialog', 'aria-labelledby': 'als-pomo-title' });
    function update(fn) { POMO.save(fn(POMO.load(), Date.now())); paintPomo(); }
    function lenInput(key, label) {
      var id = 'als-pomo-' + key;
      var inp = ALS.el('input', { id: id, class: 'als-input', type: 'number', min: '1', max: '180', step: '1', inputmode: 'numeric', value: String(st.lens[key]) });
      inp.addEventListener('change', function () {
        update(function (x) {
          var v = Math.round(+inp.value);
          if (!(v >= 1 && v <= 180)) { inp.value = String(x.lens[key]); return x; }
          var atStart = !x.running && x.left === POMO.length(x, x.phase);
          x.lens[key] = v;
          if (atStart && x.phase === key) x.left = POMO.length(x, key);
          return x;
        });
      });
      return ALS.el('div', { class: 'als-field' }, [ALS.el('label', { class: 'als-label', for: id, text: label }), inp]);
    }
    var sound = ALS.switchEl(st.sound, T('Sound when a phase ends'), function (v) { update(function (x) { x.sound = v; return x; }); });
    sound.id = 'als-pomo-sound';
    [
      ALS.el('div', { class: 'als-pomo-phase' }, [
        ALS.el('h2', { class: 'als-popover-title', id: 'als-pomo-title', text: T('Pomodoro timer') }),
        ALS.el('span', { class: 'als-chip als-pomo-round' })
      ]),
      ALS.el('p', { class: 'als-popover-desc', text: T('Focus rounds with short breaks. The timer keeps running when you move to another page of your module.') }),
      ALS.el('div', { class: 'als-pomo-phase' }, [ALS.el('span', { class: 'als-pomo-phase-name als-label' }), ALS.el('span', { class: 'als-pomo-time', 'aria-hidden': 'true' })]),
      ALS.el('div', { class: 'als-pomo-actions' }, [
        ALS.el('button', { type: 'button', id: 'als-pomo-go', class: 'als-btn als-btn--primary als-btn--sm', onclick: function () { update(function (x, now) { return x.running ? POMO.pause(x, now) : POMO.start(x, now); }); } }),
        ALS.el('button', { type: 'button', class: 'als-btn als-btn--sm', text: T('Reset'), onclick: function () { update(function (x) { return POMO.reset(x); }); } })
      ]),
      ALS.el('hr', { class: 'als-sep' }),
      ALS.el('div', { class: 'als-pomo-lens' }, [lenInput('focus', T('Focus (min)')), lenInput('short', T('Short break (min)')), lenInput('long', T('Long break (min)'))]),
      ALS.el('div', { class: 'als-switch-row' }, [ALS.el('label', { class: 'als-label', for: 'als-pomo-sound', text: T('Sound when a phase ends') }), sound])
    ].forEach(function (n) { pop.appendChild(n); });
    document.body.appendChild(pop);
    btn.setAttribute('aria-expanded', 'true');
    paintPomoPop(pop, st, POMO.remaining(st, Date.now()));
    var r = btn.getBoundingClientRect(), w = pop.offsetWidth, h = pop.offsetHeight;
    pop.style.left = Math.round(Math.max(8, Math.min(window.innerWidth - w - 8, r.right - w))) + 'px';
    pop.style.top = Math.round(Math.max(8, r.top - h - 8)) + 'px';
    var first = ALS.$('#als-pomo-go', pop); if (first) first.focus();
  };
  document.addEventListener('keydown', function (e) {
    var pop = ALS.$('#als-pomo-pop');
    if (e.key === 'Escape' && pop && !pop.hidden) { ALS.pomoToggle(false); var b = ALS.$('#als-pomo'); if (b) b.focus(); }
  });
  document.addEventListener('pointerdown', function (e) {
    var pop = ALS.$('#als-pomo-pop');
    if (pop && !pop.hidden && !pop.contains(e.target) && !(e.target.closest && e.target.closest('#als-pomo'))) ALS.pomoToggle(false);
  });
  window.addEventListener('storage', function (e) { if (e.key === 'als:pomo') paintPomo(); });

  function applyZoom() {
    var z = parseFloat(ALS.store.globalGet('zoom', '100')) || 100;
    root.style.fontSize = z === 100 ? '' : z + '%';
    var v = ALS.$('#als-zoom-value'); if (v) v.textContent = z + '%';
    setTimeout(function () { ALS.fitMath(document); }, 60);
  }
  function setZoom(delta) {
    var z = delta === 0 ? 100 : Math.round((parseFloat(ALS.store.globalGet('zoom', '100')) || 100) + delta);
    ALS.store.globalSet('zoom', String(Math.max(70, Math.min(180, z))));
    applyZoom();
  }
  ALS.statusbar = function () {
    var bar = ALS.panel('status', ALS.el('div', { class: 'als-status als-noprint', role: 'toolbar', 'aria-label': T('Status bar') }));
    var left = ALS.el('div', { class: 'als-status-group' });
    others().forEach(function (id) {
      var label = T('Show or hide: {0}', ALS.panels[id]);
      var b = seg('als-seg-btn', label, [ico((PANEL_META[id] || ['panelTop'])[0])], function () { ALS.togglePanel(id); });
      b.setAttribute('data-panel-toggle', id);
      left.appendChild(b);
    });
    var zen = seg('als-seg-btn', T('Focus mode: hide all panels (Z)'), [ico('zen')], ALS.zen);
    zen.id = 'als-zen';
    left.appendChild(zen);
    var info = ALS.el('div', { class: 'als-status-group als-status-info', id: 'als-status-info' });
    var right = ALS.el('div', { class: 'als-status-group als-status-end' });
    var t1 = seg('als-seg-btn', '', [ico('timer'), ALS.el('span', { class: 'v', text: '0:00' })], function () { timer.running = !timer.running; paintTimer(); });
    t1.id = 'als-timer';
    var items = [t1];
    if (ALS.data && POMO_KINDS[ALS.data.kind]) {
      var pomo = seg('als-seg-btn', T('Pomodoro timer'), [ico('hourglass'), ALS.el('span', { class: 'v', text: '' })], function () { ALS.pomoToggle(); });
      pomo.id = 'als-pomo';
      pomo.setAttribute('aria-haspopup', 'dialog');
      pomo.setAttribute('aria-expanded', 'false');
      items.push(pomo);
    }
    var clock = seg('als-hide-sm', T('Time'), [ALS.el('span', { class: 'v', text: '' })]); clock.id = 'als-clock';
    var zv = ALS.el('span', { class: 'v', id: 'als-zoom-value', text: '100%' });
    var zoom = ALS.el('span', { class: 'als-seg-group als-hide-sm' }, [
      seg('als-seg-btn', T('Smaller text'), [ico('minus')], function () { setZoom(-10); }),
      seg('als-seg-btn', T('Reset text size'), [zv], function () { setZoom(0); }),
      seg('als-seg-btn', T('Larger text'), [ico('plus')], function () { setZoom(10); })
    ]);
    var help = seg('als-seg-btn', T('Keyboard shortcuts and settings') + ' (?)', [ico('help')], function () { ALS.help(); });
    help.id = 'als-help-btn';
    help.setAttribute('aria-haspopup', 'dialog');
    var hide = seg('als-seg-btn', T('Hide: {0}', T('Status bar')), [ico('down')], function () { ALS.togglePanel('status', false); });
    items.push(clock, zoom, help, hide);
    items.forEach(function (n) { right.appendChild(n); });
    bar.appendChild(left); bar.appendChild(info); bar.appendChild(right);
    return bar;
  };
  ALS.dock = function (controls) {
    var dock = ALS.el('div', { class: 'als-dock als-noprint' });
    (controls || []).forEach(function (c) { if (c) dock.appendChild(c); });
    dock.appendChild(ALS.statusbar());
    var old = ALS.$('.als-handles'); if (old) old.remove();
    var handles = ALS.el('div', { class: 'als-handles als-noprint' });
    Object.keys(ALS.panels).forEach(function (id) {
      var label = T('Show: {0}', ALS.panels[id]);
      handles.appendChild(ALS.el('button', { type: 'button', class: 'als-handle', 'data-handle': id, title: label, 'aria-label': label, html: ALS.icon((PANEL_META[id] || ['panelTop'])[0]), onclick: function () { ALS.togglePanel(id, true); } }));
    });
    document.body.appendChild(handles);
    setTimeout(function () { setHidden(hiddenList(), false); applyZoom(); pomoTick(); paintTimer(); }, 0);
    if (!ALS._ticking) ALS._ticking = setInterval(tick, 1000);
    return dock;
  };

  /* Source + grounding badges for an item. */
  ALS.provenance = function (item) {
    if (!item) return null;
    var bits = [];
    if (item.src) bits.push('<span class="als-src" title="' + ALS.esc(T('Source in your material')) + '">' + ALS.bidiHtml(ALS.esc(item.src)) + '</span>');
    if (item.grounded === false) bits.push('<span class="als-beyond" title="' + ALS.esc(T('Added beyond your course material')) + '">' + ALS.esc(T('beyond your notes')) + '</span>');
    if (!bits.length) return null;
    return ALS.el('div', { class: 'als-row als-provenance', html: bits.join(' ') });
  };

  /* Results export shared by the flashcards and trainer templates. */
  ALS.exportResults = function (kind, items, extra) {
    var d = ALS.data;
    var payload = Object.assign({
      als: '1', kind: 'results', source: kind, title: d.title, module: d.module || null,
      date: ALS.today(), exported: new Date().toISOString(), studySeconds: timer.sec, items: items
    }, extra || {});
    var name = (d.module ? d.module + '-' : '') + ALS.slug(d.title) + '-results-' + ALS.today() + '.json';
    ALS.download(name, JSON.stringify(payload, null, 2));
    ALS.toast(T('Saved {0}. Ask Claude to import it to update your progress.', name));
  };

  /* ---------------- boot ---------------- */
  ALS.boot = function (render) {
    var node = document.getElementById('als-data');
    try { ALS.data = JSON.parse(node.textContent); }
    catch (e) {
      document.body.innerHTML = '<p style="padding:2rem;font-family:sans-serif">This page has no valid data block. Rebuild it with <code>als.py build</code>.</p>';
      return;
    }
    var d = ALS.data;
    ALS.pageKey = ALS.slug((d.module || '') + '-' + d.kind + '-' + d.title);
    ALS.macros = Object.assign({}, d.macros || {}); // LaTeX shorthands defined once per data file
    ALS.autoMathOn = d.autoMath !== false;
    var code = String(d.lang || root.getAttribute('lang') || 'en').toLowerCase();
    ALS.lang = I18N[code] ? code : code.split('-')[0];
    ALS.rtl = d.dir ? d.dir === 'rtl' : !!RTL_LANGS[code.split('-')[0]];
    root.setAttribute('dir', ALS.rtl ? 'rtl' : 'ltr');
    document.title = ALS.plain(d.title);
    var stored = ALS.store.globalGet(hideKey(), null);
    root.setAttribute('data-als-hide', stored != null ? stored : (window.innerWidth < 1000 ? 'sidebar' : ''));
    timer.total = ALS.store.get('time', 0) || 0;
    ALS.loadFonts();
    ALS.applyMode();
    if (ALS.hasMath(node.textContent)) ALS.loadKatex();
    var coreMap = { 'z': ALS.zen, 'Z': ALS.zen, 'b': function () { ALS.togglePanel('status'); }, 'B': function () { ALS.togglePanel('status'); }, '?': function () { ALS.help(); } };
    if (POMO_KINDS[d.kind]) { coreMap.m = coreMap.M = function () { ALS.pomoToggle(); }; }
    ALS.onKey(coreMap);
    window.addEventListener('beforeunload', function () { ALS.store.set('time', timer.total + timer.sec); });
    render(d);
    ALS.applyMode();
    ALS.renderMath(document);
  };
})();
